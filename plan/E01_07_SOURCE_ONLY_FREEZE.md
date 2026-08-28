# P07 执行计划：source-only 数据、代理复核与全部评价 universe 冻结

## 1. 执行者、任务和硬停止点

本计划只交给P07专用写入Agent `e01_p07_executor`。这是第一次读取真实source和人工source-side标注；目标是把后续所有分母、source operands、glossary CSV、阈值引用、review shards与历史产物引用冻结。P07需要创建独立A/B/C reviewer Agent完成source-only ambiguous decisions，但不得读取任何历史/新target bytes，不得调用翻译或judge API；写receipt后停止，不能执行P08。

P07 只运行 P03/P04/P06 已验收 production commands；禁止在本阶段修 evaluator。命令缺失或算法 bug 时，executor 必须写 `executor_outcome=ABORTED_PROTOCOL` 的关闭 receipt 并停止；主控据此得出 `PAUSED_PROTOCOL`，不得把 controller conclusion 写进 executor receipt。已验收的责任 build stage 不得在同batch重开，只有用户授权新batch后才能修正。

## 2. 前置变量与精确 runtime 路径

```bash
: "${E01_REPO_ROOT:?missing E01_REPO_ROOT}"
: "${E01_BATCH_ID:?missing E01_BATCH_ID}"
: "${E01_STAGE_ID:?missing E01_STAGE_ID}"
: "${E01_ATTEMPT_ID:?missing E01_ATTEMPT_ID}"
: "${E01_ATTEMPT_MODE:?missing E01_ATTEMPT_MODE}"
: "${E01_DISPATCH_GENERATION:?missing E01_DISPATCH_GENERATION}"
: "${E01_CONTROLLER_DISPOSITION:?missing E01_CONTROLLER_DISPOSITION}"
: "${E01_CONTROLLER_DISPOSITION_SHA256:?missing E01_CONTROLLER_DISPOSITION_SHA256}"
: "${E01_BASE_SHA:?missing E01_BASE_SHA}"
: "${E01_ACCEPTED_HEAD:?missing E01_ACCEPTED_HEAD}"
: "${E01_PREV_ACCEPTANCE:?missing E01_PREV_ACCEPTANCE}"
: "${E01_PREV_ACCEPTANCE_SHA256:?missing E01_PREV_ACCEPTANCE_SHA256}"
: "${E01_PREV_RECEIPT:?missing E01_PREV_RECEIPT}"
: "${E01_PREV_RECEIPT_SHA256:?missing E01_PREV_RECEIPT_SHA256}"
: "${E01_PREV_HANDOFF:?missing E01_PREV_HANDOFF}"
: "${E01_PREV_HANDOFF_SHA256:?missing E01_PREV_HANDOFF_SHA256}"
: "${E01_PREV_ATTEMPT_ID:?missing E01_PREV_ATTEMPT_ID}"
: "${E01_STAGE_PLAN:?missing E01_STAGE_PLAN}"
: "${E01_EXECUTOR_AGENT_ID:?missing E01_EXECUTOR_AGENT_ID}"

test "${E01_STAGE_ID}" = P07
case "${E01_ATTEMPT_ID}" in attempt-[0-9][0-9][0-9]) ;; *) exit 64 ;; esac
case "${E01_DISPATCH_GENERATION}" in [0-9][0-9][0-9][0-9][0-9][0-9]) ;; *) exit 64 ;; esac
test "${E01_STAGE_PLAN}" = plan/E01_07_SOURCE_ONLY_FREEZE.md
E01_STAGE_DIR=".runtime/e01/${E01_BATCH_ID}/control/stages/${E01_STAGE_ID}/${E01_ATTEMPT_ID}"
E01_ATTEMPT_IDENTITY="${E01_STAGE_DIR}/attempt_identity.json"
cd "${E01_REPO_ROOT}"
test "$(git rev-parse --show-toplevel)" = "${E01_REPO_ROOT}"
git cat-file -e "${E01_ACCEPTED_HEAD}^{commit}"
git cat-file -e "${E01_BASE_SHA}^{commit}"
test "$(git rev-parse HEAD)" = "${E01_BASE_SHA}"
git merge-base --is-ancestor "${E01_ACCEPTED_HEAD}" "${E01_BASE_SHA}"
case "${E01_PREV_ATTEMPT_ID}" in attempt-[0-9][0-9][0-9]) ;; *) exit 64 ;; esac

# 这是 attempt 创建前的唯一 predecessor preflight；失败时直接停止，不写 P07 receipt。
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-accepted-predecessor \
  --acceptance "${E01_PREV_ACCEPTANCE}" \
  --acceptance-sha256 "${E01_PREV_ACCEPTANCE_SHA256}" \
  --receipt "${E01_PREV_RECEIPT}" \
  --receipt-sha256 "${E01_PREV_RECEIPT_SHA256}" \
  --handoff "${E01_PREV_HANDOFF}" \
  --handoff-sha256 "${E01_PREV_HANDOFF_SHA256}" \
  --attempt-id "${E01_PREV_ATTEMPT_ID}" --expected-stage P06 \
  --batch-id "${E01_BATCH_ID}" --accepted-head "${E01_ACCEPTED_HEAD}" --strict
test "$(uv run --frozen --no-sync --project evaluation/e01 e01-eval control accepted-head --acceptance "${E01_PREV_ACCEPTANCE}")" = "${E01_ACCEPTED_HEAD}"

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
E01_SOURCE_REVIEW_ROOT=".runtime/e01/${E01_BATCH_ID}/proxy/source"
```

