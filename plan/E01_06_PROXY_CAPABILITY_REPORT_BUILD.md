# P06 执行计划：Agent 代理评审、能力探针、pathology 与最终报告工具

## 1. 执行者与完成边界

本计划只交给P06专用写入Agent `e01_p06_executor`。P06必须把P07/P10/P12/P14/P15/P16会调用的packet、盲化、持久调度、ingest、agreement、capability、pathology、ledger join、report和final verifier全部实现并用synthetic fixtures跑通。P06不创建真实reviewer、不打开真实target、不调用任何模型/API；写receipt后停止，不能执行P07。

P02 只冻结共享 registry/status/schema；P06 独占冻结 review family、rubric、agreement公式、pathology选择、probe证据、report derivation 和 production CLI。P06 还负责汇总 P02–P06 evaluator合同 bundle。写 receipt 后停止。

## 2. 前置变量与强制 rehash

```bash
: "${E01_REPO_ROOT:?controller must pass canonical repo root}"
: "${E01_BATCH_ID:?missing E01_BATCH_ID}"
: "${E01_STAGE_ID:?must be P06}"
: "${E01_ATTEMPT_ID:?missing E01_ATTEMPT_ID}"
: "${E01_ATTEMPT_MODE:?missing E01_ATTEMPT_MODE}"
: "${E01_DISPATCH_GENERATION:?missing six-digit dispatch generation}"
: "${E01_CONTROLLER_DISPOSITION:?missing E01_CONTROLLER_DISPOSITION}"
: "${E01_CONTROLLER_DISPOSITION_SHA256:?missing E01_CONTROLLER_DISPOSITION_SHA256}"
: "${E01_ACCEPTED_HEAD:?missing logical predecessor accepted HEAD}"
: "${E01_BASE_SHA:?missing E01_BASE_SHA}"
: "${E01_PREV_RECEIPT:?missing E01_PREV_RECEIPT}"
: "${E01_PREV_RECEIPT_SHA256:?missing E01_PREV_RECEIPT_SHA256}"
: "${E01_PREV_HANDOFF:?missing E01_PREV_HANDOFF}"
: "${E01_PREV_HANDOFF_SHA256:?missing E01_PREV_HANDOFF_SHA256}"
: "${E01_PREV_ACCEPTANCE:?missing E01_PREV_ACCEPTANCE}"
: "${E01_PREV_ACCEPTANCE_SHA256:?missing E01_PREV_ACCEPTANCE_SHA256}"
: "${E01_PREV_ATTEMPT_ID:?missing E01_PREV_ATTEMPT_ID}"
: "${E01_STAGE_PLAN:?missing E01_STAGE_PLAN}"

test "${E01_STAGE_ID}" = P06
case "${E01_ATTEMPT_ID}" in attempt-[0-9][0-9][0-9]) ;; *) exit 64 ;; esac
case "${E01_DISPATCH_GENERATION}" in [0-9][0-9][0-9][0-9][0-9][0-9]) ;; *) exit 64 ;; esac
test "${E01_STAGE_PLAN}" = plan/E01_06_PROXY_CAPABILITY_REPORT_BUILD.md
cd "${E01_REPO_ROOT}"
git cat-file -e "${E01_ACCEPTED_HEAD}^{commit}"
git cat-file -e "${E01_BASE_SHA}^{commit}"
test "$(git rev-parse HEAD)" = "${E01_BASE_SHA}"
test "${E01_PREV_ACCEPTANCE}" = ".runtime/e01/${E01_BATCH_ID}/control/controller/accepted/P05.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-accepted-predecessor \
  --acceptance "${E01_PREV_ACCEPTANCE}" --acceptance-sha256 "${E01_PREV_ACCEPTANCE_SHA256}" \
  --receipt "${E01_PREV_RECEIPT}" --receipt-sha256 "${E01_PREV_RECEIPT_SHA256}" \
  --handoff "${E01_PREV_HANDOFF}" --handoff-sha256 "${E01_PREV_HANDOFF_SHA256}" \
  --attempt-id "${E01_PREV_ATTEMPT_ID}" --expected-stage P05 \
  --batch-id "${E01_BATCH_ID}" --accepted-head "${E01_ACCEPTED_HEAD}" --strict
test "$(uv run --frozen --no-sync --project evaluation/e01 e01-eval control accepted-head --acceptance "${E01_PREV_ACCEPTANCE}")" = "${E01_ACCEPTED_HEAD}"
E01_STAGE_DIR=".runtime/e01/${E01_BATCH_ID}/control/stages/${E01_STAGE_ID}/${E01_ATTEMPT_ID}"
E01_ATTEMPT_IDENTITY="${E01_STAGE_DIR}/attempt_identity.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control init-stage-attempt \
  --batch-id "${E01_BATCH_ID}" --stage "${E01_STAGE_ID}" --attempt-id "${E01_ATTEMPT_ID}" \
  --mode "${E01_ATTEMPT_MODE}" --dispatch-generation "${E01_DISPATCH_GENERATION}" \
  --accepted-head "${E01_ACCEPTED_HEAD}" --working-base "${E01_BASE_SHA}" \
  --controller-disposition "${E01_CONTROLLER_DISPOSITION}" \
  --controller-disposition-sha256 "${E01_CONTROLLER_DISPOSITION_SHA256}" \
  --plan "${E01_STAGE_PLAN}" --out "${E01_ATTEMPT_IDENTITY}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-stage-journal \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --strict --rehash-all
E01_RECEIPT_PATH="${E01_STAGE_DIR}/receipt.json"
E01_HANDOFF_PATH="${E01_STAGE_DIR}/handoff_manifest.json"
E01_ARTIFACT_INDEX="${E01_STAGE_DIR}/artifact_index.json"
E01_RECEIPT_INPUT="${E01_STAGE_DIR}/receipt_write_input.json"
E01_PRIOR_RECEIPT_INDEX="${E01_STAGE_DIR}/prior_accepted_receipts.json"

git merge-base --is-ancestor "${E01_ACCEPTED_HEAD}" "$(git rev-parse HEAD)"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "${E01_PREV_RECEIPT}" --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "${E01_PREV_RECEIPT}" --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt-chain --tip-acceptance "${E01_PREV_ACCEPTANCE}" --tip-acceptance-sha256 "${E01_PREV_ACCEPTANCE_SHA256}" --from P01 --through P05 --rehash-all --out "${E01_PRIOR_RECEIPT_INDEX}"
test -f "${E01_PRIOR_RECEIPT_INDEX}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-contracts --require-all-registered --reject-unassigned
uv run --frozen --no-sync --project evaluation/e01 e01-eval pdf verify-golden --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval continuity verify-golden --strict
uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_mqm_auto_prompt.py evaluation/e01/tests/test_mqm_auto_schema.py evaluation/e01/tests/test_mqm_auto_weights.py evaluation/e01/tests/test_mqm_auto_cache.py evaluation/e01/tests/test_mqm_auto_budget.py evaluation/e01/tests/test_mqm_auto_cli.py
```

直接前驱preflight是identity前唯一允许的control read；失败立即停止并由主控记`PAUSED_PROTOCOL`，不得建attempt/receipt。preflight通过后init自动绑定`DISPATCH_BOUND`，随后追加`PREDECESSOR_VERIFIED`；每次commit后追加`HEAD_ADVANCED`，RESUME接手已commit未入链的连续commits先追加`RECOVERED_HEAD_ADVANCE`；terminal inputs后追加`TERMINAL_PREPARED`。缺事件不得写receipt。

双HEAD与入口固定：`NEW`仅attempt-001/generation-000001且accepted=base=current；`NEW_AFTER_DISPOSITION`仅新attempt/generation-000001且base=current=closed receipt head、accepted不变；`RESUME_OPEN`仅同一无receipt attempt下一generation且base为origin descendant。`NEW`/`RESUME_OPEN` disposition=`NONE`，`NEW_AFTER_DISPOSITION`验证canonical disposition。diff/scope始终从`E01_ACCEPTED_HEAD`计算；禁止目录发现、自造ID、猜latest或自行开始P07。identity后发现P01–P05 handoff漂移时按合法blocked/aborted receipt闭合。

## 3. P06 独占冻结的 contracts 与 bundle

```text
evaluation/e01/contracts/proxy_review_contract.v1.json
evaluation/e01/contracts/proxy_agreement_contract.v1.json
evaluation/e01/contracts/proxy_dispatch_contract.v1.json
evaluation/e01/contracts/proxy_reviewer_runtime.v1.json
evaluation/e01/contracts/blinding_contract.v1.json
evaluation/e01/contracts/seam_arm_join_key.v1.json
evaluation/e01/contracts/capability_contract.v1.json
evaluation/e01/contracts/pathology_contract.v1.json
evaluation/e01/contracts/report_contract.v1.json
evaluation/e01/schemas/review_packet.schema.json
evaluation/e01/schemas/review_response.schema.json
evaluation/e01/schemas/review_task.schema.json
evaluation/e01/prompts/proxy_schema_repair.v1.md
evaluation/e01/schemas/capability_evidence.schema.json
evaluation/e01/contracts/build/P06/*.formula.json
evaluation/e01/contracts/build/P06/*.threshold.json
evaluation/e01/contracts/build/P06/*.rubric.json
evaluation/e01/contracts/build/P06/build_manifest.lock.json
evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json
```

P06 必须把自己每个handler逐ID物化到精确 `evaluation/e01/contracts/build/P06/{metric_id}.formula.json` 与 `evaluation/e01/contracts/build/P06/{metric_id}.threshold.json`，并按registry rubric ref写对应rubric；无门槛也写`threshold_policy=DESCRIPTIVE_ONLY`，不得由executor另选path或合并group公式。ledger key只允许canonical五字段。bundle必须列P02共享schemas/registry/status/tool enum，以及P03 PDF、P04 continuity/term、P05 custom MQM、P06 review/probe/report的path、SHA-256、producer stage、schema version和implementation entry point；81个registry ID必须恰好各出现一次。命令：

P06还必须逐ID引用P02的operand universe、expected predicate matrix、immutable `tool_object_id/tool_strategy`及独立stage action。P14/P15只由各universe指定producer写`operand_state.v1`；proxy/capability handler只写引用state path/hash的`handler_item_result.v1`。非`AVAILABLE` operand只能映射为`NOT_SCORED_OPERAND_STATE`，不得把`PAGE_MISSING`等复制成item outcome；review/runtime failure才分别写`REVIEW_FAILED|RUNTIME_FAILED`。terminal status/reason只由expected matrix有序predicate推出。P06另记本阶段`stage_action`，不改object strategy。

```text
e01-eval contracts bundle-evaluators --out evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json --require-stages P02,P03,P04,P05,P06 --expected-handlers 81
e01-eval contracts verify-evaluator-bundle --bundle evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json --rehash-all --expected-handlers 81
```

P07–P16 只能消费这个 bundle；任何 member变更使当前 batch失效。

`seam_arm_join_key.v1.json` 必须同时冻结P02已定义的arm-neutral pair key与arm-specific operand key，逐字为：

```text
arm_neutral_seam_pair_key = lowercase_hex(
  SHA256(LP("e01-arm-neutral-seam-pair-v1", canonical_source_seam_id))
)
arm_seam_operand_key = lowercase_hex(
  SHA256(LP("e01-arm-seam-operand-v1", arm_neutral_seam_pair_key, operand_arm_id))
)
```

`LP`使用7.1节的uint64大端长度前缀；`canonical_source_seam_id`只能取P07正接缝universe稳定ID，`operand_arm_id`只能取`historical|new`。neutral key输入严禁arm、文件名、匿名ID或target text；25个neutral key各对应恰好两个arm operand。两个匿名namespace在review/judge阶段仍绝对不相交，也不得建立匿名ID crosswalk；只有P13与P14各自全部terminal、seal并合法解盲后，其隔离finalizer才可独立计算两种key并写immutable join-ready ledger。每份ledger必须恰有50个唯一`arm_seam_operand_key`；其中`arm_neutral_seam_pair_key`恰有25个，每个出现两次且historical/new各一。P16同一arm的P13↔P14 join只按arm-specific key；historical↔new配对只按neutral key并验证两臂各一。任何匿名ID join或sealed-map crosswalk均为协议失败。

该合同还冻结P10唯一可写的`evaluation/e01/frozen/target/cross_arm_pairs.lock.json` schema：root只含`schema_version,batch_id,formula_ref,source_positive_seam_universe_path,source_positive_seam_universe_sha256,row_count,rows,body_sha256`，version=`e01.cross_arm_pairs.v1`、row_count=25。每行只含`arm_neutral_seam_pair_key,canonical_source_seam_id,members`；members按arm ID字节序恰含两项，每项只含`operand_arm_id,arm_seam_operand_key`，arm集合恰为historical/new，50个operand key全局唯一。`body_sha256`为移除自身后的JCS hash。它属于TARGET_SENSITIVE canonical operand mapping，不是blind view；P10一次创建，P16为`cross_arm_pairs_v1`唯一terminal producer，其他阶段只能按各自权限重哈希或在结果seal后消费。

## 4. 固定 review families

必须为以下 family 分别定义 prompt、packet payload、A/B response 和 C disagreement response；不得用一个自由问答 schema包办：

| family | 测什么 | operand |
| --- | --- | --- |
| `source_term_occurrence` | source term candidate 的 span 与 eligibility | source text/crop，绝不含 prescribed target |
| `source_seam_resolution` | 25 positive seam 的完整 source semantic unit、members、subtype | source-only context/crops |
| `source_column_boundary` | full source column transitions 是 mid-unit/clean/unknown | source-only crops/reading-flow evidence |
| `seam_mqm` | seam target window 的 accuracy/fluency MQM | anonymous source unit + target window |
| `term_alignment` | source occurrence 对应哪个 target span，或 omitted/multiple | 不含 prescribed target |
| `term_variant_raw` | 已锁 alignment 的 raw span 是否为可接受规定译法变体 | raw span + prescribed target |
| `term_variant_pdf` | 已锁 alignment 的 PDF span 是否为可接受规定译法变体 | PDF span + prescribed target；与 raw 独立 |
| `visual_page` | 最终页可见缺陷 | anonymous source/target page images |
| `visible_page_kind` | 人工指定页面角色是否仍可见 | anonymous source/target page + fixed assertion |
| `visible_drop_cap` | keep 决定的可见首字下沉是否保留且不丢/重字 | anonymous source/target crop |
| `mid_unit` | target mapped boundary 是否切在语义单元内部 | anonymous mapped context/crops |
| `official_editorial` | source-source official sites 与两臂可见现象诊断 | fixed anonymous sites；非参考译文评分 |
| `pathology_residual` | fixed pathological case 的残余可接受性与证据级归因 | frozen case packet |

A、B独立；C只收到 A/B 的 substantive disagreement字段和原 packet，不是第三票，不能补缺失 A/B。C允许 `unresolved`。

raw/PDF term variant 必须使用不同 item ID、不同 packet hash、独立 A/B/C verdict；禁止把 raw verdict复制到 PDF。

### 4.1 P14 两波依赖合同

P14必须严格两波执行，防止prescribed target污染alignment：

1. Wave 1只构建/派发`term_alignment`；A/B seal后只对分歧创建C，C seal完成时由validator原子派生 `.runtime/e01/{batch_id}/proxy/target/final/term_alignment_ledger.lock.json`。该ledger包含全部fixed occurrences的A/B agreed或C/unresolved outcome、source packet hashes、role seal hashes；创建后不可覆盖。
2. Wave 2再次运行dependency-aware `proxy build --all-families`。已有term-alignment packet byte-identical保留；只有alignment ledger存在且hash匹配时才物化`term_variant_raw`和`term_variant_pdf`，二者各带alignment ledger hash；随后才派发其余families的A/B/C。

agreement、adjudication、role seal和family finalize都以`phase+family`为幂等键；同输入重复调用必须byte-identical，已有wave artifact不得重写。跨wave只允许append新的family manifests/seals；全target finalize只能在所有required families seal后一次解盲。

### 4.2 必须逐字冻结的 reviewer 共用核心

全部source/target/pathology A、B、C reviewer固定请求 `model=gpt-5.6-sol`、`reasoning_effort=high`、`fork_turns=none`。这三个字段正好对应当前 `spawn_agent` 可提交的运行参数；dispatch plan逐task保存requested字面值，attach/provenance保存该精确调用已被runtime接受的事实。当前协作runtime不承诺在spawn/list/attach结果中暴露actual model、reasoning effort或fork配置；未暴露时必须披露 `actual_configuration_exposure=NOT_EXPOSED_BY_RUNTIME`，不得因此写 `BLOCKED_EXTERNAL`或使review无效。runtime明确拒绝调用时必须按7.2写`SPAWN_REJECTED_CONFIRMED_NO_AGENT`与封闭rejection code；异常、超时或不确定是否创建时只能写`SPAWN_AMBIGUOUS`，绝不能猜成拒绝。绝不替换模型、降低reasoning、复用有上下文Agent或改成执行者自评。

每个 `proxy_{family}_ab.v1.md` 以以下核心开头，执行 Agent不得改写；family rubric只追加封闭字段和例子：

```text
Review only the canonical packet JSON at packet_path and, when listed, the exact sanitized PNG paths in allowed_crop_paths. You may use view_image only on those listed PNG paths. Do not use shell, web, search, repository discovery, other files, hidden system identity, or other reviewers' work. Apply only the named family's frozen rubric. Do not infer missing evidence. Use NOT_ASSESSABLE when the packet and listed crops cannot support a verdict. Return JSON conforming to the supplied schema, echo packet_id and packet_sha256, and provide concise evidence anchored to packet fields. You are an Agent proxy reviewer, not a human annotator.
```

C prompt固定追加：

```text
Adjudicate only the listed substantive disagreements between two already sealed reviews. Do not act as a third majority vote and do not fill a missing or invalid A/B review. Return one supported resolution or UNRESOLVED for each listed disagreement; leave all agreed fields unchanged.
```

同一Agent唯一一次schema repair follow-up必须逐字使用：

```text
Your previous response did not conform to the frozen response schema. Correct structure only. Preserve every substantive verdict, evidence statement, span, category, and severity unless the listed schema error makes that exact representation impossible. Use only the same canonical packet_path, the same allowed_crop_paths, the original response, and the listed validation errors. Do not reconsider the review, add evidence, use any new path, or discuss the correction. Return exactly one JSON object conforming to the supplied schema.
```

repair message按固定顺序内嵌：原packet/prompt/schema hashes、原始response完整bytes、按JSON Pointer/validator排序的validation errors、response schema全文和上述prompt；不得包含另一个reviewer结果或新增证据。prompt path固定为 `evaluation/e01/prompts/proxy_schema_repair.v1.md`，其SHA进入每个repair intent、dispatch contract和build manifest。

各family verdict枚举也冻结：source occurrence=`ACCEPTED_SPAN|NOT_OCCURRENCE|OUT_OF_SCOPE|NOT_ASSESSABLE`；source seam=`RESOLVED|UNRESOLVED`；source column与target mid-unit=`MID_UNIT|CLEAN|NOT_ASSESSABLE`；term alignment=`SPAN|OMITTED|MULTIPLE_PLAUSIBLE|NOT_ASSESSABLE`；raw/PDF variant=`ACCEPTABLE|NOT_ACCEPTABLE|NOT_ASSESSABLE`；page-kind/drop-cap=`PRESERVED|NOT_PRESERVED|NOT_ASSESSABLE`；visual使用第6节逐维severity；seam MQM使用P05同一category/weight合同但保留每位reviewer独立错误；official/pathology=`ACCEPTABLE|NOT_ACCEPTABLE|DIFFERENT_NOT_WORSE|NOT_ASSESSABLE`并附evidence level。prompt/schema逐family分别hash，禁止runtime自由增类。

sharding也由P06冻结：source term occurrence=20 items/shard、source seam=10、source column=20、seam MQM=10、term alignment=20、raw variant=20、PDF variant=20、visual page=8、page-kind=20、drop-cap=8、mid-unit=20、official=10、pathology residual=10。各universe按canonical item ID字典序切连续块；A/B使用同一shard边界但独立task，C只对disagreement IDs按同family大小重切。不得按难度、arm、结果或上下文长度临时重分片。

## 5. Packet 盲化和可审计输入隔离

所有 target-side packet 删除：真实 arm、X/Y真实映射、源文件名、产品路径、model、glossary状态、历史/新标签、tracking provenance、P05自动judge结果、另一个 reviewer结果。reviewer可见路径只能是本批匿名 packet/crop 路径，路径各段不得包含文档名、arm、model或glossary信息。图片 metadata剥离并使用匿名名。alignment family 永不含 prescribed target；variant packet只有在 alignment role seal hash锁定后生成。

本计划不声称 Agent 受到 OS 或工具级 sandbox。当前可执行且可验证的隔离合同是：

1. packet builder只读取 frozen/public base，生成匿名、canonical packet JSON和所需crop；
2. reviewer使用`fork_turns=none`；message只给出完整rubric/schema、一个canonical `packet_path`、封闭的`allowed_crop_paths[]`及各自SHA-256；
3. 纯文本family的`allowed_crop_paths=[]`。含图family允许 reviewer 仅以`view_image`打开这些精确PNG；prompt禁止shell、web、search、目录枚举、其他文件和其他reviewer结果；
4. 每个packet/crop都在spawn前做realpath containment、symlink拒绝、byte hash、decoded-pixel hash和匿名路径审计；完整message、Agent ID、requested model/reasoning/fork、调用被接受状态与actual配置暴露能力保存；actual字段只在runtime真实暴露时记录；
5. 若运行记录或response明确显示使用未列路径、shell/web/search或packet外证据，相关required item=`REVIEW_FAILED`，包含它的metric row=`FAILED/REVIEW_FAILED`，并写`input_isolation_violation=true`；
6. 由于`spawn_agent`接口没有`tools_allowed`，也不传多模态content-block，本方案的`isolation_level`固定为`INSTRUCTION_AND_PACKET_ONLY`。它证明packet/context盲化与输入清单，不证明强制工具隔离、filesystem隔离或独立模型；这个限制必须进入最终报告，不能因不存在未支持的调用参数把阶段误写成`BLOCKED_EXTERNAL`。

builder的本地图像只允许 `.runtime/e01/{batch_id}/proxy/{phase}/packets/{family}/ab/media/{packet_id}/{image_id}.png` 或C专用 `.runtime/e01/{batch_id}/proxy/{phase}/packets/{family}/c_disagreement/media/{packet_id}/{image_id}.png`。builder先剥离metadata、转sRGB无alpha PNG，再exclusive-create；manifest逐图保存canonical path、pixel width/height、byte SHA-256、decoded-pixel SHA-256和用途。validator拒绝symlink、`..`、realpath越出对应packet目录、非PNG、hash不符以及路径/metadata中的arm、model或source filename泄漏。

P07 source-only reviewer遵循同一规则：只收到匿名source packet path和封闭crop path清单；`isolation_level=INSTRUCTION_AND_PACKET_ONLY`。

## 6. Visual、page-kind 与 drop-cap rubric

visual page 的 metric维度必须逐字等于 P02 `defect_taxonomy_10`：`untranslated_residual,fragment_cluster,text_image_overlap,text_text_collision,body_or_title_overflow,abnormal_whitespace,broken_glyph,visible_omission,visible_duplication,reading_or_column_discontinuity`。每项等级 `none|minor|major|critical|not_assessable`，必须含 page、crop ID、normalized region和可见证据；legibility/visual hierarchy只能作自由度封闭的evidence tags，不能新增metric subtype。detector结果不展示给 A/B。

page-kind 固定可观察断言：

| label | 唯一断言 |
| --- | --- |
| front_cover | masthead/刊名与主视觉占主导，未被正文流替代 |
| toc | 多条内容项及页码/引导关系仍可辨，未扁平化 |
| article_opener | 标题、导语/署名、开篇正文或主图层级清楚 |
| article_body | 主体段落/栏仍是连续阅读流 |
| editorial | 编辑导言的标题/署名/正文关系可辨 |
| section_divider | 分区标题保持主要层级，未成为普通正文页 |
| masthead | 出版信息/编辑人员/版权列表分组可辨 |
| infographic | 图形、数据标签、说明对应关系可辨 |
| photo_spread | 图片主导关系及必要 caption/credit保留 |
| sidebar_heavy | 主文与 box/rail/sidebar 边界层级可分 |
| advertisement | 品牌/产品/活动主视觉占主导，未被当成文章正文 |

无法由 source唯一判断 assertion 的 item=`NOT_ASSESSABLE`，reviewer不能自由发挥。4条 drop-cap决定均为 keep、均是 en→zh；可见条件是同一开头段保留一个清楚的放大首字，首词不缺字/重字。每个arm各自固定4 item、各自聚合与出terminal row，任何公式、confusion matrix或分母都不得跨arm合成8项；keep-en和flatten都是 `NOT_APPLICABLE/NO_CASE`。

## 7. 持久 Agent 调度协议

### 7.1 Immutable task identity

先固定：

```text
LP(x1,...,xn) = concat(uint64_big_endian(byte_length(x_i)) || raw_bytes(x_i))
review_program_id = sha256(LP("proxy-review-program-v1",batch_id,phase,family,packet_manifest_sha256))
reviewer_role = lower(role), role in A|B|C, reviewer_role in a|b|c
generation = "g" + four_digit_zero_padded_one_based_generation_number
review_task_id = sha256(LP("proxy-review-task-v2",review_program_id,reviewer_role,shard_id,generation))
shard_id = "s" + four_digit_zero_padded_one_based_shard_number
task_name = e01_{phase}_{family}_{shard_id}_{reviewer_role}_{generation}_{review_task_id前12位}
```

逻辑program由`review_program_id`固定；P02 `review_task_generation.v1` 的唯一键恰为`review_program_id × reviewer_role × shard_id × generation`。初代只能`g0001`，下一代只能在前一代已有允许重试的terminal result时连续为`g0002`；本批冻结`max_generation=g0002`，没有`g0003`。`shard_id`从`s0001`开始并匹配`^s[0-9]{4}$`，generation匹配`^g[0-9]{4}$`；task_name只能匹配`^[a-z0-9_]+$`。prompt/rubric/response-schema/packet/reviewer-config SHA跨generation必须完全不变。A/B plan在互不见结果时一次生成；C plan只在A/B role seal后按disagreement manifest生成。