`E01_ATTEMPT_MODE`、dispatch generation、双 HEAD、disposition 及其 SHA 必须由主控显式派发。上面的 P06 predecessor preflight 在 attempt identity 之前执行；它失败时直接停止，由主控报告 `PAUSED_PROTOCOL`，不得创建 P07 attempt 或伪造 blocked receipt。preflight 通过后，`init-stage-attempt` 才是任何业务读写或 `mkdir` 前的唯一写入口。`NEW` 固定为 attempt-001/generation-000001 且 accepted=base=current；`NEW_AFTER_DISPOSITION` 固定新 attempt/generation-000001、base=current=关闭 receipt HEAD 而 accepted head 保持 P06 锚点；`RESUME_OPEN` 固定同一未关闭 attempt 的下一 generation、base=current，并由 dispatch/journal 证明它是 attempt origin 的 descendant。执行者不得扫描 attempt 目录、自造 attempt/generation、按最大值、mtime 或 `latest` 猜测。

## 3. 开始前 rehash：先验证 81/81 evaluator bundle

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "${E01_PREV_RECEIPT}" --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "${E01_PREV_RECEIPT}" --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt-chain --tip-acceptance "${E01_PREV_ACCEPTANCE}" --tip-acceptance-sha256 "${E01_PREV_ACCEPTANCE_SHA256}" --from P01 --through P06 --rehash-all --out "${E01_PRIOR_RECEIPT_INDEX}"
test -f "${E01_PRIOR_RECEIPT_INDEX}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval contracts verify-evaluator-bundle --bundle evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json --rehash-all --expected-handlers 81
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-contracts --require-all-registered --reject-unassigned
```

先用 P02 的 canonical `build-journal-payload` + `append-stage-journal` 写入 `PREDECESSOR_VERIFIED`，payload 绑定上述 P06 acceptance/receipt/handoff path+hash 与 prior-chain hash；所有里程碑、review spawn intent/result、HEAD 前进和 terminal preparation 也必须使用同一 append-only journal。另重哈希 P01 的 product/source/annotation/historical/capability/tool locks和 P02–P06全部 accepted handoff。bundle不是81/81、任一 formula/rubric ref pending、`frozen_before_target`不是true、owner不符或 protected hash漂移时，在 attempt 已创建后按第14节关闭为 `ABORTED_PROTOCOL`；不得开始 source读取。

## 4. 精确 allowlist 与 denylist

### 4.1 允许读取

GuardedFS 只允许：

1. `evaluation/e01/frozen/audit/source_manifest.lock.json` 中列出的12个精确 source PDF path+SHA；
2. `corpus/manifest.json` 的删除 `baseline` 后视图；
3. `corpus/registry.user.json`；
4. `corpus/page_labels.json`；
5. `corpus/chain_labels.user.json` 的净化视图；
6. P01 `annotation_inventory.lock.json` 精确列出的 `reviews/*.decisions.json`；
7. P01 精确标识的 `reviews/column_pairs.adjudication.json` 净化视图；
8. P01–P06 accepted locks/contracts/code/fixtures；
9. 本阶段自己在 `evaluation/e01/frozen/source/**` 和 `E01_SOURCE_REVIEW_ROOT` 写出的文件。

不能把 `reviews/**`、`corpus/**` 或 `examples/ci/**` 整棵加入 allowlist。每次 open 必须匹配 canonical resolved path和 expected SHA/schema pointer。

### 4.2 明确禁止

```text
reviews/*.review.json
reviews/*.review.html
P01 标为 MACHINE_REVIEW_DRAFT 或 DERIVED_REVIEW_HTML 的任何文件
examples/ci/output_baseline/**
examples/ci/output_gpt4o_terms_once_v1/**
任何 target PDF、target screenshot、target sidecar、tracking、log、cache、旧报告
```

净化必须删除：manifest 的 `baseline`；column pair 的 `measured_score`/`source_measurement`；chain note 中旧 detector score/实现提示。保留 raw blob SHA和JSON pointer作 provenance，但不把被删内容传到处理器/reviewer。

## 5. 输入事实和 authority

本阶段验收固定事实：12文档、85页、5 en→zh+7 zh→en；73 page boundaries=9 positive+64 negative；24 scoped column pairs=16 continue+8 no；107 term decisions分布在8文档；53 page-kind decisions；4 drop-cap keep decisions，均 en→zh；0 flatten。

规范化 row至少含：annotation ID/kind、sample、source SHA、raw blob SHA/pointer、authority class、detected schema、migration codes、normalization version。authority封闭为：

```text
HUMAN_SOURCE_LABEL
HUMAN_DECISION
HUMAN_CANDIDATE_ADJUDICATION
HUMAN_METADATA
DERIVED_SOURCE_INVENTORY
AGENT_PROXY_SOURCE_ANNOTATION
```

机器 review/HTML不产生 row。

## 6. Glossary projection 与 source term universe

从9个 decisions文件投影107条人工 term mapping；按 sample生成8个 UTF-8-SIG CSV：

```text
evaluation/e01/frozen/source/glossaries/{sample_id}.csv
```

列精确为 `source,target,tgt_lng`。字符串逐字保留；不删除11个 nested关系；4个无术语sample不生成空CSV。每个CSV必须用当前受测 HEAD 原生 `Glossary.from_csv()` round-trip，loaded count等于人工 row count；方向错误、空字段、loader collision立即阻塞付费运行。

P03 source paragraphs + P04 occurrence census 生成每个 term candidate。确定性 accepted保留；ambiguous candidate进入 `source_term_occurrence` A/B/C。review packet只含匿名 sample、source term、source context/crop和候选span，不含 prescribed target、glossary CSV、target side信息。

守恒：

```text
107 decisions = occurrence-bearing + zero-occurrence + nested-shadowed + out-of-scope + extraction-failed
all occurrence candidates = deterministic accepted + proxy accepted + unresolved/rejected states
```

## 7. Seam、column 与完整 source A/B/C

### 7.1 固定 reviewer输入

- `source_seam_resolution`：25个 positive points全部由 A/B独立给完整 semantic unit/member spans/subtype；
- `source_column_boundary`：P04枚举的 full column transitions全部由 A/B判断 `mid_unit|clean|not_assessable`；
- `source_term_occurrence`：只审 deterministic ambiguous candidates。

既有24 column pair在 tuple精确匹配时覆盖 proxy label；16/8保留在独立 candidate-conditioned truth universe，不能吞进full proxy census。

### 7.2 物化 packet 与真实 Agent 协议

先运行 P06 `proxy build-source`。每个 reviewer task只引用一个匿名、canonical packet JSON和封闭的source crop清单：

```text
.runtime/e01/{batch}/proxy/source/packets/{family}/ab/packet_manifest.lock.json
.runtime/e01/{batch}/proxy/source/packets/{family}/ab/shards/{shard_id}.packet.lock.json
.runtime/e01/{batch}/proxy/source/packets/{family}/ab/media/{packet_id}/{image_id}.png
```

文本family的`allowed_crop_paths=[]`；需要视觉证据时，reviewer只可用`view_image`读取dispatch task列出的精确crop路径。prompt禁止shell、web、search、目录枚举、其他文件和其他reviewer结果。此处只声明`isolation_level=INSTRUCTION_AND_PACKET_ONLY`；当前接口不能强制工具白名单，因此不得声称OS/工具级隔离，也不得因为没有`tools_allowed`或多模态参数而阻塞。

#### 7.2.1 Dispatch plan 与 task identity

family顺序固定为`source_term_occurrence,source_seam_resolution,source_column_boundary`；shard size分别为20、10、20。universe先按canonical item ID的UTF-8 bytes字典序排列再切连续块。A/B使用同一边界但不同task/Agent；C只对分歧ID按同一size重切。

```text
LP(x1,...,xn) = concat(uint64_big_endian(byte_length(x_i)) || raw_bytes(x_i))
review_program_id = sha256(LP("proxy-review-program-v1",batch_id,"source",family,packet_manifest_sha256))
reviewer_role = lower(role), role in A|B|C
shard_id = "s" + four_digit_zero_padded_one_based_shard_number
generation = "g" + four_digit_zero_padded_one_based_generation
review_task_id = sha256(LP("proxy-review-task-v2",review_program_id,reviewer_role,shard_id,generation))
task_name = e01_source_{family}_{shard_id}_{reviewer_role}_{generation}_{review_task_id前12位}
```

P07必须逐字消费P06冻结的identity与generation materializer：role字段仍为原始`A|B|C`，generation record的`reviewer_role`为`a|b|c`；稳定逻辑键是`review_program_id × reviewer_role × shard_id`，`review_task_id/task_name`随generation变化。`shard_id`从`s0001`开始并匹配`^s[0-9]{4}$`，generation从`g0001`连续，完整`task_name`匹配`^[a-z0-9_]+$`。P07不得自行换formula、跳generation或改写packet/prompt/rubric hash。

每个`{role}.lock.json`的root keys恰为`schema_version,batch_id,phase,family,role,reviewer_role,packet_manifest_path,packet_manifest_sha256,prompt_sha256,rubric_sha256,response_schema_sha256,runtime,max_generation,tasks,dispatch_plan_sha256`。`runtime`恰含`model=gpt-5.6-sol,reasoning_effort=high,fork_turns=none,isolation_level=INSTRUCTION_AND_PACKET_ONLY`，`max_generation=g0002`。每个task恰含：

```text
review_program_id,reviewer_role,generation=g0001,review_task_id,task_name,shard_id,ordered_item_ids
prior_generation_terminal_ref=null,prior_generation_terminal_sha256=null
packet_sha256,prompt_sha256,rubric_sha256,response_schema_sha256
spawn_message_exact,spawn_message_sha256
repair_message_template_exact,repair_message_template_sha256
packet_path,packet_file_sha256,allowed_crop_paths,allowed_crop_hashes,isolation_level
```

所有path须位于本批`proxy/source/packets/`、无symlink/`..`/身份泄漏且hash匹配。生成命令：

```bash
for E01_SOURCE_FAMILY in source_term_occurrence source_seam_resolution source_column_boundary; do
  E01_PACKET_MANIFEST=".runtime/e01/${E01_BATCH_ID}/proxy/source/packets/${E01_SOURCE_FAMILY}/ab/packet_manifest.lock.json"
  for E01_ROLE in A B; do
    E01_DISPATCH_PLAN=".runtime/e01/${E01_BATCH_ID}/proxy/source/dispatch_plans/${E01_SOURCE_FAMILY}/${E01_ROLE}.lock.json"
    uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy dispatch-plan \
      --batch-id "${E01_BATCH_ID}" --phase source --family "${E01_SOURCE_FAMILY}" \
      --role "${E01_ROLE}" --packets "${E01_PACKET_MANIFEST}" --out "${E01_DISPATCH_PLAN}"
  done
done
```

#### 7.2.2 每个 task 的 generation lifecycle

executor按dispatch plan原始顺序取task object，重算message/packet/crop hashes，不从family/role重造ID或message。P06冻结的`review_program_id × lower(role) × shard_id`是稳定task identity；实际generation从`g0001`连续，最多`g0002`，每一代的唯一键和canonical目录都含generation。每代先以exclusive-create+fsync写`review_task_generation.v1` intent，并用P02 journal的`REVIEW_SPAWN_INTENT`绑定intent hash，之后才能精确调用一次：

   ```text
   collaboration.spawn_agent({
     task_name: current_generation.task_name,
     message: current_task.spawn_message_exact,
     fork_turns: "none",
     model: "gpt-5.6-sol",
     reasoning_effort: "high"
   })
   ```

spawn result只能是P02封闭的三值，并立即以immutable terminal result和`REVIEW_SPAWN_RESULT` journal event锁定：

```text
SPAWN_ACCEPTED
SPAWN_REJECTED_CONFIRMED_NO_AGENT
SPAWN_AMBIGUOUS
```

- `SPAWN_ACCEPTED`：必须保存真实Agent ID、调用结果hash和requested `gpt-5.6-sol/high/none`，立即`attach-agent`；状态随后只可单调为`RESPONSE_PENDING -> RESPONSE_RECEIVED -> RESPONSE_VALIDATED`，或`RESPONSE_SCHEMA_REJECTED|RESPONSE_TASK_FAILED`。Agent完成后executor把原始JSON bytes exclusive-create到该generation的`raw/base.response.json`并`ingest-response`；reviewer不写文件。
- `SPAWN_REJECTED_CONFIRMED_NO_AGENT`：只在协作工具明确证明未创建任何Agent时合法；必须保存原调用结果hash及`CAPACITY_UNAVAILABLE|PERMISSION_DENIED|TOOL_UNAVAILABLE|INVALID_REQUEST|OTHER_CONFIRMED_REJECTION`之一。当前attempt关闭receipt且`next_stage_suggested=null`：capacity/tool/明确外部拒绝映射`BLOCKED_EXTERNAL`，权限拒绝映射`BLOCKED_PERMISSION`，invalid request或无法唯一分类映射`ABORTED_PROTOCOL`。只有主控disposition明确授权后，新attempt才可按下一连续review generation重派；达到`g0002`上限仍明确拒绝则锁`REVIEW_FAILED`，不得再spawn。
- `SPAWN_AMBIGUOUS`：工具异常、超时、turn中断或runtime snapshot无法证明是否创建Agent时使用。它必须令当前task与P07为`ABORTED_PROTOCOL`，以后任何attempt都禁止对该task再次spawn；不能把runtime查询的零匹配猜成“明确未创建”。

`R=.runtime/e01/${E01_BATCH_ID}/proxy/source`。canonical路径按`R/task_generations/{review_program_id}/{reviewer_role}/{shard_id}/{generation}/`保存intent、spawn result、agent link、raw、validation和terminal，另有`R/runtime_snapshots/`与`R/role_seals/`。intent存在但spawn result缺失时绝不再次spawn：查询协作runtime后立即exclusive-create generation-specific recovery snapshot；唯一task_name匹配时用其真实ID恢复为`SPAWN_ACCEPTED`，零个或多个匹配一律锁`SPAWN_AMBIGUOUS`。只有已经锁定的`SPAWN_REJECTED_CONFIRMED_NO_AGENT|RESPONSE_SCHEMA_REJECTED|RESPONSE_TASK_FAILED`可以创建下一连续generation；`RESPONSE_PENDING`只attach/wait同一Agent。所有generation都保留，metric只消费唯一`RESPONSE_VALIDATED`代。

下一代只能由P06冻结命令生成，不能手工复制或改task：

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy next-generation \
  --batch-id "${E01_BATCH_ID}" --review-task-id "${E01_PRIOR_REVIEW_TASK_ID}" \
  --prior-generation-terminal "${E01_PRIOR_GENERATION_TERMINAL}"
```

命令自行验证前代terminal path/hash、生成恰好下一代`review_task_id/task_name`，并要求packet/prompt/rubric/schema hashes逐字不变。

dispatch/provenance不得要求spawn/list/attach返回actual model、reasoning effort或fork字段；runtime不暴露时写`actual_configuration_exposure=NOT_EXPOSED_BY_RUNTIME`并继续，不能据此阻塞。valid/not-assessable/failed terminal齐全后才`seal-role`。

#### 7.2.3 每个已接受 generation 最多一次同 Agent schema repair

base response invalid时，validation errors按`(json_pointer,validator,error_code)`排序。`repair-intent`从canonical dispatch task、base raw、排序errors和response schema确定性构造payload；payload必须复用同一`packet_path/packet_file_sha256/allowed_crop_paths/allowed_crop_hashes`，并绑定invalid raw SHA和errors SHA。exclusive-create并fsync`R/intents/{task}.repair-001.json`后，executor只调用一次：

```text
collaboration.followup_task({
  target: runtime_agent_id,
  message: repair_message_instance_exact
})
```

followup结果必须等价地区分：`REPAIR_FOLLOWUP_ACCEPTED`、`REPAIR_FOLLOWUP_REJECTED_CONFIRMED_NO_DELIVERY`、`REPAIR_FOLLOWUP_AMBIGUOUS`。只有工具明确证明消息未排队、未投递时才可写`REPAIR_FOLLOWUP_REJECTED_CONFIRMED_NO_DELIVERY`；其rejection code按上一节映射到`BLOCKED_EXTERNAL|BLOCKED_PERMISSION|ABORTED_PROTOCOL`关闭receipt，主控disposition后的新attempt可在同一reviewer generation内创建下一连续repair-delivery generation（上限2），并引用前一拒绝result hash。超时、异常或runtime零/多匹配都是`REPAIR_FOLLOWUP_AMBIGUOUS`，必须`ABORTED_PROTOCOL`且永久禁止再次followup。accepted但尚无回复只恢复等待同一Agent，不能重发。

accepted后立即`attach-repair`，唯一response exclusive-create到该generation的`raw/repair-001.response.json`并`ingest-repair-response`。repair intent/result也分别写`REVIEW_SPAWN_INTENT/REVIEW_SPAWN_RESULT` journal，stable key中带`repair-001`和delivery generation。禁止`repair-002`、在可见pending状态下第二次follow-up、新Agent或executor改JSON；修复后仍invalid则本reviewer generation=`RESPONSE_SCHEMA_REJECTED`，只在尚未达到`g0002`时才允许开启新的完整reviewer generation。

#### 7.2.4 A/B、仅分歧 C 与 final seal

A/B role seal后先计算并锁pre-adjudication agreement，再生成唯一`c_disagreement/disagreements.lock.json`及C packet manifest。C的task ID仍用上面LP公式，role=`C`，ordered IDs必须与disagreement集合相等；零分歧生成显式empty plan/role seal且不spawn。非空C执行相同intent→spawn→attach/recover→ingest及最多一次same-agent repair。

```bash
for E01_SOURCE_FAMILY in source_term_occurrence source_seam_resolution source_column_boundary; do
  uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy agreement \
    --batch-id "${E01_BATCH_ID}" --phase source --family "${E01_SOURCE_FAMILY}" --pre-adjudication
  uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy build-adjudication \
    --batch-id "${E01_BATCH_ID}" --phase source --family "${E01_SOURCE_FAMILY}" --disagreements-only
done
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy finalize --batch-id "${E01_BATCH_ID}" --phase source --source-only
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy verify-run --batch-id "${E01_BATCH_ID}" --phase source --require-a-b-complete --require-c-all-disagreements
```

### 7.3 隔离声明边界

validator可以证明匿名packet/crop allowlist、hash、`fork_turns=none`和A/B/C上下文分离；若response或runtime记录显示越界路径或外部证据，task无效。无法审计未记录的工具访问时只披露限制，不能宣称强制隔离。GuardedFS只约束executor命令，不能被描述为reviewer sandbox。

## 8. Source PDF、资产、结构与官方诊断 sites

在不看 target 的条件下由 P03/P04冻结：

- 85页 MediaBox/CropBox/rotation与pure-image status；
- PDF elements、source paragraphs、reading-order/column transition candidates；
- fixed image placements、furniture、primary grid；
- formula/placeholder identities；
- searchable query candidates；
- page-kind/drop-cap decisions；
- 25 seam points、73 page boundaries、24 scoped column truth和full column census。

`Courier-en.pdf`与`Courier-zh.pdf`只有在二者都属于 P01 source manifest时，才建立 source-source official editorial sites；只冻结唯一页/区域/接缝现象对应，不造句对/参考译文分数。无法唯一对应保留 unresolved。

历史 arm 的12个 PDF operand必须由 P01 `historical_artifacts.lock.json` 精确选择。P07只把其 artifact ID/path/SHA复制到 `historical_operand_refs.lock.json`，不打开、不重新glob、不读取bytes；P10再按这些refs intake和rehash。

## 9. 每个 universe 都必须有显式 lock

不得只把counts塞进一个大JSON。至少生成：

```text
evaluation/e01/frozen/source/source_allowlist.lock.json
evaluation/e01/frozen/source/annotation_manifest.lock.json
evaluation/e01/frozen/source/page_labels.normalized.jsonl
evaluation/e01/frozen/source/page_seams.normalized.jsonl
evaluation/e01/frozen/source/column_pairs.normalized.jsonl
evaluation/e01/frozen/source/term_decisions.normalized.jsonl
evaluation/e01/frozen/source/page_kind_decisions.normalized.jsonl
evaluation/e01/frozen/source/drop_cap_decisions.normalized.jsonl
evaluation/e01/frozen/source/document_universe.lock.json
evaluation/e01/frozen/source/page_universe.lock.json
evaluation/e01/frozen/source/source_paragraph_universe.lock.jsonl
evaluation/e01/frozen/source/page_boundary_universe.lock.json
evaluation/e01/frozen/source/scoped_column_truth_universe.lock.json
evaluation/e01/frozen/source/column_transition_universe.lock.json
evaluation/e01/frozen/source/positive_seam_universe.lock.jsonl
evaluation/e01/frozen/source/term_decision_universe.lock.json
evaluation/e01/frozen/source/term_occurrence_universe.lock.jsonl
evaluation/e01/frozen/source/page_kind_universe.lock.json
evaluation/e01/frozen/source/drop_cap_keep_universe.lock.json
evaluation/e01/frozen/source/fixed_asset_universe.lock.jsonl
evaluation/e01/frozen/source/page_furniture_universe.lock.jsonl
evaluation/e01/frozen/source/primary_grid_universe.lock.jsonl
evaluation/e01/frozen/source/reading_order_universe.lock.jsonl
evaluation/e01/frozen/source/formula_placeholder_universe.lock.jsonl
evaluation/e01/frozen/source/search_query_universe.lock.jsonl
evaluation/e01/frozen/source/pure_image_page_universe.lock.json
evaluation/e01/frozen/source/official_editorial_sites.lock.json
evaluation/e01/frozen/source/source_review_task_universe.lock.json
evaluation/e01/frozen/source/source_review_shards.lock.json
evaluation/e01/frozen/source/source_review_agreement.lock.json
evaluation/e01/frozen/source/blind_seed_commitment.lock.json
evaluation/e01/frozen/source/historical_operand_refs.lock.json
evaluation/e01/frozen/source/glossary_universe.lock.json
evaluation/e01/frozen/source/evaluation_freeze.lock.json
```

每个lock含 universe ID、source inputs/hashes、contract bundle SHA、row count、ordered item IDs、builder version、review seal hashes（若适用）和 content SHA。`evaluation_freeze.lock.json`只索引这些lock和 P03–P06 contracts；不得替代它们。

P07通过P06 blinding contract生成32-byte seed到`.runtime/e01/${E01_BATCH_ID}/blind/blind_seed.secret`，只把commitment写入上述lock；executor不得打印或手工读取seed。P10只能由`intake blind`消费该secret，主控只验commitment/hash。

## 10. 必须按序执行的 production commands

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval source-freeze normalize-annotations --repo-root . --batch-id "${E01_BATCH_ID}" --guarded-fs
uv run --frozen --no-sync --project evaluation/e01 e01-eval source-freeze project-glossaries --repo-root . --batch-id "${E01_BATCH_ID}" --roundtrip-upstream-loader
uv run --frozen --no-sync --project evaluation/e01 e01-eval pdf source-paragraphs --source-manifest evaluation/e01/frozen/audit/source_manifest.lock.json --out evaluation/e01/frozen/source/source_paragraph_universe.lock.jsonl
uv run --frozen --no-sync --project evaluation/e01 e01-eval source terms-census --repo-root . --batch-id "${E01_BATCH_ID}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval source seams-resolve --repo-root . --batch-id "${E01_BATCH_ID}" --candidates-only
uv run --frozen --no-sync --project evaluation/e01 e01-eval source column-census --repo-root . --batch-id "${E01_BATCH_ID}" --candidates-only
uv run --frozen --no-sync --project evaluation/e01 e01-eval source-freeze structural-universes --repo-root . --batch-id "${E01_BATCH_ID}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy build-source --batch-id "${E01_BATCH_ID}" --all-source-families --frozen-only
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy verify-packets --batch-id "${E01_BATCH_ID}" --phase source --deny-leaks --strict
```

接着按第7节逐 task运行 P06 durable dispatch命令。全部 role seal后：

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval source-freeze ingest-source-reviews --repo-root . --batch-id "${E01_BATCH_ID}" --require-a-b --require-c-disagreements
uv run --frozen --no-sync --project evaluation/e01 e01-eval source-freeze finalize --repo-root . --batch-id "${E01_BATCH_ID}" --deny-target-access --contract-bundle evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json
uv run --frozen --no-sync --project evaluation/e01 e01-eval source-freeze verify --repo-root . --batch-id "${E01_BATCH_ID}" --deny-target-access --rehash-all --strict
```

P03/P04/P06 build计划必须已实现本节所有CLI；P07不加代码。

## 11. 工具与 fork 策略

- P03/P04/P06 harness、GuardedFS、packet builder、durable dispatch、agreement这些object在P02 registry中的`tool_strategy=NEW_IMPLEMENTATION`保持不变；P07 的独立`stage_action=EXECUTE_FROZEN_IMPLEMENTATION`，只运行accepted handoff中哈希锁定的commands，不fork、不补代码；
- upstream `Glossary.from_csv()` 的object `tool_strategy=REUSE_UNCHANGED`，P07 `stage_action=CALL_UNCHANGED`，只做8个CSV round-trip；BabelDOC translator/layout/CLI本阶段不运行；
- `tools/eval_report.py`：`DO_NOT_FORK` 且不调用；
- A/B/C 是真实独立 Agent task，不是代码工具 fork；精确使用 `spawn_agent` 支持的 `task_name,message,fork_turns,model,reasoning_effort`。只有 executor 可调用协作调度工具；reviewer prompt把访问面限制为packet和列出的crop，但该限制属于`INSTRUCTION_AND_PACKET_ONLY`而非工具级强制；
- executor 只可使用本计划列出的 `uv/e01-eval`、`jq`、Git只读/提交和协作调度命令；不得调用翻译 API、自动 judge、浏览器、网络或 reviewer 工具。

所有stage action必须写入P02冻结的`stage_action.v1.json`格式并引用immutable object ID；不得因为“本阶段复用已冻结实现”而把object strategy从`NEW_IMPLEMENTATION`改成`REUSE_UNCHANGED`。

## 12. 允许写入与禁止动作

允许：`evaluation/e01/frozen/source/**`、`evaluation/e01/reports/${E01_BATCH_ID}/source_freeze_report.json`、`E01_SOURCE_REVIEW_ROOT/**`和canonical stage control files。禁止 evaluator/product/source/annotation/target修改、任何API、任何target open、解盲、改 universe以适配结果。

## 13. Accounting 与完成门禁

```text
12 documents
85 pages
73 page boundaries = 9 human positive + 64 human negative
24 scoped column truth = 16 positive + 8 negative
25 positive seams = resolved + unresolved
107 term decisions = all explicit occurrence states
53 page-kind decisions
4 keep drop-cap decisions; 0 flatten
all source A items = valid + failed/not-assessable
all source B items = valid + failed/not-assessable
all substantive A/B disagreements = C valid + C unresolved/failed
forbidden_open_attempts = 0
target_bytes_read = 0
machine_review_rows_consumed = 0
```

任何 source reviewer dispatch ambiguity、unsealed role、bundle漂移、glossary loader mismatch或 target canary open使 P07不能 `READY_FOR_VALIDATION`。

## 14. Executor receipt 写入与停止

先以 `eval(e01): freeze source-only evaluation universes` 提交本阶段允许的 tracked source locks/report；提交后 current HEAD固定，禁止再改 tracked bytes。随后才准备 receipt 输入并调用 writer。

提交前后的每个里程碑必须用P02 journal记录；产生commit时以`HEAD_ADVANCED`（恢复时为`RECOVERED_HEAD_ADVANCE`）绑定从`E01_ACCEPTED_HEAD`起的完整连续commit和changed-path digest。receipt发布前最后一条event必须是`TERMINAL_PREPARED`，同时绑定artifact index、receipt input和prior index的path/hash。全阶段scope verifier和主控diff始终使用`E01_ACCEPTED_HEAD..receipt.head_sha`，不得用最后一次`E01_BASE_SHA`截断。

必须按 P02 §11 准备：

```text
${E01_STAGE_DIR}/artifact_index.json
${E01_STAGE_DIR}/receipt_write_input.json
${E01_STAGE_DIR}/prior_accepted_receipts.json
```

`prior_accepted_receipts.json` 精确列 P01–P06 accepted receipts及其 controller acceptance path/hash。`build-artifact-index`与`build-receipt-input`只能消费正式producer产物和`record-executor-test`结果，不能手写JSON。READY分支固定`executor_outcome=READY_FOR_VALIDATION`、`--next-stage P08`；任何`BLOCKED_*|ABORTED_PROTOCOL`固定`--next-stage NONE`，writer在JSON中派生`next_stage_suggested=null`，并要求`--block-code`及至少一个`--block-evidence-ref`。receipt `invariants` 只允许共同六个boolean；source counts/review facts只进入artifact/report。

attempt创建后发生的所有硬停止都必须走完整关闭分支：authority漂移=`BLOCKED_AUTHORITY`，写权限=`BLOCKED_PERMISSION`，实验语义不唯一=`BLOCKED_PLAN_AMBIGUITY`，明确无Agent且可稍后重派=`BLOCKED_EXTERNAL`，dispatch/repair ambiguity、命令缺失、schema或协议破坏=`ABORTED_PROTOCOL`。`E01_BLOCK_EVIDENCE`必须是本attempt中已由正式producer封存的test result、runtime snapshot或report；先把它作为`block_evidence`加入artifact index，再运行：

下面五个`E01_*_UNCHANGED/RESPECTED`值必须从canonical verifier/test result逐项投影为字面量`true|false`；不得为了让writer通过而一律填true。

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-artifact-index \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" \
  --artifact-spec "block_evidence|${E01_BLOCK_EVIDENCE}|null|INTERNAL|application/json" \
  --out "${E01_ARTIFACT_INDEX}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-receipt-input \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" \
  --executor-agent-id "${E01_EXECUTOR_AGENT_ID}" \
  --executor-outcome "${E01_EXECUTOR_OUTCOME}" \
  --test-result "${E01_BLOCK_TEST_RESULT}" \
  --invariant "plan_hashes_unchanged=${E01_PLAN_HASHES_UNCHANGED}" --invariant "branch_unchanged=${E01_BRANCH_UNCHANGED}" \
  --invariant "worktree_unchanged=${E01_WORKTREE_UNCHANGED}" --invariant "protected_hashes_unchanged=${E01_PROTECTED_HASHES_UNCHANGED}" \
  --invariant "stage_scope_respected=${E01_STAGE_SCOPE_RESPECTED}" --invariant next_stage_started=false \
  --output-artifact-id block_evidence --next-stage NONE \
  --block-code "${E01_BLOCK_CODE}" --block-evidence-ref "${E01_BLOCK_EVIDENCE}" \
  --out "${E01_RECEIPT_INPUT}"
```

若只是Agent turn中断、已有`SPAWN_ACCEPTED/RESPONSE_PENDING`或其他可从journal恢复的未关闭工作，保持attempt open且不写receipt；主控只可派发同attempt下一`RESUME_OPEN` generation。predecessor preflight失败发生在attempt之前，也禁止运行本节writer。

READY或上述关闭分支完成canonical inputs并写`TERMINAL_PREPARED`后统一执行：

```bash
test -d "${E01_STAGE_DIR}" && test -f "${E01_ARTIFACT_INDEX}" && test -f "${E01_RECEIPT_INPUT}" && test -f "${E01_PRIOR_RECEIPT_INDEX}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-handoff --stage "${E01_STAGE_ID}" --batch-id "${E01_BATCH_ID}" --attempt-id "${E01_ATTEMPT_ID}" --artifact-index "${E01_ARTIFACT_INDEX}" --out "${E01_HANDOFF_PATH}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-receipt --stage "${E01_STAGE_ID}" --batch-id "${E01_BATCH_ID}" --attempt-id "${E01_ATTEMPT_ID}" --plan "${E01_STAGE_PLAN}" --accepted-head "${E01_ACCEPTED_HEAD}" --receipt-input "${E01_RECEIPT_INPUT}" --handoff "${E01_HANDOFF_PATH}" --prior-receipt-index "${E01_PRIOR_RECEIPT_INDEX}" --out "${E01_RECEIPT_PATH}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "${E01_RECEIPT_PATH}" --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "${E01_RECEIPT_PATH}" --rehash-all
```

executor不得写PASS或`PAUSED_*`、不得向用户作控制结论；receipt/handoff写完后立即停止，不得再commit、改HEAD或开启P08。主控只验收READY receipt；blocked/aborted receipt只用于映射底层`PAUSED_*`并决定是否写disposition。

## 15. 主控只读验收

```bash
: "${E01_VERIFY_TMP:?controller must pass an existing temp directory outside the repo}"
: "${E01_ACCEPTANCE_OUTCOME:?must be STAGE_ACCEPTED or STAGE_ACCEPTED_WITH_DATA_FAILURES}"
E01_HEAD_SHA="$(jq -er '.head_sha' "${E01_RECEIPT_PATH}")"
E01_RECEIPT_ACCEPTED_HEAD="$(jq -er '.accepted_head_sha | select(test("^[0-9a-f]{40}$"))' "${E01_RECEIPT_PATH}")"
test "${E01_RECEIPT_ACCEPTED_HEAD}" = "${E01_ACCEPTED_HEAD}"
E01_VERIFY_TMP_REAL="$(python -B -c 'import os,sys; print(os.path.realpath(sys.argv[1]))' "${E01_VERIFY_TMP}")"
case "${E01_VERIFY_TMP_REAL}" in "${E01_REPO_ROOT}"|"${E01_REPO_ROOT}"/*) exit 64 ;; esac
export TMPDIR="${E01_VERIFY_TMP_REAL}" XDG_CACHE_HOME="${E01_VERIFY_TMP_REAL}/xdg-cache" UV_CACHE_DIR="${E01_VERIFY_TMP_REAL}/uv-cache" PYTHONDONTWRITEBYTECODE=1
E01_VALIDATION_DIR=".runtime/e01/${E01_BATCH_ID}/control/controller/validation/P07/${E01_ATTEMPT_ID}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control begin-controller-validation \
  --batch-id "${E01_BATCH_ID}" --stage P07 --attempt-id "${E01_ATTEMPT_ID}" \
  --receipt "${E01_RECEIPT_PATH}" --handoff "${E01_HANDOFF_PATH}" \
  --expected-head "${E01_HEAD_SHA}" --plan "${E01_STAGE_PLAN}" \
  --expect-command p07_receipt_strict --expect-command p07_handoff_rehash \
  --expect-command p07_source_freeze --expect-command p07_proxy_provenance \
  --expect-command p07_bundle_rehash --expect-command p07_stage_journal \
  --expect-command p07_git_scope \
  --out "${E01_VALIDATION_DIR}/validation_intent.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p07_receipt_strict \
  --argv-redacted-json "$(jq -cn --arg p "${E01_RECEIPT_PATH}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-receipt","--receipt",$p,"--strict"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p07_receipt_strict.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "${E01_RECEIPT_PATH}" --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p07_handoff_rehash \
  --argv-redacted-json "$(jq -cn --arg p "${E01_RECEIPT_PATH}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-handoff","--receipt",$p,"--rehash-all"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p07_handoff_rehash.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "${E01_RECEIPT_PATH}" --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p07_source_freeze \
  --argv-redacted-json "$(jq -cn --arg b "${E01_BATCH_ID}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","source-freeze","verify","--repo-root",".","--batch-id",$b,"--deny-target-access","--rehash-all","--strict"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p07_source_freeze.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval source-freeze verify --repo-root . --batch-id "${E01_BATCH_ID}" --deny-target-access --rehash-all --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p07_proxy_provenance \
  --argv-redacted-json "$(jq -cn --arg b "${E01_BATCH_ID}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","proxy","audit-provenance","--batch-id",$b,"--phase","source","--require-distinct-agent-ids","--reject-human-labels"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p07_proxy_provenance.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy audit-provenance --batch-id "${E01_BATCH_ID}" --phase source --require-distinct-agent-ids --reject-human-labels
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p07_bundle_rehash \
  --argv-redacted-json '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","contracts","verify-evaluator-bundle","--bundle","evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json","--rehash-all","--expected-handlers","81"]' \
  --out "${E01_VALIDATION_DIR}/verifier_results/p07_bundle_rehash.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval contracts verify-evaluator-bundle --bundle evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json --rehash-all --expected-handlers 81
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p07_stage_journal \
  --argv-redacted-json "$(jq -cn --arg p "${E01_ATTEMPT_IDENTITY}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-stage-journal","--attempt-identity",$p,"--strict","--rehash-all"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p07_stage_journal.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-stage-journal --attempt-identity "${E01_ATTEMPT_IDENTITY}" --strict --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p07_git_scope \
  --argv-redacted-json "$(jq -cn --arg b "${E01_ACCEPTED_HEAD}" --arg h "${E01_HEAD_SHA}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-git-scope","--stage","P07","--accepted-head",$b,"--head",$h]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p07_git_scope.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-git-scope --stage P07 --accepted-head "${E01_ACCEPTED_HEAD}" --head "${E01_HEAD_SHA}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control seal-controller-verifier-index \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --results-dir "${E01_VALIDATION_DIR}/verifier_results" \
  --out "${E01_VALIDATION_DIR}/verifier_index.lock.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-controller-acceptance \
  --validation-intent "${E01_VALIDATION_DIR}/validation_intent.json" \
  --verifier-index "${E01_VALIDATION_DIR}/verifier_index.lock.json" \
  --acceptance-outcome "${E01_ACCEPTANCE_OUTCOME}" \
  --out ".runtime/e01/${E01_BATCH_ID}/control/controller/accepted/P07.json"
```

主控的七条 verifier 只能通过 `record-controller-verifier` 执行，全部 frozen/no-sync 且是只读检查；临时文件和缓存位于 repo 外。主控再从已重哈希 handoff 逐项核对第9节每个 lock存在、count守恒、review seals完整、历史refs来自P01且target bytes未读。只有 sealed verifier index 和 canonical P07 controller acceptance 均写入后才可开启 P08；P07验收后任何source lock变化都使后续batch失效。