`proxy_dispatch_contract.v1.json` 把每个 `{role}.lock.json` 冻结为 `additionalProperties=false` 的精确结构：root字段只能是 `schema_version,batch_id,phase,family,role,reviewer_role,packet_manifest_path,packet_manifest_sha256,prompt_sha256,rubric_sha256,response_schema_sha256,runtime,max_generation,tasks,dispatch_plan_sha256`。`runtime`只能含 `model="gpt-5.6-sol",reasoning_effort="high",fork_turns="none",isolation_level="INSTRUCTION_AND_PACKET_ONLY"`。`tasks[]`按shard ID字典序，每项只能含：

```text
review_program_id, reviewer_role, generation=g0001, review_task_id, task_name, shard_id, ordered_item_ids
prior_generation_terminal_ref=null, prior_generation_terminal_sha256=null
packet_sha256, prompt_sha256, rubric_sha256, response_schema_sha256
spawn_message_exact, spawn_message_sha256
repair_message_template_exact, repair_message_template_sha256
packet_path, packet_file_sha256
allowed_crop_paths, allowed_crop_hashes
isolation_level
```

`packet_path`必须是本批匿名packet的canonical相对路径；`packet_file_sha256`绑定完整bytes。`allowed_crop_paths[]`按UTF-8 bytes字典序，纯文本family为空；`allowed_crop_hashes[]`与其同长同序，每项含byte SHA、decoded-pixel SHA和dimensions。所有路径在dispatch plan生成时已通过第5节 containment/匿名审计。`spawn_message_exact`必须逐字列出这些路径和hash，并明确唯一允许的`view_image`范围；实际调用只把这个字符串作为`message`。`repair_message_template_exact`是第4.2节固定schema-repair核心与确定性payload构造规则全文，不含尚未产生的response；实例化hash只写repair intent。validator禁止runtime另拼prompt、增删路径或虚构多模态字段。

`dispatch_plan_sha256=lower_hex(SHA256(JCS(root object移除dispatch_plan_sha256)))`；完整文件SHA由artifact index保存。所有hash字段是64位小写ASCII hex，`tasks[]`的`ordered_item_ids`及task顺序必须与packet manifest shard顺序逐字一致，禁止用文件系统枚举顺序。后续generation由`next-generation`从该immutable g0001 task与前代terminal派生，不覆写dispatch plan。既有plan只允许完整bytes一致的no-op。

### 7.2 必须实现的 durable commands

```text
e01-eval proxy dispatch-plan --batch-id ID --phase PHASE --family FAMILY --role A|B|C --packets PATH --out PATH
e01-eval proxy dispatch-intent --batch-id ID --review-task-id TASK_ID
e01-eval proxy record-spawn-result --batch-id ID --review-task-id TASK_ID --result-state SPAWN_ACCEPTED|SPAWN_REJECTED_CONFIRMED_NO_AGENT|SPAWN_AMBIGUOUS --call-result PATH [--rejection-code CODE]
e01-eval proxy next-generation --batch-id ID --review-task-id PRIOR_TASK_ID --prior-generation-terminal PATH
e01-eval proxy attach-agent --batch-id ID --review-task-id TASK_ID --runtime-agent-id AGENT_ID
e01-eval proxy recover-task --batch-id ID --review-task-id TASK_ID --runtime-agent-id AGENT_ID
e01-eval proxy recover-task --batch-id ID --review-task-id TASK_ID --runtime-agent-snapshot PATH
e01-eval proxy ingest-response --batch-id ID --review-task-id TASK_ID --raw-response PATH
e01-eval proxy repair-intent --batch-id ID --review-task-id TASK_ID --invalid-response-sha256 SHA --validation-errors-sha256 SHA
e01-eval proxy record-repair-followup-result --batch-id ID --review-task-id TASK_ID --repair-delivery-generation d0001|d0002 --result-state REPAIR_FOLLOWUP_ACCEPTED|REPAIR_FOLLOWUP_REJECTED_CONFIRMED_NO_DELIVERY|REPAIR_FOLLOWUP_AMBIGUOUS --call-result PATH [--rejection-code CODE]
e01-eval proxy next-repair-delivery --batch-id ID --review-task-id TASK_ID --prior-delivery-result PATH --controller-disposition PATH
e01-eval proxy attach-repair --batch-id ID --review-task-id TASK_ID --repair-delivery-generation d0001|d0002 --runtime-agent-id AGENT_ID
e01-eval proxy recover-repair --batch-id ID --review-task-id TASK_ID --repair-delivery-generation d0001|d0002 --runtime-agent-id AGENT_ID
e01-eval proxy recover-repair --batch-id ID --review-task-id TASK_ID --repair-delivery-generation d0001|d0002 --runtime-agent-snapshot PATH
e01-eval proxy ingest-repair-response --batch-id ID --review-task-id TASK_ID --raw-response PATH
e01-eval proxy seal-role --batch-id ID --phase PHASE --family FAMILY --role A|B|C
```

`dispatch-intent`用不可覆盖的exclusive-create intent并fsync file和parent dir，同时以stage journal的`REVIEW_SPAWN_INTENT`绑定`review_program_id,reviewer_role,shard_id,generation,intent hash`。executor随后对该generation冻结值恰调用一次真实接口：

```text
collaboration.spawn_agent({
  task_name: current_task.task_name,
  message: current_task.spawn_message_exact,
  fork_turns: "none",
  model: "gpt-5.6-sol",
  reasoning_effort: "high"
})
```

不得添加`tools_allowed`、content blocks或其他未支持字段。调用后必须先把脱敏的完整call result原子保存，再以`record-spawn-result`写下列唯一terminal spawn state，并以stage journal的`REVIEW_SPAWN_RESULT`绑定result hash；不能只在自然语言中说“被拒绝”：

```text
SPAWN_ACCEPTED
SPAWN_REJECTED_CONFIRMED_NO_AGENT
SPAWN_AMBIGUOUS
```

`SPAWN_ACCEPTED`要求结果含唯一runtime Agent ID，随后立即`attach-agent`。`SPAWN_REJECTED_CONFIRMED_NO_AGENT`必须由runtime明确证明没有Agent被创建，并带`rejection_code=CAPACITY_UNAVAILABLE|PERMISSION_DENIED|TOOL_UNAVAILABLE|INVALID_REQUEST|OTHER_CONFIRMED_REJECTION`及原调用结果hash；异常/timeout/传输中断不能冒充拒绝。明确拒绝必须先闭合本stage receipt：`CAPACITY_UNAVAILABLE|TOOL_UNAVAILABLE|OTHER_CONFIRMED_REJECTION`→`BLOCKED_EXTERNAL`，`PERMISSION_DENIED`→`BLOCKED_PERMISSION`，`INVALID_REQUEST`→`ABORTED_PROTOCOL`，全部`next_stage_suggested=null`；只有主控写canonical disposition并开启`NEW_AFTER_DISPOSITION`后，才可对该program运行`next-generation`。`SPAWN_AMBIGUOUS`表示无法证明是否创建，当前task与stage必须闭合`ABORTED_PROTOCOL` receipt，禁止任何attempt retry/respawn。

本合同最多两代：g0001明确reject、`RESPONSE_SCHEMA_REJECTED`或`RESPONSE_TASK_FAILED`时，可用`next-generation`一次派生g0002；明确reject分支还必须验证前述closed receipt与主控disposition，不能在同attempt偷跑。新generation必须引用前代terminal path/hash且packet/prompt/rubric/schema不变。g0002仍无`RESPONSE_VALIDATED`则该required item=`REVIEW_FAILED`，不能产生g0003。`RESPONSE_PENDING`只能等待/恢复同一Agent，绝不产生next generation。只有当前阶段的`e01_p06_executor`写P06 fixture/runtime文件；真实P07/P14/P15运行时只有各自executor写对应runtime，reviewer只返回内容。

若intent存在但没有terminal spawn result/attach，executor先用协作runtime列出Agent并将完整、时间戳化snapshot原样保存。唯一task_name匹配时可用Agent ID恢复为`SPAWN_ACCEPTED`并attach；零个或多个候选都不能证明“明确拒绝”，必须写`SPAWN_AMBIGUOUS`和snapshot hash并让stage=`ABORTED_PROTOCOL`。禁止删除intent或在同generation respawn。已attach且Agent仍live只wait，completed只ingest；明确failed写`RESPONSE_TASK_FAILED`，仅在generation cap内才可派生下一代。

`ingest-response` 保存 raw SHA和schema validate结果；valid时直接terminal，invalid时只写不可变validation errors，不自动修补。validation errors先按`(json_pointer,validator,error_code)`的UTF-8 bytes三元组排序。executor随后必须先调用`repair-intent`；该命令只从canonical dispatch plan、base raw、base validation和agent link派生RFC 8785 JCS `repair_payload`，字段精确为：

```text
schema_version="proxy_schema_repair.v1"
batch_id, phase, family, role, review_task_id
packet_manifest_sha256, packet_sha256, prompt_sha256, rubric_sha256, response_schema_sha256
packet_path, packet_file_sha256, allowed_crop_paths, allowed_crop_hashes, response_schema
invalid_response_base64, invalid_response_sha256
validation_errors[], validation_errors_sha256
repair_prompt_sha256
```

`packet_path/packet_file_sha256/allowed_crop_paths/allowed_crop_hashes`必须与dispatch task逐字相同，`response_schema`是已冻结schema的完整JSON object；不得加入A/B另一方、新路径或任何packet外证据。`invalid_response_base64`是base raw UTF-8 bytes的RFC4648无换行base64；`validation_errors[]`只含`json_pointer,validator,error_code,expected`且保持上述排序。`repair_payload_sha256=lower_hex(SHA256(JCS(repair_payload)))`。实例化follow-up message是第4.2节固定repair prompt、一个换行和该JCS payload bytes的精确连接；`repair_message_instance_sha256=SHA256(message_bytes)`，`repair_request_id=SHA256(LP("proxy-repair-v1",batch_id,review_task_id,invalid_response_sha256,validation_errors_sha256,repair_message_instance_sha256))`。

`repair-intent`核对调用参数与canonical raw/error hashes后，以exclusive-create写canonical repair payload intent并fsync file和parent；root `additionalProperties=false`，字段恰为`schema_version,batch_id,phase,family,role,review_task_id,repair_sequence=1,base_agent_link_sha256,invalid_response_sha256,validation_errors_sha256,repair_prompt_sha256,repair_payload_sha256,repair_message_instance_sha256,repair_request_id,state=REPAIR_INTENT,created_at`。它同时exclusive-create首个delivery intent `repair_delivery_generation=d0001`；delivery generation只允许连续`d0001|d0002`，同一reviewer generation最多一个accepted delivery，且两个delivery的target/message/payload hash必须逐字相同。durable delivery intent成功后才能对**同一 runtime Agent**精确调用一次 `collaboration.followup_task({target: runtime_agent_id, message: repair_message_instance_exact})`。它不spawn reviewer、不改packet/路径/评分方向；重复命令只允许byte-identical no-op。

每次follow-up调用后必须先保存脱敏完整call result，再运行`record-repair-followup-result`写唯一terminal delivery result，状态恰为`REPAIR_FOLLOWUP_ACCEPTED|REPAIR_FOLLOWUP_REJECTED_CONFIRMED_NO_DELIVERY|REPAIR_FOLLOWUP_AMBIGUOUS`。`REPAIR_FOLLOWUP_ACCEPTED`表示runtime明确接受消息，随后立即以同一Agent ID和delivery generation执行`attach-repair`；accepted但尚无response只能等待/恢复，禁止再投递。`REPAIR_FOLLOWUP_REJECTED_CONFIRMED_NO_DELIVERY`只在runtime明确证明消息既未排队也未投递时合法，必须带与spawn相同的封闭rejection code和call-result hash，并按同一映射闭合`BLOCKED_EXTERNAL|BLOCKED_PERMISSION|ABORTED_PROTOCOL` receipt、next=null；主控disposition后的`NEW_AFTER_DISPOSITION`才可用`next-repair-delivery`从d0001派生d0002并引用前一result path/hash。d0002后永远不得d0003。`REPAIR_FOLLOWUP_AMBIGUOUS`覆盖timeout、异常、turn中断或无法证明是否投递，立即使task与stage=`ABORTED_PROTOCOL`且永久禁止再次followup。

若crash发生在delivery intent之后、result/attach之前，executor先保存包含delivery generation的runtime Agent snapshot：能唯一证明同一Agent上的repair turn存在时锁`REPAIR_FOLLOWUP_ACCEPTED`并用`recover-repair --runtime-agent-id` attach/wait；零个或多个可能turn都锁`REPAIR_FOLLOWUP_AMBIGUOUS`，不得猜成明确未投递。`ingest-repair-response`只接受一次canonical repair raw path；valid为`RESPONSE_VALIDATED`，仍invalid为`RESPONSE_SCHEMA_REJECTED`，输入隔离违规/Agent失败为`RESPONSE_TASK_FAILED`。已有repair payload/delivery intent、response或terminal时只允许byte-identical no-op或attach/recover。若reviewer generation cap尚未耗尽，后两种response terminal可派生下一reviewer generation；否则handler item=`REVIEW_FAILED`。`seal-role`要求fixed task universe每项恰有一个最终validated/failed/not-assessable结果，并保留全部reviewer generation和repair-delivery generation ledger；任一spawn/followup ambiguous都不能seal且stage必须aborted。

所有phase使用同一canonical runtime layout：

```text
.runtime/e01/{batch_id}/proxy/{phase}/packets/**
.runtime/e01/{batch_id}/proxy/{phase}/dispatch_plans/**
.runtime/e01/{batch_id}/proxy/{phase}/intents/**
.runtime/e01/{batch_id}/proxy/{phase}/agent_links/**
.runtime/e01/{batch_id}/proxy/{phase}/runtime_snapshots/**
.runtime/e01/{batch_id}/proxy/{phase}/review_generations/**
.runtime/e01/{batch_id}/proxy/{phase}/raw/**
.runtime/e01/{batch_id}/proxy/{phase}/validated/**
.runtime/e01/{batch_id}/proxy/{phase}/task_terminals/**
.runtime/e01/{batch_id}/proxy/{phase}/role_seals/**
.runtime/e01/{batch_id}/proxy/{phase}/agreement/**
.runtime/e01/{batch_id}/proxy/{phase}/final/**
```

`phase`只允许`source|target|pathology`；role只允许`A|B|C`。source family只允许`source_term_occurrence|source_seam_resolution|source_column_boundary`，target只允许`seam_mqm|term_alignment|term_variant_raw|term_variant_pdf|visual_page|visible_page_kind|visible_drop_cap|mid_unit|official_editorial`，pathology只允许`pathology_residual`。每个命令从batch/phase/family/task ID派生路径，不接受任意runtime root。

令 `R=.runtime/e01/{batch_id}/proxy/{phase}`。每个 family 的canonical不可变路径固定为：

```text
A/B packet manifest       R/packets/{family}/ab/packet_manifest.lock.json
A/B shard packet          R/packets/{family}/ab/shards/{shard_id}.packet.lock.json
C disagreement manifest  R/packets/{family}/c_disagreement/disagreements.lock.json
C packet manifest         R/packets/{family}/c_disagreement/packet_manifest.lock.json
C shard packet            R/packets/{family}/c_disagreement/shards/{shard_id}.packet.lock.json
dispatch plan             R/dispatch_plans/{family}/{role}.lock.json
dispatch intent           R/intents/{review_task_id}.dispatch.json
generation terminal       R/review_generations/{review_program_id}/{reviewer_role}/{shard_id}/{generation}.lock.json
repair payload intent     R/intents/{review_task_id}.repair-001.json
repair delivery intent    R/intents/{review_task_id}.repair-001.{delivery_generation}.delivery.json
repair delivery result    R/intents/{review_task_id}.repair-001.{delivery_generation}.result.json
base agent link           R/agent_links/{review_task_id}.dispatch.json
repair agent link         R/agent_links/{review_task_id}.repair-001.{delivery_generation}.json
base recovery snapshot    R/runtime_snapshots/{review_task_id}.dispatch.recovery.lock.json
repair recovery snapshot  R/runtime_snapshots/{review_task_id}.repair-001.{delivery_generation}.recovery.lock.json
base raw response         R/raw/{review_task_id}.base.response.json
repair raw response       R/raw/{review_task_id}.repair-001.response.json
base validation           R/validated/{review_task_id}.base.validation.json
repair validation         R/validated/{review_task_id}.repair-001.validation.json
task terminal             R/task_terminals/{review_task_id}.lock.json
role seal                 R/role_seals/{family}.{role}.lock.json
pre-C agreement           R/agreement/{family}.pre_adjudication.lock.json
family final              R/final/{family}.lock.json
all-family final          R/final/all_families.lock.json
```

disagreement内容只有上述C目录一份，禁止在`adjudication/**`或phase外复制第二份canonical manifest。`dispatch-plan --packets` 对A/B只接受`ab/packet_manifest.lock.json`，对C只接受`c_disagreement/packet_manifest.lock.json`；`--out`只接受对应`{role}.lock.json`。`ingest-response`/`ingest-repair-response`的`--raw-response`也只接受上表精确path。其他durable命令由task ID反查这组路径，禁止调用方自选journal位置。pathology使用完全相同的 `proxy/pathology/...` tree，不再创建 `.runtime/e01/{batch_id}/pathology/**` packet或review目录。

每个dispatch或repair-delivery的recovery snapshot都必须在查询协作runtime后立即exclusive-create并fsync，每个identity最多一份。snapshot schema为`additionalProperties=false`，root恰含`schema_version,batch_id,phase,family,role,review_task_id,recovery_kind,repair_delivery_generation,captured_at,runtime_snapshot_base64,runtime_snapshot_sha256,candidate_matches,snapshot_lock_sha256`；base snapshot的`recovery_kind=dispatch,repair_delivery_generation=null`，repair snapshot的`recovery_kind=repair-001,repair_delivery_generation=d0001|d0002`。raw snapshot以RFC4648无换行base64原样保存，`candidate_matches[]`按runtime Agent ID的UTF-8 bytes排序且每项只含当前runtime承诺的`runtime_agent_id,task_name,status`；不要求list结果提供model、reasoning effort或fork字段。`snapshot_lock_sha256=lower_hex(SHA256(JCS(root object移除snapshot_lock_sha256)))`。base `recover-task --runtime-agent-snapshot`只接受`.dispatch.recovery.lock.json`，repair `recover-repair --runtime-agent-snapshot`只接受带相同delivery generation的`.repair-001.{delivery_generation}.recovery.lock.json`；两命令的`--runtime-agent-id`与`--runtime-agent-snapshot`恰好二选一。传ID时ID必须是对应canonical snapshot中的唯一task-name match；传snapshot时base只可锁`SPAWN_AMBIGUOUS`，repair只可锁`REPAIR_FOLLOWUP_AMBIGUOUS`并暂停。已有snapshot只能byte-identical复验，禁止再次查询后覆写或创建sequence变体。

`disagreements.lock.json` 同样 `additionalProperties=false`，root只含 `schema_version,batch_id,phase,family,a_role_seal_sha256,b_role_seal_sha256,items,disagreement_lock_sha256`；固定数组JSON path正是 `.items[]`，每项只含 `item_id,packet_id,substantive_fields[],a_response_sha256,b_response_sha256,a_values,b_values`。items按item ID UTF-8 byte lexical排序，`disagreement_lock_sha256=lower_hex(SHA256(JCS(root object移除disagreement_lock_sha256)))`。C `packet_manifest.lock.json` 和 C dispatch `tasks[].ordered_item_ids` 必须与 `.items[].item_id` 集合完全相等；agreed item、A/B invalid item或额外ID一律拒绝。

### 7.3 Provenance

每条保存：family/role、`review_program_id,reviewer_role,shard_id,generation,review_task_id,task_name`、该program全部reviewer-generation terminal refs/hashes、runtime Agent ID、packet/prompt/schema SHA、packet path/hash、allowed crop paths/hashes、raw/validated SHA、timestamps、repair count、全部`repair_delivery_generation` intent/result refs与hash、requested model/reasoning/fork、terminal spawn state/rejection code、terminal repair-followup state/rejection code、`spawn_call_accepted`、`actual_configuration_exposure`、`isolation_level=INSTRUCTION_AND_PACKET_ONLY` 和 `provenance=agent_proxy_review|agent_adjudicated`。requested值必须固定为`gpt-5.6-sol/high/none`；actual配置只在runtime明确提供时可作optional evidence，未提供时固定写`NOT_EXPOSED_BY_RUNTIME`且review仍有效，不得因缺actual字段写`BLOCKED_EXTERNAL`。永不写 `human`，也不得虚假声称工具级强制隔离。

## 8. Agreement 与 correlation 精确公式

所有 agreement 先于 C 计算并锁定。

每个 agreement metric row都必须从该row stratum的原子 A/B pair重新构造 pooled confusion/statistic：document只池化该document，direction池化该direction全部document的原子items，overall池化两direction的原子items；允许`page_label`的两项视觉handler按第8.6节池化。禁止平均document κ、direction κ、page-label κ或先舍入的分数。raw confusion matrix是主公式的可重算证据。

### 8.1 Nominal Cohen kappa

对共同可评 item的封闭标签：

```text
p_o = observed exact agreement / n
p_e = sum_c p_A(c) * p_B(c)
kappa = (p_o - p_e) / (1 - p_e)
```

`n=0` 或 `p_e=1` 时 kappa为 `NOT_APPLICABLE/NO_DENOMINATOR`，仍报告 raw agreement，不人为设1。

### 8.2 Quadratic weighted kappa

有序等级按 `none=0, minor=1, major=2, critical=3`；`not_assessable`不进入等级矩阵而单报率。disagreement weight：

```text
w_ij = ((i-j)/(K-1))^2
kappa_w = 1 - sum_ij w_ij O_ij / sum_ij w_ij E_ij
```

期望加权分母0时 no-denominator。

### 8.3 Span、MQM、alignment

- span precision/recall/F1按 Unicode code-point index集合求交；双方空集 raw agreement=1但不进入error-span F1分母；单方空集F1=0。
- MQM：每位reviewer按P05同一权重分别求item accuracy/fluency sum；两个共同valid reviewer的主值为 `(score_A + score_B) / 2`，一位invalid时不以另一位代替；C resolution单列且不覆盖这个均值。error-presence报raw/κ；category按每个封闭 category 的 binary κ并对可计算类别 macro；severity用 weighted κ；span用 micro集合F1。
- alignment：exact raw span tuple agreement；标签集合为每个 concrete span加 `OMITTED|MULTIPLE|NOT_ASSESSABLE` 的 nominal κ；automatic unique subset另报 exact agreement。
- term variant、page-kind、drop-cap、mid-unit用 nominal raw/κ；visual用 weighted κ和defect-presence F1。
- adjudication rate=`substantive disagreements / common valid A/B items`；unresolved和review failure各自独立。

### 8.4 Automated-vs-Agent correlation

derived metric ID 固定为 `agreement.automated_gpt4o_vs_agent_proxy`。仅对 P05 custom MQM 与 A/B平均 proxy MQM均有有效总分的同一 seam slots，primary correlation为 Spearman：给 ties分配 midrank，然后按 rank向量的 Pearson公式：

```text
rho = sum((R_i-R_bar)*(S_i-S_bar)) / sqrt(sum((R_i-R_bar)^2)*sum((S_i-S_bar)^2))
```

`n<3` 或任一 rank方差0为 no-denominator。另输出 sample count和共同全集coverage；不得用缺失=0。

### 8.5 P06 所有 terminal handler 的主值、分母和聚合

P06 必须为自己名下 47 个 registry IDs 逐一物化 formula/rubric ref；下表是主值合同，不能把 secondary statistic 换成 terminal `value`。除特别说明，A/B item主值只在两位均 valid 时计算，C只作 sensitivity；非agreement score的document row先对本文件的 scored items求均值，direction/overall再对有值 document等权 macro；agreement则始终按本节开头逐stratum pooled重算。每行都另报固定全集 eligible/scored/unknown/coverage。

target可用性由P10 artifact index在packet生成前固定，绝不能被review runtime状态覆盖：document-arm PDF缺失/不可打开/身份冲突的fixed items写`ARM_UNAVAILABLE`，依赖target的document row为`NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE`；有效PDF缺预期页写`PAGE_MISSING`；有效页/限定窗口内已证明缺预期unit才写`EXPECTED_TARGET_ITEM_MISSING`。后三者不创建伪造截图、不提交A/B/C reviewer，也绝不写`REVIEW_FAILED`。P06的proxy score/agreement/census不是presence/completeness handler，因此`PAGE_MISSING`和`EXPECTED_TARGET_ITEM_MISSING`不获得合成0分，只保留在eligible/unknown/coverage并按该ID公式决定not-evaluable/no-denominator；`ARM_UNAVAILABLE`始终无数值。只有已进入fixed reviewer dispatch universe、且packet有效并应有required response的item，才可能因response/runtime合同失败落入`REVIEW_FAILED`。

required review item failure不是missing-data抽样：一个stratum的固定membership内任一必需A或B task/item最终为`REVIEW_FAILED`，该stratum metric row固定 `FAILED/REVIEW_FAILED`、`value/numerator/denominator=null,publishable=false`；可以保存带`diagnostic_partial_`前缀的partial counts，但不得出现在主表/claim。没有该失败item的其他document/page_label row仍可SUCCESS；包含失败document/item的direction和overall row也FAILED，不能用健康文档掩盖。合法`NOT_ASSESSABLE`是valid response，只影响coverage/可能导致NO_DENOMINATOR，不等于review failure。C unresolved不能补无效A/B。

| handler/组 | 精确 terminal 主值 |
| --- | --- |
| `mqm.agent_proxy_accuracy`, `mqm.agent_proxy_fluency` | item penalty=`(weighted_sum_A+weighted_sum_B)/2`，权重完全取P05；document为item penalty均值，direction/overall为document macro，arm只写canonical `arm_id`，越低越好。 |
| `agreement.mqm_agent_proxy` | 对P05全部error categories逐类计算“该item是否出现该category”的binary nominal kappa；terminal `value`为所有有分母category kappa的等权macro。secondary强制含overall error-presence kappa、severity quadratic-weighted kappa、span micro-F1、A/B valid coverage和每类matrix。 |
| `comparison.formal_page_block_vs_article_seam` | 本 handler 在 `upstream_capability` arm 探测正式 page/block 与 article treatment 是否存在；当前纯上游缺 article treatment operand，固定 `UNSUPPORTED/CAPABILITY_ABSENT`、`CAPABILITY_PROBE/NONE`、value/numerator/denominator=null。若未来项目 batch 真有两种 treatment，必须另注册可配对 cross-arm handler，不能在本批改 profile，也不能把 historical/new 冒充 treatment。 |
| `layout.article_region_envelope_iou` | 每个ArticleIR region唯一source/target envelope时为IoU均值；纯上游无ArticleIR operand固定typed unsupported/null。 |
| `conservation.translation_to_render`, `conservation.article_attribution`, `conservation.continuity_chain_text`, `conservation.backfill_interval_no_gap_overlap`, `conservation.untouched_after_repair` | 按各自完整operand（translated unit identity、ArticleIR identity、chain merge/backfill interval、repair affected-set）计算 `preserved_count/determinable_count`；probe证实纯上游缺operand时逐ID写typed unsupported/null，禁止PDF proxy填入这些正式handler。 |
| `defects.final_agent_proxy_census` | 每 page×P02 10 subtype 将 `none/minor/major/critical` 编为0/1/2/3，item=`(severity_A+severity_B)/2`；terminal value为scored page平均severity，secondary为任一reviewer报缺陷的page fraction。 |
| `agreement.visual_agent_proxy` | 每个P02 defect subtype在全部common-valid page上计算quadratic weighted kappa；该subtype row的kappa就是value，`not_assessable`只影响coverage。 |
| Repair 机制的前12项：`repair.pre_post_reduction`、`repair.closed_action_schema`、`repair.parameter_bounds`、`repair.executor_revalidation`、`repair.invariant_protection`、`repair.detector_recheck`、`repair.round_acceptance`、`repair.audit_log`、`repair.rollback`、`repair.replay`、`repair.termination_bounds`、`repair.residual_issue_report` | contract分别定义需要的round/action/parameter/recheck/acceptance/log/rollback/replay/termination/residual operands；纯上游无repair state时逐ID `UNSUPPORTED/CAPABILITY_ABSENT`，value/numerator/denominator=null。不得构造空round得到0或1。 |
| `repair.agent_proxy_residual_acceptance` | registry arm固定为`upstream_capability`。该ID要求真实repair loop的residual-set identity与acceptance step；纯上游没有该operand，因此P15唯一正常terminal是`UNSUPPORTED/CAPABILITY_ABSENT`、`CAPABILITY_PROBE/NONE`、数值null。P15的`pathology_residual` Agent verdict只能 enrich pathological case artifact，`publishable=false`且不得写入或借名为此metric。 |
| `decision.source_reference_validity` | 每个stratum只以P07冻结且归属该stratum的107 term+53 page-kind+4 drop-cap decision records为固定分母；source hash/page/span/category均能唯一重放计入`valid_count`，确定invalid与unresolved均不进分子但不得删分母。`eligible_ref_count>0`时terminal=`valid_count/eligible_ref_count`，即便valid=0/unresolved=all仍为`SUCCESS/NONE`并报告`determinate_count=valid+invalid,unresolved_count,coverage=determinate/eligible`。`eligible_ref_count=0`的document/direction view唯一为`NOT_APPLICABLE/NO_CASE`且数值全null；禁止0/0、SUCCESS 0或mapping-unresolved。它不证明HITL consumer使用。 |
| `hitl.formal_two_stage_term_delivery`, `hitl.formal_term_priority`, `hitl.page_policy_delivery`, `hitl.page_policy_priority`, `hitl.drop_cap_delivery`, `hitl.drop_cap_priority`, `hitl.decision_persistence` | 各自只有存在正式first-pass decision artifact与second-pass consumer/delivery/priority/persistence trace时才可计算`successful_obligations/determinable_obligations`；纯上游缺consumer时typed unsupported/null。 |
| `hitl.human_over_auto_term_priority` | 本 handler 探测正式人工优先于自动词条的 consumer/priority trace；当前纯上游缺该正式机制，固定 `UNSUPPORTED/CAPABILITY_ABSENT`、`CAPABILITY_PROBE/NONE`、数值null。关闭auto extraction只是运行配置事实，不能把CAP handler改成`NOT_APPLICABLE/NOT_EXERCISED`。 |
| `decision.visible_page_kind_preservation` | 53 source decisions×2 arms；A/B valid verdict把PRESERVED=1、NOT_PRESERVED=0，item取均值，terminal为item mean；NOT_ASSESSABLE/missing保留coverage。 |
| `agreement.page_kind_agent_proxy` | A/B `PRESERVED|NOT_PRESERVED` 的nominal kappa；not-assessable不进kappa分母。 |
| `decision.visible_drop_cap_preservation`, `decision.drop_cap_keep_zh_branch` | 当前4个keep-zh decision按arm分别展开：historical row固定4项，new row固定4项；A/B PRESERVED=1、NOT_PRESERVED=0的item均值，再在**各自arm内**对4项求mean。任何terminal row都不得把两臂合成8项；8只用于batch accounting。 |
| `decision.drop_cap_keep_en_branch`, `decision.drop_cap_flatten_branch` | source lock无case，固定`NOT_APPLICABLE/NO_CASE`、value=null；不得复制keep-zh结果。 |
| `agreement.drop_cap_agent_proxy` | historical与new各自在本臂4个keep-zh item上构造A/B nominal confusion并算kappa；每臂fixed eligible=4。共同可评为0或期望分母0时该臂`NOT_APPLICABLE/NO_DENOMINATOR`；禁止跨臂8项合并矩阵。 |
| `diagnostic.official_editorial_comparison` | frozen official sites×arm；A/B各把`ACCEPTABLE|DIFFERENT_NOT_WORSE=1`、`NOT_ACCEPTABLE=0`，item取均值，terminal为item mean；只声明可见现象diagnostic，不作reference translation score。 |
| `diagnostic.pathological_failure_catalog` | 每个stratum的terminal `value=unique_case_count`、`numerator=unique_case_count`、`denominator=null`；case按第10节固定规则去重，selection reason/evidence level为强制secondary，不把count解释为率。 |
| `ablation.project_mechanism_arms` | 本 handler 探测新增项目机制的预注册 on/off treatment arms；纯上游不存在该机制及其消融臂，固定 `UNSUPPORTED/CAPABILITY_ABSENT`、`CAPABILITY_PROBE/NONE`、数值null。historical/new 两次上游运行不能冒充项目消融。 |

三个 P16-derived ID 的合同尤其固定：

1. `diagnostic.upstream_configuration_comparability` 检查 `source_pdf_sha256,product_tree_or_commit,dependency_lock,provider,requested_model_alias,actual_model,prompt_and_non_glossary_config_digest,temperature,layout_output_argv_digest,cache_policy,auto_glossary_policy` 十一字段；human glossary文件/启用状态是唯一允许差异。全部已知且除该intervention外相同才 `numerator=11,denominator=11,value=1,SUCCESS`；任一unknown/额外差异为`NOT_EVALUABLE/NONCOMPARABLE_ARMS`且value=null，并保存field matrix。
2. `comparison.historical_vs_new_upstream_descriptive` 的唯一primary operand是同一seam item的P14 A/B proxy **total** penalty（accuracy+fluency）。paired item `d_i=new_total_i-historical_total_i`；document row `numerator=sum(d_i),denominator=paired_seams,value=mean(d_i)`；direction/overall对document mean等权macro。负值表示new penalty较低。只有comparability SUCCESS才计算；P11/P12/P13及其他P14指标的absolute/delta只放预命名secondary tables，不改变此row。
3. `agreement.automated_gpt4o_vs_agent_proxy` 的terminal `subtype_id=all`，primary `value`是相同seam item上 `automated_total=auto_accuracy+auto_fluency` 与 `proxy_total=AB_accuracy+AB_fluency` 的Spearman rho（8.4 midrank公式），`numerator=sum centered-rank products`、`denominator=sqrt(sum rank squares product)`。强制secondary字段固定为 `spearman_accuracy,spearman_fluency,pearson_total,mad_total,paired_count,eligible_count,paired_coverage,c_consensus_sensitivity`；`pearson_total`用原分数的同一centered-product公式，`mad_total=sum(abs(auto_total-proxy_total))/paired_count`。`n<3`或任一方差0按NO_DENOMINATOR。

P06 verifier必须对上述47个ID逐项证明formula ref存在、主值/secondary字段/schema一致；P04名下的alignment、LTCR、term-compliance和mid-unit公式只引用P04 SHA，不得在P06建立第二版本。

### 8.6 `page_label` 的封闭范围与聚合

P02允许P06生成`page_label`的metric只有 `defects.final_agent_proxy_census` 和 `agreement.visual_agent_proxy`，二者都按10个defect subtype分别出行；page-kind decision把11类放在`subtype_id`，不允许再造page_label stratum。label来自P07的85页/103 assignment lock：

- 一个 page-arm item若有多个label，在每个对应label row各计一次，但同一label内只计一次；`document/direction/overall`直接从170个唯一page-arm items聚合，绝不拼接label rows。
- proxy census的`page_label=L`：先在每个document内对带L且A/B均valid的page severity均值，再对有值document等权macro；fixed eligible是该arm所有带L页。agreement的`page_label=L`则对带L的全部common-valid A/B page pairs直接构造pooled confusion并算weighted κ，不能平均document κ。
- label eligible=0只允许`NOT_APPLICABLE/NO_DENOMINATOR`。任一带L的required review item失败使该L row `FAILED/REVIEW_FAILED`；不带该失败页的其他label row不受影响。overall仍因包含该required page而FAILED，不得通过multi-label重复或排除来改变失败传播。

fixtures至少包含一页两个label、一个label跨多个document、一个无case label、A/B not-assessable和一个review-failed页，证明103 assignments只影响label view，overall page数保持170。

## 9. Capability probe 合同

P15要探测 ArticleIR/正式 page-vs-article处理、joint chain/backfill、translation→render identity、Repair、两遍式 HITL/priority/persistence和 project ablation。每个结论至少两类相互独立证据：

1. CLI/config/consumer path；
2. schema/artifact/runtime state；
3. 必要时 dependency/import graph。

单一 `rg`字符串 absent不够。probe只读产品/运行artifact，不移植缺失机制；unexpected absence不能临时加白名单。

## 10. Pathology 固定选择与 ties

永远纳入：全部 hard failures、全部 unknown/unsupported/not-evaluable、全部 detector-vs-Agent冲突、全部 A/B substantive disagreement、全部 official sites。

pathology metric 的 `reason_code` 是封闭枚举且只能取：`hard_failure,metric_extreme_low,metric_extreme_high,operand_unknown,expected_non_success,unexpected_non_success,review_disagreement,external_block,protocol_failure`。一个case可由多个规则命中，但`reason_codes[]`必须去重并按这张枚举表的先后顺序排序；不得写自由文本reason。映射固定为：item/metric `FAILED`→`hard_failure`，下/上尾连续值→`metric_extreme_low/high`，合法unknown/unsupported/not-evaluable→`operand_unknown`；registry声明预期的typed非成功→`expected_non_success`，其余非成功→`unexpected_non_success`；A/B或detector-vs-Agent实质分歧→`review_disagreement`；账户/服务/模型不可用→`external_block`；receipt/hash/重复派发/状态机违规→`protocol_failure`。同一case保留全部适用reason，分析表的`primary_reason_code`按上述顺序取第一项。P16后算出的quality-gate failures进入独立非metric报告数组，不得修改本catalog。`decision_branch`只用于P02冻结的drop-cap三个分支，不能装pathology reason。

arm不能统一写成historical/new。selector逐source row读取P02 registry的allowed arm：`diagnostic.pathological_failure_catalog` terminal rows按P02精确展开`historical|new|upstream_capability`，每个case只计入其source row的arm；capability/Repair/HITL case保留`upstream_capability`，不得复制到两条PDF arm。`pathology_residual` proxy可以复核上述任一arm的可见case并在case artifact保存source arm，但不改变任何source metric arm；`repair.agent_proxy_residual_acceptance`仍只有upstream-capability且按8.5为typed unsupported。

连续指标另在每个 `(metric_id, arm_id, direction)` 选择 `K=5` 个最高和 `K=5` 个最低可评分 item。按未四舍五入 value定边界；与第K项数值完全相等的 ties全部纳入，因此 selected count可大于K；只有选择后展示 rounded value。若可评分不足K则全取。一个 case多规则命中只保留一个 case ID和全部 selection reasons。

归因等级封闭为 `OBSERVED|TRACE_SUPPORTED|HYPOTHESIS|UNKNOWN`；无 trace不得写根因。

## 11. 必须实现的全部 production CLI

### 11.1 Intake/blind 与 packet base

```text
e01-eval intake blind --repo-root PATH --batch-id ID --freeze-proxy-map --freeze-automated-mqm-map --freeze-cross-arm-pairs
e01-eval proxy verify-blind-base --repo-root PATH --batch-id ID --strict
e01-eval proxy verify-packet-base --batch-id ID --deny-prescribed-target-in-alignment --deny-arm-leaks
```

P10中`intake blind`必须同时给出三个显式flag，少任一个即拒绝运行；一次原子事务创建proxy用 `.runtime/e01/{batch_id}/blind/sealed_blind_map.json`、自动MQM专用 `.runtime/e01/{batch_id}/blind/sealed_automated_mqm_map.json`、公开 `evaluation/e01/frozen/target/automated_mqm_anonymous_universe.lock.json`、TARGET_SENSITIVE `evaluation/e01/frozen/target/cross_arm_pairs.lock.json` 和 `.runtime/e01/{batch_id}/packets/base/**`，并用P06 comparability合同从P03 artifact/config evidence创建 `evaluation/e01/frozen/target/comparability.lock.json`。两个sealed map使用独立随机ID namespace和commitment，blind阶段不能互相join；automated公开universe恰50行，只含anonymous ID/packet commitment。主控和reviewer不得读sealed map或cross-arm lock内容；`proxy verify-blind-base`只重哈希、验证proxy X/Y平衡、automated 50项一一双射commitment、25/50 pair-key守恒、公开packet去泄漏及comparability lock，不输出真实映射。post-unblind只能按本计划冻结的`arm_neutral_seam_pair_key/arm_seam_operand_key`合同在各自finalized ledger独立派生共同key，不创建匿名crosswalk。

blind seed在P07由CSPRNG生成32 bytes，只写 `.runtime/e01/{batch_id}/blind/blind_seed.secret`，public freeze只保存SHA-256 commitment；主控/reviewer不得读取seed。使用第7.1节length-prefix函数，每个review family内把paired item IDs按`HMAC-SHA256(seed, LP("proxy-blind-order-v1",family,item_id))`的32-byte digest排序，digest相等时再按item ID UTF-8 bytes排序，随后交替分配historical/new为X；起始侧由`HMAC-SHA256(seed, LP("proxy-blind-start-v1",family))[31] & 1`决定。偶数family严格各半，奇数差不超过1。sealed map记录算法/version/seed commitment，public packet只含X/Y。不得按输出质量或文档手工换位。

### 11.2 Source/target packet、validation、agreement/finalize

```text
e01-eval proxy build-source --batch-id ID --family FAMILY --frozen-only
e01-eval proxy build-source --batch-id ID --all-source-families --frozen-only
e01-eval proxy build --batch-id ID --family term_alignment --frozen-only
e01-eval proxy build --batch-id ID --all-families --frozen-only
e01-eval proxy verify-packets --batch-id ID --phase PHASE --deny-leaks --strict
e01-eval proxy validate --batch-id ID --phase PHASE --reviewer A|B|C --all
e01-eval proxy agreement --batch-id ID --phase PHASE --family FAMILY --pre-adjudication
e01-eval proxy build-adjudication --batch-id ID --phase PHASE --family FAMILY --disagreements-only
e01-eval proxy finalize --batch-id ID --phase target --family FAMILY --keep-blind-locked
e01-eval proxy finalize --batch-id ID --phase target --all-families --unlock-blind-map-after-lock
e01-eval proxy finalize --batch-id ID --phase source --source-only
e01-eval proxy recompute-ltcr --batch-id ID --from-locked-alignments
e01-eval proxy verify-run --batch-id ID --phase PHASE --require-a-b-complete --require-c-all-disagreements
e01-eval proxy audit-provenance --batch-id ID --phase PHASE --require-distinct-agent-ids --reject-human-labels
```

再加第7.2节全部列出的16条durable签名（14个command name；`recover-task/recover-repair`各有两种互斥形式）。generic CLI签名中的`ID/PATH`不是可复制的生产参数；P07/P14/P15必须用下面同一canonical派生块，且不能自选文件名：

```bash
: "${E01_BATCH_ID:?missing E01_BATCH_ID}"
: "${E01_REVIEW_PHASE:?source|target|pathology}"
: "${E01_REVIEW_FAMILY:?missing family}"
: "${E01_REVIEW_ROLE:?A|B|C}"
: "${E01_REVIEW_TASK_ID:?missing task id}"
case "${E01_REVIEW_PHASE}" in source|target|pathology) ;; *) exit 64;; esac
case "${E01_REVIEW_ROLE}" in A|B|C) ;; *) exit 64;; esac
E01_PROXY_ROOT=".runtime/e01/${E01_BATCH_ID}/proxy/${E01_REVIEW_PHASE}"
if test "${E01_REVIEW_ROLE}" = C; then
  E01_REVIEW_PACKET_MANIFEST="${E01_PROXY_ROOT}/packets/${E01_REVIEW_FAMILY}/c_disagreement/packet_manifest.lock.json"
else
  E01_REVIEW_PACKET_MANIFEST="${E01_PROXY_ROOT}/packets/${E01_REVIEW_FAMILY}/ab/packet_manifest.lock.json"
fi
E01_REVIEW_DISPATCH_PLAN="${E01_PROXY_ROOT}/dispatch_plans/${E01_REVIEW_FAMILY}/${E01_REVIEW_ROLE}.lock.json"
E01_REVIEW_BASE_RAW="${E01_PROXY_ROOT}/raw/${E01_REVIEW_TASK_ID}.base.response.json"
E01_REVIEW_BASE_VALIDATION="${E01_PROXY_ROOT}/validated/${E01_REVIEW_TASK_ID}.base.validation.json"
E01_REVIEW_REPAIR_RAW="${E01_PROXY_ROOT}/raw/${E01_REVIEW_TASK_ID}.repair-001.response.json"
test -f "${E01_REVIEW_PACKET_MANIFEST}"

uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy dispatch-plan --batch-id "${E01_BATCH_ID}" --phase "${E01_REVIEW_PHASE}" --family "${E01_REVIEW_FAMILY}" --role "${E01_REVIEW_ROLE}" --packets "${E01_REVIEW_PACKET_MANIFEST}" --out "${E01_REVIEW_DISPATCH_PLAN}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy dispatch-intent --batch-id "${E01_BATCH_ID}" --review-task-id "${E01_REVIEW_TASK_ID}"
# executor此处只按dispatch plan调用受支持的 spawn_agent 参数：gpt-5.6-sol/high、fork_turns=none、message=spawn_message_exact；返回ID存入E01_REVIEW_AGENT_ID。
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy attach-agent --batch-id "${E01_BATCH_ID}" --review-task-id "${E01_REVIEW_TASK_ID}" --runtime-agent-id "${E01_REVIEW_AGENT_ID}"
# executor把该Agent唯一base返回原子写入E01_REVIEW_BASE_RAW。
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy ingest-response --batch-id "${E01_BATCH_ID}" --review-task-id "${E01_REVIEW_TASK_ID}" --raw-response "${E01_REVIEW_BASE_RAW}"
```

若base validation标记invalid，schema repair只能继续执行下列精确命令；两个SHA都从canonical validation读取，不能手填：

```bash
E01_INVALID_RESPONSE_SHA256="$(jq -er .raw_response_sha256 "${E01_REVIEW_BASE_VALIDATION}")"
E01_VALIDATION_ERRORS_SHA256="$(jq -er .validation_errors_sha256 "${E01_REVIEW_BASE_VALIDATION}")"
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy repair-intent --batch-id "${E01_BATCH_ID}" --review-task-id "${E01_REVIEW_TASK_ID}" --invalid-response-sha256 "${E01_INVALID_RESPONSE_SHA256}" --validation-errors-sha256 "${E01_VALIDATION_ERRORS_SHA256}"
# executor此处仅向E01_REVIEW_AGENT_ID做一次follow-up；不spawn。runtime接受后：
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy attach-repair --batch-id "${E01_BATCH_ID}" --review-task-id "${E01_REVIEW_TASK_ID}" --runtime-agent-id "${E01_REVIEW_AGENT_ID}"
# executor把唯一repair返回原子写入E01_REVIEW_REPAIR_RAW。
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy ingest-repair-response --batch-id "${E01_BATCH_ID}" --review-task-id "${E01_REVIEW_TASK_ID}" --raw-response "${E01_REVIEW_REPAIR_RAW}"
```

family finalize只能在该family required role seal存在后运行且保持blind lock；all-family finalize要求全部family seals并解盲一次。`recompute-ltcr`只能读取P14 immutable alignment ledger与P07 occurrence/pair universes，调用P04冻结公式，输出proxy LTCR item/metric rows及pair-accounting hash，不得重新对齐或改denominator。`verify-run`重算该hash并拒绝未锁alignment。

target phase验收后的canonical小型输出固定为：

```text
evaluation/e01/reports/{batch_id}/ledgers/P14_items.jsonl
evaluation/e01/reports/{batch_id}/ledgers/P14_metrics.jsonl
evaluation/e01/reports/{batch_id}/agent_proxy_agreement.json
evaluation/e01/reports/{batch_id}/agent_proxy_results.json
evaluation/e01/reports/{batch_id}/agent_proxy_ltcr_recomputed.json
```

`recompute-ltcr`可以在P14 receipt前原子完善P14 ledger，但`verify-run` seal后所有五个文件不可再写；每行保持P02 canonical key。任何后续阶段只能读。

### 11.3 Capability/pathology

```text
e01-eval capability probe --repo-root PATH --batch-id ID --all-registered --strict
e01-eval capability verify-decisions --repo-root PATH --batch-id ID
e01-eval capability audit-config --repo-root PATH --batch-id ID --reject-sample-specific-rules
e01-eval capability verify-expected-statuses --batch-id ID --all-statuses --strict
e01-eval capability verify-run --batch-id ID --require-all-registered
e01-eval pathology build --batch-id ID --fixed-selection
e01-eval pathology freeze-residual-subset --batch-id ID
e01-eval pathology finalize --batch-id ID
e01-eval pathology verify --batch-id ID --require-fixed-selection --require-agent-provenance
```

`capability verify-expected-statuses` 把每个probe的实际 status/reason与P02 registry的expected capability矩阵逐ID比较，要求所有SUCCESS/UNSUPPORTED/NOT_APPLICABLE/NOT_EVALUABLE/FAILED均被account；unexpected status非零退出且绝不能改白名单。真实P15输出固定为 `evaluation/e01/reports/{batch_id}/capability_expected_status_verification.json`。

`pathology freeze-residual-subset` 只能消费第10节已冻结selection，原子建立 `.runtime/e01/{batch_id}/proxy/pathology/packets/pathology_residual/universe.lock.json`、`.runtime/e01/{batch_id}/proxy/pathology/packets/pathology_residual/ab/packet_manifest.lock.json` 及其索引的 `ab/shards/{shard_id}.packet.lock.json`；不能看review结果后增删case。manifest逐shard保存packet ID/hash、family=`pathology_residual`、universe-lock hash、arm provenance和P06 rubric hash，是P15传给`proxy dispatch-plan --phase pathology --packets`的唯一合法A/B入口。C disagreement及packet manifest只由第7节canonical build-adjudication流程写入同family的`c_disagreement/`目录。上述hash进入dispatch plan与P15 receipt；`.runtime/e01/{batch_id}/pathology/**` 明确非法。

P15完成后的canonical输出固定为：

```text
evaluation/e01/reports/{batch_id}/ledgers/P15_items.jsonl
evaluation/e01/reports/{batch_id}/ledgers/P15_metrics.jsonl
evaluation/e01/reports/{batch_id}/capability_matrix.json
evaluation/e01/reports/{batch_id}/capability_expected_status_verification.json
evaluation/e01/reports/{batch_id}/decision_reference_validity.json
evaluation/e01/reports/{batch_id}/pathological_failure_catalog.json
evaluation/e01/reports/{batch_id}/pathological_failure_analysis.md
evaluation/e01/reports/{batch_id}/pathology_residual_proxy_reviews.json
evaluation/e01/reports/{batch_id}/agent_proxy_residual_acceptance.json
```

`pathology_residual_proxy_reviews.json` 只enrich case且不进入metric ledger；`agent_proxy_residual_acceptance.json`只保存 `repair.agent_proxy_residual_acceptance` 的`UNSUPPORTED/CAPABILITY_ABSENT,upstream_capability` capability result和证据。两者禁止互相复制数值或provenance。

### 11.4 Ledger/report/final verify

```text
e01-eval ledger derive-p16 --repo-root PATH --batch-id ID --exact-owner-ids
e01-eval ledger finalize --repo-root PATH --batch-id ID --preserve-source-row-hashes
e01-eval report build --repo-root PATH --batch-id ID --out PATH
e01-eval report compare-builds --left PATH --right PATH
e01-eval verify final --repo-root PATH --batch-id ID --strict --rehash-all
```

`ledger derive-p16 --exact-owner-ids` 只允许创建 P02登记给P16的三个derived terminal IDs：`comparison.historical_vs_new_upstream_descriptive`、`agreement.automated_gpt4o_vs_agent_proxy`、`diagnostic.upstream_configuration_comparability`；发现第四个ID或试图覆盖P11–P15 row即失败。`ledger finalize --preserve-source-row-hashes` 只按canonical key排序并join，逐row保存原SHA且验证byte identity，不重写已有row。`report build`只消费frozen ledgers且必须显式`--out`，不重算选择性分母、不改metric row；同输入不同out应byte-identical。`report compare-builds --left --right`逐artifact/hash比较。final verifier重算24 docs、170 pages、50 seams、2N terms、106 page-kind、8 drop-cap、全部 capability/review/handler守恒，并检查 proxy不冒充human、diagnostic不冒充formal。

`report build --out PATH` 只接受两个batch-contained根：正式 `evaluation/e01/reports/{batch_id}/final`，或可复现性复建 `.runtime/e01/{batch_id}/repro-build-2`；两者必须生成byte-identical相对文件集。命令在所选root原子生成下列28个文件，缺一、多一或改名都失败：

```text
run_acceptance.json
quality_gate_results.json
metric_execution_ledger.jsonl
item_execution_ledger.jsonl
translation_run_results.json
seam_capture_and_completeness.json
automated_gpt4o_seam_mqm.json
agent_proxy_seam_mqm.json
agent_proxy_agreement.json
automated_vs_agent_proxy_agreement.json
term_alignment_and_proxy_review.json
ltcr_cross_page_and_document.json
glossary_delivery_and_compliance.json
layout_geometry_and_assets.json
content_conservation_and_text_layer.json
visible_defects_and_mid_unit_breaks.json
decision_visible_preservation.json
decision_source_reference_validity.json
official_editorial_diagnostic.json
capability_matrix.json
pathological_failure_catalog.json
pathological_failure_analysis.md
upstream_configuration_comparability.json
historical_vs_new_descriptive.json
claim_readiness.json
limitations.md
final_summary.md
artifact_manifest.json
```

同一 final root 下还必须生成且只生成下列14张固定表：

```text
report_tables/sample_run_status.csv
report_tables/metric_statuses.csv
report_tables/seam_mqm.csv
report_tables/seam_capture.csv
report_tables/ltcr.csv
report_tables/glossary.csv
report_tables/layout_and_assets.csv
report_tables/conservation_and_text_layer.csv
report_tables/visible_defects.csv
report_tables/proxy_agreement.csv
report_tables/page_kind_and_drop_cap.csv
report_tables/capability_statuses.csv
report_tables/pathological_cases.csv
report_tables/claim_readiness.csv
```

`artifact_manifest.json` 必须逐项覆盖**除自身外**的其余41个artifact的report-root-relative logical path、media type、SHA-256、byte size、producer command ID、input ledger hashes，并拒绝未登记文件；它不能递归声明自己的hash。manifest和所有报告禁止持久化实际output root；producer provenance只写规范化命令ID `report.build.v1` 和 input hashes，明确排除环境相关 `--out` argv/path/timestamp，因此正式root与repro root能byte-identical。正式manifest自身SHA由P16 stage artifact index/handoff记录。fixture对两个合法root、其他root拒绝、精确path set、41-entry manifest、无output-root字节、CSV列schema、JSON schema、Markdown deterministic bytes和`compare-builds` byte/hash差异逐项验证。

上述28个root filename和14个table path必须各自、合计全局唯一。`final/agent_proxy_agreement.json` 是从P14 immutable source artifact确定性构建的最终报告副本，只有这一个final logical key；P14父目录源文件是input evidence，不是第二个final artifact。builder先验证42个相对path无重复，再要求manifest恰覆盖其中除自身外41项；禁止为了“保留源名”在final root复制第二份同内容文件。

### 11.5 P07 source-freeze orchestration

以下命令只组装 P03/P04/P06 已冻结组件，不允许 P07 临时补实现：

```text
e01-eval source-freeze normalize-annotations --repo-root PATH --batch-id ID --guarded-fs
e01-eval source-freeze project-glossaries --repo-root PATH --batch-id ID --roundtrip-upstream-loader
e01-eval source-freeze structural-universes --repo-root PATH --batch-id ID
e01-eval source-freeze ingest-source-reviews --repo-root PATH --batch-id ID --require-a-b --require-c-disagreements
e01-eval source-freeze finalize --repo-root PATH --batch-id ID --deny-target-access --contract-bundle PATH
e01-eval source-freeze verify --repo-root PATH --batch-id ID --deny-target-access --rehash-all --strict
```

### 11.6 Secret scanner（P13/P16共用）

P06必须实现并冻结两种实际调用都能接受的同一命令：

```text
e01-eval control scan-secrets --repo-root PATH --batch-id ID --scope mqm-auto --include-runtime --strict
e01-eval control scan-secrets --repo-root PATH --batch-id ID --include-tracked --include-untracked --include-runtime --strict
```

scanner按canonical realpath限制在repo/runtime scope内，不跟随逃逸symlink；至少一个include flag必填。若进程环境存在`OPENAI_API_KEY`，只在内存生成exact、JSON/shell/URL/base64变体做匹配，绝不输出或持久化secret；无key时仍扫描OpenAI key prefix、authorization header、env assignment、sentinel、未替换secret field和高置信credential patterns。finding只保存path、byte offset、pattern ID和match的salted digest，不保存原文；任一finding在`--strict`下非零退出，scanner不自动删改文件。fixture必须覆盖tracked/untracked/runtime、scope过滤、binary、symlink escape、exact/escaped secret和日志脱敏。

## 12. 工具/fork 决策与实现范围

`tool_strategy`是P02登记对象的immutable决定；`stage_action`只描述P06对该对象所做动作，后续运行阶段复用实现也不能改strategy。

| tool object | tool_strategy | P06 stage_action |
| --- | --- | --- |
| `e01.proxy_review_harness`（packet/dispatch/validator） | `NEW_IMPLEMENTATION` | `CREATE_IMPLEMENTATION`；真实reviewer Agent只由P07/P14/P15创建 |
| 旧 review/GEMBA/report脚本 | `DO_NOT_FORK` | `—`，不生成action row |
| `upstream_capability.*`（ArticleIR/Repair/HITL） | `PROBE_ONLY` | `—`；P06不运行真实probe且绝不复制被测机制 |
| `e01.capability_probe_harness` | `NEW_IMPLEMENTATION` | `CREATE_IMPLEMENTATION` |
| `e01.report_capability_core`（capability/pathology/ledger/report/verifier） | `NEW_IMPLEMENTATION` | `CREATE_IMPLEMENTATION` |
| P03 pinned raster extractor/DPI contract | `READ_ONLY_REFERENCE` | `CONSUME_READ_ONLY` |

```text
evaluation/e01/src/e01_eval/proxy_review/**
evaluation/e01/src/e01_eval/capability/**
evaluation/e01/src/e01_eval/pathology/**
evaluation/e01/src/e01_eval/report/**
evaluation/e01/src/e01_eval/verify/**
evaluation/e01/src/e01_eval/cli.py
evaluation/e01/pyproject.toml
evaluation/e01/uv.lock
evaluation/e01/prompts/proxy_*.v1.md
evaluation/e01/contracts/proxy_*.v1.json
evaluation/e01/contracts/proxy_reviewer_runtime.v1.json
evaluation/e01/contracts/blinding_contract.v1.json
evaluation/e01/contracts/seam_arm_join_key.v1.json
evaluation/e01/contracts/capability_contract.v1.json
evaluation/e01/contracts/pathology_contract.v1.json
evaluation/e01/contracts/report_contract.v1.json
evaluation/e01/contracts/build/P06/**
evaluation/e01/schemas/review_*.json
evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json
evaluation/e01/tests/fixtures/proxy/**
evaluation/e01/tests/fixtures/capability/**
evaluation/e01/tests/fixtures/report/**
evaluation/e01/reports/${E01_BATCH_ID}/build/P06_proxy_capability_report_build.json
${E01_HANDOFF_PATH}
${E01_RECEIPT_PATH}
```

共享 `cli.py`、`pyproject.toml`、`uv.lock` 只能追加本节 command registration及确有需要的 evaluation-only pinned dependency，禁止重排或升级无关依赖。唯一 tracked写入限上述 P06文件。禁止真实 target/reviewer/API/blind map、产品/data/既有合同修改。

## 13. 离线 fixtures 与测试

fixtures必须实际运行第11节每条production CLI和第7.2节状态机，证明：A看不到B/arm/P05；source/target/pathology全部以requested `gpt-5.6-sol/high/fork_turns=none`调用；spawn terminal恰覆盖`SPAWN_ACCEPTED|SPAWN_REJECTED_CONFIRMED_NO_AGENT|SPAWN_AMBIGUOUS`，五个封闭rejection code逐一验证映射，明确拒绝不冒充ambiguous，runtime未暴露actual配置不是阻塞；`shard_id` 从`s0001`开始且task name只有小写`[a-z0-9_]`；dispatch plan不含未支持的`tools_allowed`或multimodal参数；每个task只含一个匿名packet path和封闭crop allowlist，越界/symlink/hash漂移被拒；spawn message只允许`view_image`访问列出的crop并明确披露`INSTRUCTION_AND_PACKET_ONLY`；wave1 alignment C seal前raw/PDF variant packet数为0，seal后wave2各自生成且携带同一ledger hash；重复build/agreement/finalize byte-identical且跨wave append-only；C disagreement只有`c_disagreement`一份canonical manifest；raw/PDF variant独立；C只含分歧且不能补A/B；source三family存在；dispatch intent crash可recover或`SPAWN_AMBIGUOUS`且绝不respawn；schema repair payload intent必须先于same-Agent followup delivery intent，followup terminal恰覆盖`REPAIR_FOLLOWUP_ACCEPTED|REPAIR_FOLLOWUP_REJECTED_CONFIRMED_NO_DELIVERY|REPAIR_FOLLOWUP_AMBIGUOUS`，只在明确未投递+closed receipt+主控disposition后允许连续`d0002`，accepted/pending与ambiguous均不得重复followup，且最多一response；role seal守恒；invalid required item使包含stratum FAILED但其他document成功；每个stratum pooled κ/weightedκ/F1/Spearman边界；multi-label page在label内一次且overall唯一；pathology按historical/new/upstream-capability arms、K与ties；repair residual metric typed unsupported且proxy只enrich case；双证据probe；source-reference zero-case、drop-cap逐arm 4项、arm-neutral pair key和arm-specific operand key、cross-arm lock守恒；report不缩分母、42个final paths唯一；final verify可抓错。

```bash
uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_proxy_packet_sanitization.py
uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_proxy_dispatch_journal.py
uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_proxy_review_schema.py
uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_proxy_agreement.py
uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_capability_probe.py
uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_pathology_selection.py
uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_report_and_final_verify.py
uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_p16_cli_contract.py
uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_secret_scanner.py
uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_p06_production_cli.py
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy verify-offline-fixtures --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval contracts bundle-evaluators --out evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json --require-stages P02,P03,P04,P05,P06 --expected-handlers 81
uv run --frozen --no-sync --project evaluation/e01 e01-eval contracts verify-evaluator-bundle --bundle evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json --rehash-all --expected-handlers 81
```

## 14. Executor handoff、receipt 与停止

build report 必须给出：production command覆盖率100%；真实 reviewer/target/API均0；固定 requested reviewer config=`gpt-5.6-sol/high/none`、spawn-call acceptance fixture和`actual_configuration_exposure`披露；`isolation_level=INSTRUCTION_AND_PACKET_ONLY`；packet/crop allowlist leak fixture failures=0；duplicate dispatch/repair/ambiguous respawn paths=0；canonical path conflicts=0；所有公式golden通过；bundle完整。

第13节每个test只能通过`record-executor-test`实际执行并原子生成`${E01_STAGE_DIR}/tests/<command-id>.json`。tracked实现/build report提交后追加`HEAD_ADVANCED`；恢复已提交未入链commits先追加`RECOVERED_HEAD_ADVANCE`。artifact/receipt inputs只能由`build-artifact-index`和`build-receipt-input`创建；二者与prior index就绪后追加`TERMINAL_PREPARED`，再写handoff/receipt。receipt四个HEAD由writer派生，调用方只传`--accepted-head`。

`receipt_write_input.invariants`只能含六个boolean key：`plan_hashes_unchanged,branch_unchanged,worktree_unchanged,protected_hashes_unchanged,stage_scope_respected,next_stage_started`；所有闭合路径最后一项false。reviewer/API计数、path conflict、formula/bundle覆盖等build facts只进build report/artifact index。只有READY next=P07；blocked/aborted必须CLI next=`NONE`并给block code/evidence，writer将其派生为JSON null。identity前preflight失败不建receipt；可恢复turn中断保持open等待`RESUME_OPEN`。

```bash
test -d "${E01_STAGE_DIR}" && test -f "${E01_PRIOR_RECEIPT_INDEX}"
git merge-base --is-ancestor "${E01_ACCEPTED_HEAD}" "$(git rev-parse HEAD)"
: "${E01_TERMINAL_SEQUENCE:?controller must pass next six-digit journal sequence}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-executor-test \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --command-id p06_test_suite \
  --argv-redacted-json '["uv","run","--frozen","--no-sync","--project","evaluation/e01","pytest","-p","no:cacheprovider","-q","evaluation/e01/tests/test_proxy_packet_sanitization.py","evaluation/e01/tests/test_proxy_dispatch_journal.py","evaluation/e01/tests/test_proxy_review_schema.py","evaluation/e01/tests/test_proxy_agreement.py","evaluation/e01/tests/test_capability_probe.py","evaluation/e01/tests/test_pathology_selection.py","evaluation/e01/tests/test_report_and_final_verify.py","evaluation/e01/tests/test_p16_cli_contract.py","evaluation/e01/tests/test_secret_scanner.py","evaluation/e01/tests/test_p06_production_cli.py"]' \
  --out "${E01_STAGE_DIR}/tests/p06_test_suite.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_proxy_packet_sanitization.py evaluation/e01/tests/test_proxy_dispatch_journal.py evaluation/e01/tests/test_proxy_review_schema.py evaluation/e01/tests/test_proxy_agreement.py evaluation/e01/tests/test_capability_probe.py evaluation/e01/tests/test_pathology_selection.py evaluation/e01/tests/test_report_and_final_verify.py evaluation/e01/tests/test_p16_cli_contract.py evaluation/e01/tests/test_secret_scanner.py evaluation/e01/tests/test_p06_production_cli.py
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-artifact-index \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" \
  --artifact-spec 'p06_build_report|evaluation/e01/reports/'"${E01_BATCH_ID}"'/build/P06_proxy_capability_report_build.json|e01.p06_proxy_capability_report_build.v1|INTERNAL|application/json' \
  --artifact-spec 'p06_build_manifest|evaluation/e01/contracts/build/P06/build_manifest.lock.json|e01.contract_build_manifest.v1|INTERNAL|application/json' \
  --artifact-spec 'p06_evaluator_bundle|evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json|e01.evaluator_contract_bundle.v1|INTERNAL|application/json' \
  --out "${E01_ARTIFACT_INDEX}"
case "${E01_EXECUTOR_OUTCOME}" in
  READY_FOR_VALIDATION) E01_RECEIPT_BRANCH=(--next-stage P07) ;;
  BLOCKED_EXTERNAL|BLOCKED_AUTHORITY|BLOCKED_PERMISSION|BLOCKED_PLAN_AMBIGUITY|ABORTED_PROTOCOL)
    : "${E01_BLOCK_CODE:?missing block code}"; : "${E01_BLOCK_EVIDENCE_REF:?missing block evidence}"
    E01_RECEIPT_BRANCH=(--next-stage NONE --block-code "${E01_BLOCK_CODE}" --block-evidence-ref "${E01_BLOCK_EVIDENCE_REF}") ;;
  *) exit 64 ;;
esac
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-receipt-input \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --executor-agent-id "${E01_EXECUTOR_AGENT_ID}" \
  --executor-outcome "${E01_EXECUTOR_OUTCOME}" --test-result "${E01_STAGE_DIR}/tests/p06_test_suite.json" \
  --invariant plan_hashes_unchanged=true --invariant branch_unchanged=true \
  --invariant worktree_unchanged=true --invariant protected_hashes_unchanged=true \
  --invariant stage_scope_respected=true --invariant next_stage_started=false \
  --output-artifact-id p06_build_report --output-artifact-id p06_build_manifest \
  --output-artifact-id p06_evaluator_bundle "${E01_RECEIPT_BRANCH[@]}" --out "${E01_RECEIPT_INPUT}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-journal-payload \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --event-type TERMINAL_PREPARED \
  --evidence-ref "artifact_index=${E01_ARTIFACT_INDEX}" \
  --evidence-ref "receipt_input=${E01_RECEIPT_INPUT}" \
  --evidence-ref "prior_index=${E01_PRIOR_RECEIPT_INDEX}" \
  --out "${E01_STAGE_DIR}/journal/payloads/terminal_prepared.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control append-stage-journal \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --sequence "${E01_TERMINAL_SEQUENCE}" \
  --event-type TERMINAL_PREPARED --payload "${E01_STAGE_DIR}/journal/payloads/terminal_prepared.json" \
  --out "${E01_STAGE_DIR}/journal/events/${E01_TERMINAL_SEQUENCE}.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-stage-journal --attempt-identity "${E01_ATTEMPT_IDENTITY}" --strict --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-handoff --stage "${E01_STAGE_ID}" --batch-id "${E01_BATCH_ID}" --attempt-id "${E01_ATTEMPT_ID}" --artifact-index "${E01_ARTIFACT_INDEX}" --out "${E01_HANDOFF_PATH}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-receipt --stage "${E01_STAGE_ID}" --batch-id "${E01_BATCH_ID}" --attempt-id "${E01_ATTEMPT_ID}" --plan "${E01_STAGE_PLAN}" --accepted-head "${E01_ACCEPTED_HEAD}" --receipt-input "${E01_RECEIPT_INPUT}" --handoff "${E01_HANDOFF_PATH}" --prior-receipt-index "${E01_PRIOR_RECEIPT_INDEX}" --out "${E01_RECEIPT_PATH}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "${E01_RECEIPT_PATH}" --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "${E01_RECEIPT_PATH}" --rehash-all
```

build manifest必须逐文件列出第3/12节其余prompt/contract/schema/formula/threshold/rubric/test fixture及hash，verifier递归重哈希拒绝漏项；prior index精确列P01–P05。executor不得写PASS；建议提交：`eval(e01): freeze proxy capability and reporting tools`。写receipt后停止。

## 15. 主控只读验收

```bash
: "${E01_VERIFY_TMP:?controller must pass an existing temp directory outside the repo}"
E01_RECEIPT_OUTCOME="$(jq -er '.executor_outcome' "${E01_RECEIPT_PATH}")"
case "${E01_RECEIPT_OUTCOME}" in
  READY_FOR_VALIDATION) ;;
  BLOCKED_EXTERNAL) E01_CONTROLLER_CONCLUSION=PAUSED_EXTERNAL ;;
  BLOCKED_AUTHORITY) E01_CONTROLLER_CONCLUSION=PAUSED_AUTHORITY ;;
  BLOCKED_PERMISSION) E01_CONTROLLER_CONCLUSION=PAUSED_PERMISSION ;;
  BLOCKED_PLAN_AMBIGUITY) E01_CONTROLLER_CONCLUSION=PAUSED_PLAN_AMBIGUITY ;;
  ABORTED_PROTOCOL) E01_CONTROLLER_CONCLUSION=PAUSED_PROTOCOL ;;
  *) exit 64 ;;
esac
if [ "${E01_RECEIPT_OUTCOME}" != READY_FOR_VALIDATION ]; then
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "${E01_RECEIPT_PATH}" --strict
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "${E01_RECEIPT_PATH}" --rehash-all
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-stage-journal --attempt-identity "${E01_ATTEMPT_IDENTITY}" --strict --rehash-all
  exit 75
fi
: "${E01_ACCEPTANCE_OUTCOME:?must be STAGE_ACCEPTED or STAGE_ACCEPTED_WITH_DATA_FAILURES}"
E01_HEAD_SHA="$(jq -er '.head_sha' "${E01_RECEIPT_PATH}")"
E01_VERIFY_TMP_REAL="$(python -B -c 'import os,sys; print(os.path.realpath(sys.argv[1]))' "${E01_VERIFY_TMP}")"
case "${E01_VERIFY_TMP_REAL}" in "${E01_REPO_ROOT}"|"${E01_REPO_ROOT}"/*) exit 64 ;; esac
export TMPDIR="${E01_VERIFY_TMP_REAL}" XDG_CACHE_HOME="${E01_VERIFY_TMP_REAL}/xdg-cache" UV_CACHE_DIR="${E01_VERIFY_TMP_REAL}/uv-cache" PYTHONDONTWRITEBYTECODE=1
E01_VALIDATION_DIR=".runtime/e01/${E01_BATCH_ID}/control/controller/validation/P06/${E01_ATTEMPT_ID}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control begin-controller-validation \
  --batch-id "${E01_BATCH_ID}" --stage P06 --attempt-id "${E01_ATTEMPT_ID}" \
  --receipt "${E01_RECEIPT_PATH}" --handoff "${E01_HANDOFF_PATH}" \
  --expected-head "${E01_HEAD_SHA}" --plan "${E01_STAGE_PLAN}" \
  --expect-command p06_receipt_strict --expect-command p06_handoff_rehash \
  --expect-command p06_proxy_fixtures --expect-command p06_bundle_rehash \
  --expect-command p06_test_suite --expect-command p06_stage_journal \
  --expect-command p06_git_scope \
  --out "${E01_VALIDATION_DIR}/validation_intent.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p06_receipt_strict \
  --argv-redacted-json "$(jq -cn --arg p "${E01_RECEIPT_PATH}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-receipt","--receipt",$p,"--strict"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p06_receipt_strict.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "${E01_RECEIPT_PATH}" --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p06_handoff_rehash \
  --argv-redacted-json "$(jq -cn --arg p "${E01_RECEIPT_PATH}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-handoff","--receipt",$p,"--rehash-all"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p06_handoff_rehash.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "${E01_RECEIPT_PATH}" --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p06_proxy_fixtures \
  --argv-redacted-json '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","proxy","verify-offline-fixtures","--strict"]' \
  --out "${E01_VALIDATION_DIR}/verifier_results/p06_proxy_fixtures.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy verify-offline-fixtures --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p06_bundle_rehash \
  --argv-redacted-json '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","contracts","verify-evaluator-bundle","--bundle","evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json","--rehash-all","--expected-handlers","81"]' \
  --out "${E01_VALIDATION_DIR}/verifier_results/p06_bundle_rehash.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval contracts verify-evaluator-bundle --bundle evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json --rehash-all --expected-handlers 81
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p06_test_suite \
  --argv-redacted-json '["uv","run","--frozen","--no-sync","--project","evaluation/e01","pytest","-p","no:cacheprovider","-q","evaluation/e01/tests/test_proxy_packet_sanitization.py","evaluation/e01/tests/test_proxy_dispatch_journal.py","evaluation/e01/tests/test_proxy_review_schema.py","evaluation/e01/tests/test_proxy_agreement.py","evaluation/e01/tests/test_capability_probe.py","evaluation/e01/tests/test_pathology_selection.py","evaluation/e01/tests/test_report_and_final_verify.py","evaluation/e01/tests/test_p16_cli_contract.py","evaluation/e01/tests/test_secret_scanner.py","evaluation/e01/tests/test_p06_production_cli.py"]' \
  --out "${E01_VALIDATION_DIR}/verifier_results/p06_test_suite.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_proxy_packet_sanitization.py evaluation/e01/tests/test_proxy_dispatch_journal.py evaluation/e01/tests/test_proxy_review_schema.py evaluation/e01/tests/test_proxy_agreement.py evaluation/e01/tests/test_capability_probe.py evaluation/e01/tests/test_pathology_selection.py evaluation/e01/tests/test_report_and_final_verify.py evaluation/e01/tests/test_p16_cli_contract.py evaluation/e01/tests/test_secret_scanner.py evaluation/e01/tests/test_p06_production_cli.py
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p06_stage_journal \
  --argv-redacted-json "$(jq -cn --arg p "${E01_ATTEMPT_IDENTITY}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-stage-journal","--attempt-identity",$p,"--strict","--rehash-all"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p06_stage_journal.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-stage-journal --attempt-identity "${E01_ATTEMPT_IDENTITY}" --strict --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p06_git_scope \
  --argv-redacted-json "$(jq -cn --arg b "${E01_ACCEPTED_HEAD}" --arg h "${E01_HEAD_SHA}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-git-scope","--stage","P06","--accepted-head",$b,"--head",$h]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p06_git_scope.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-git-scope --stage P06 --accepted-head "${E01_ACCEPTED_HEAD}" --head "${E01_HEAD_SHA}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control seal-controller-verifier-index \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --results-dir "${E01_VALIDATION_DIR}/verifier_results" \
  --out "${E01_VALIDATION_DIR}/verifier_index.lock.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-controller-acceptance \
  --validation-intent "${E01_VALIDATION_DIR}/validation_intent.json" \
  --verifier-index "${E01_VALIDATION_DIR}/verifier_index.lock.json" \
  --acceptance-outcome "${E01_ACCEPTANCE_OUTCOME}" \
  --out ".runtime/e01/${E01_BATCH_ID}/control/controller/accepted/P06.json"
```

非READY分支在三项只读复验后以75暂停，不创建controller acceptance，也不启动P07。阻塞解除或修复获批后，主控必须运行`write-controller-disposition --batch-id "${E01_BATCH_ID}" --stage P06 --closed-attempt-id ... --receipt ... --receipt-sha256 ... --controller-conclusion "${E01_CONTROLLER_CONCLUSION}" --authorized-next-attempt-id ... --resolution-evidence-ref ... --out ".runtime/e01/${E01_BATCH_ID}/control/controller/dispositions/P06/${E01_ATTEMPT_ID}.json"`；随后只可开启同stage的`NEW_AFTER_DISPOSITION`，accepted head保持closed receipt的logical accepted head，working base/current HEAD等于closed receipt head。不得为非READY receipt写acceptance或开启P07。

主控的七条 verifier 只能通过 `record-controller-verifier` 执行，全部 frozen/no-sync；pytest 关闭 cache 并使用 repo 外临时目录。主控另从已重哈希 handoff 检查全部 P01–P05保护 hash以及 build report 的零真实输入/调用。只有 sealed verifier index 和 canonical P06 controller acceptance 均写入后才可开启 P07。
