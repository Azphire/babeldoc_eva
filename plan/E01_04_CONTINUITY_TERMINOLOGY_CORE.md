# P04 执行计划：接缝、LTCR、术语证据与边界核心

## 1. 执行者、目标与停止点

本计划只交给P04专用写入Agent `e01_p04_executor`。主控只传变量、验收receipt、通过后创建P05专用Agent。P04必须实现P10的`intake map`、P12的全部production CLI，以及P07 source freeze所需的source-only resolver/census。它只使用synthetic fixtures；不得打开历史或新译文、不得调用模型、不得创建真实source freeze；写receipt后停止。

P02 只冻结共享 registry/status/schema；P04 独占冻结本模块的公式、aligner、normalization、tracking adapter、候选升级规则和异常语义。写 receipt 后停止。

## 2. 前置变量与精确输出位置

```bash
: "${E01_REPO_ROOT:?controller must pass canonical repo root}"
: "${E01_BATCH_ID:?missing E01_BATCH_ID}"
: "${E01_STAGE_ID:?must be P04}"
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

test "${E01_STAGE_ID}" = P04
case "${E01_ATTEMPT_ID}" in attempt-[0-9][0-9][0-9]) ;; *) exit 64 ;; esac
case "${E01_DISPATCH_GENERATION}" in [0-9][0-9][0-9][0-9][0-9][0-9]) ;; *) exit 64 ;; esac
test "${E01_STAGE_PLAN}" = plan/E01_04_CONTINUITY_TERMINOLOGY_CORE.md
cd "${E01_REPO_ROOT}"
git cat-file -e "${E01_ACCEPTED_HEAD}^{commit}"
git cat-file -e "${E01_BASE_SHA}^{commit}"
test "$(git rev-parse HEAD)" = "${E01_BASE_SHA}"
test "${E01_PREV_ACCEPTANCE}" = ".runtime/e01/${E01_BATCH_ID}/control/controller/accepted/P03.json"

# identity前的唯一preflight；失败立即停止且不建attempt/receipt。
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-accepted-predecessor \
  --acceptance "${E01_PREV_ACCEPTANCE}" --acceptance-sha256 "${E01_PREV_ACCEPTANCE_SHA256}" \
  --receipt "${E01_PREV_RECEIPT}" --receipt-sha256 "${E01_PREV_RECEIPT_SHA256}" \
  --handoff "${E01_PREV_HANDOFF}" --handoff-sha256 "${E01_PREV_HANDOFF_SHA256}" \
  --attempt-id "${E01_PREV_ATTEMPT_ID}" --expected-stage P03 \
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
```

直接前驱preflight先于identity；任一path/hash/head/chain漂移都立即停止，由主控记`PAUSED_PROTOCOL`，不得创建attempt/handoff/receipt。preflight通过后`init-stage-attempt`才是首次写入并自动绑定`DISPATCH_BOUND`。executor随后必须用P02 writer追加`PREDECESSOR_VERIFIED`；每次commit后追加`HEAD_ADVANCED`，`RESUME_OPEN`接手已commit未入链的连续commits时先追加`RECOVERED_HEAD_ADVANCE`；terminal inputs就绪后最后追加`TERMINAL_PREPARED`。缺任一必需事件不得写receipt。

双HEAD和三种入口逐字服从P02：`NEW`仅attempt-001/generation-000001且`accepted=base=current HEAD`；`NEW_AFTER_DISPOSITION`仅新attempt/generation-000001且`base=current=closed receipt.head_sha`、accepted不变；`RESUME_OPEN`仅同一无receipt attempt的下一连续generation，base=current且journal证明其为origin descendant。`NEW`/`RESUME_OPEN` disposition固定`NONE`；`NEW_AFTER_DISPOSITION`必须验证主控派发的canonical disposition。diff/scope始终从`E01_ACCEPTED_HEAD`计算。不得扫描目录、自造ID、猜latest或自行开始P05。

## 3. 开始前必须执行的 rehash

```bash
git merge-base --is-ancestor "${E01_ACCEPTED_HEAD}" "$(git rev-parse HEAD)"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "${E01_PREV_RECEIPT}" --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "${E01_PREV_RECEIPT}" --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt-chain --tip-acceptance "${E01_PREV_ACCEPTANCE}" --tip-acceptance-sha256 "${E01_PREV_ACCEPTANCE_SHA256}" --from P01 --through P03 --rehash-all --out "${E01_PRIOR_RECEIPT_INDEX}"
test -f "${E01_PRIOR_RECEIPT_INDEX}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-contracts --require-all-registered --reject-unassigned
uv run --frozen --no-sync --project evaluation/e01 e01-eval pdf verify-golden --strict
```

还要重哈希 P01 source/capability/tool locks、P02 registry/status schemas、P03 全部 `pdf_*.v1.json`、dependency lock 和 source-paragraph schema。任一漂移写阻塞 receipt 并停止。

## 4. P04 独占冻结的 artifact

```text
evaluation/e01/contracts/continuity_term_contract.v1.json
evaluation/e01/contracts/word_alignment_contract.v1.json
evaluation/e01/contracts/term_normalization_contract.v1.json
evaluation/e01/contracts/tracking_adapter_contract.v1.json
evaluation/e01/schemas/seam_point.schema.json
evaluation/e01/schemas/term_occurrence.schema.json
evaluation/e01/schemas/alignment_candidate.schema.json
evaluation/e01/schemas/alignment_result.schema.json
evaluation/e01/schemas/glossary_evidence.schema.json
evaluation/e01/provenance/alignment_dependencies.lock.json
evaluation/e01/contracts/build/P04/*.formula.json
evaluation/e01/contracts/build/P04/*.threshold.json
evaluation/e01/contracts/build/P04/build_manifest.lock.json
```

每个公式、异常状态、source/target operand和production command都必须逐ID物化到精确路径 `evaluation/e01/contracts/build/P04/{metric_id}.formula.json` 与 `evaluation/e01/contracts/build/P04/{metric_id}.threshold.json`；无数值门槛也必须写`threshold_policy=DESCRIPTIVE_ONLY`，不得由executor另选ref或合并group文件。每项映射到实现symbol与SHA。所有ledger key只允许 `metric_id,arm_id,subtype_id,stratum_type,stratum_value`。P05–P16不得改这些合同。

P04 逐ID消费P02的operand universe、expected predicate matrix、immutable `tool_object_id/tool_strategy` 与独立stage-action registry。P12作为相关universe的terminal producer时只写`operand_state.v1`；P04 handler实现只生成引用该row path/hash的`handler_item_result.v1`。非`AVAILABLE` operand默认只能是`NOT_SCORED_OPERAND_STATE`；唯一例外是本计划预冻结的seam completeness中`PAGE_MISSING|EXPECTED_TARGET_ITEM_MISSING`，它们是可确定失败事实并必须写`SCORED_FROM_OPERAND_STATE,failure_i=1`。不得把state字面量复制进`item_outcome`；runtime failure只写handler item的`RUNTIME_FAILED`；terminal status/reason必须由expected matrix有序predicate唯一推出。P04只另记`stage_action`，不得覆写object strategy。

## 5. 接缝指标合同

### 5.1 Source point resolution

source positive seam universe 固定由 P07 构造：9 个跨页 positive 与 16 个既有 scoped column positive，共 25 点。每点必须有 member refs、完整 source semantic unit、固定左右 context、page/column anchors 和 resolution outcome。

该 handler 是 source-only evaluator readiness diagnostic，只写唯一 `arm_id=upstream_capability, subtype_id=all, stratum_type=overall, stratum_value=all` row；不读取或比较 historical/new target，不把同一 source evidence 复制成两臂分数。target 单元映射和译文完整性分别由后续 target-dependent handler 记账。

```text
resolution_coverage = resolved / 25
25 = resolved + source_point_unresolved
```

Agent 补齐结果 method 是 `AGENT_PROXY_SOURCE_ANNOTATION`，不是 human gold；25 个点不得因 unresolved 删除。

### 5.2 Upstream capture confusion

只有真实 upstream tracking 中存在结构 refs 才评价内部 capture：

- page truth：73 个相邻页界，9 positive、64 negative；
- column truth：24 个 detector-conditioned pairs，16 positive、8 negative；必须在输出名中带 `candidate_conditioned`，不能外推全栏 specificity；
- full column census 只用于 mid-unit denominator，不改写这 24 个 human truth。

在可映射 subset 上输出 `TP/FP/TN/FN`；所有计数必须同时保留其冻结 truth 总数，不能因 unmapped 项缩小 universe：

```text
precision = TP / (TP + FP)
recall = TP / (TP + FN)
specificity = TN / (TN + FP)
mapping_coverage = mapped_truth_items / all_truth_items
```

`seam.upstream_capture_confusion` 对每个合法arm、每个 `document|direction|overall` stratum必须恰好生成以下三个 terminal subtype，不能生成`all`或其他别名：

| `subtype_id` | 全批冻结 truth universe | terminal 主值（在当前stratum的truth子集上） | 强制 secondary |
| --- | --- | --- | --- |
| `page_boundary` | 73 个页界，9 positive / 64 negative | `numerator=TP_page`、`denominator=TP_page+FN_page`、`value=page_positive_recall` | page `TP/FP/TN/FN`、precision、specificity、`mapped_page_truth_in_stratum/eligible_page_truth_in_stratum` |
| `column_candidate` | 24 个**限定候选集**栏边界，16 positive / 8 negative | `numerator=TP_column_candidate`、`denominator=TP_column_candidate+FN_column_candidate`、`value=candidate_conditioned_positive_recall` | 全部字段名带`candidate_conditioned`的 `TP/FP/TN/FN`、precision、specificity、`mapped_column_candidate_truth_in_stratum/eligible_column_candidate_truth_in_stratum` |
| `pooled` | 上述两个不相交truth集合的并集，25 positive / 72 negative | `numerator=TP_page+TP_column_candidate`、`denominator=TP_page+FN_page+TP_column_candidate+FN_column_candidate`、`value=pooled_positive_recall` | 逐cell相加得到的 pooled `TP/FP/TN/FN`、pooled precision/specificity、`mapped_truth_in_stratum/eligible_truth_in_stratum`，并嵌入前两套矩阵hash |

三个row的矩阵都从同一原子truth records按当前stratum重新池化；document使用该document truth，direction使用该direction documents的truth并集，overall使用全部truth，禁止平均document recall。build verifier强制document truth集合互斥且overall恰好汇总为page 73、column 24、pooled 97，方向合并也不得重项。column specificity只描述这24个candidate-conditioned truths，不能外推全栏；full column census不能进入任何一个矩阵。当前stratum的eligible truth为0时按expected matrix唯一为`NOT_APPLICABLE/NO_CASE`；eligible非0但positive recall分母为0时为`NOT_APPLICABLE/NO_DENOMINATOR`，同时保存truth总数、mapping coverage和可用matrix。没有原生refs时，历史arm三个row均为`NOT_EVALUABLE/HISTORICAL_EVIDENCE_NOT_CAPTURED`；当前capability明确absent时三个row均为`UNSUPPORTED/CAPABILITY_ABSENT`。不得由PDF连续表面推断内部capture，也不得只产pooled row掩盖page/column差异。

tracking缺失/不支持不得由executor自由选状态，逐ID逐arm固定如下：

| 条件 | `seam.upstream_capture_confusion` historical | 同ID new | 其他依赖prompt/raw/tracking的P04 handler |
| --- | --- | --- | --- |
| P01/P08双证据证明producer能力不存在 | `UNSUPPORTED/CAPABILITY_ABSENT` | `UNSUPPORTED/CAPABILITY_ABSENT` | 不得借用SEAM_CAPTURE的unsupported；按各自TGT/LLM expected matrix处理 |
| capability存在，但历史sidecar未采集/`ABSENT`/schema不受支持 | `NOT_EVALUABLE/HISTORICAL_EVIDENCE_NOT_CAPTURED` | 不适用 | historical 固定同一not-evaluable |
| capability存在且P08锁为new必需，但new sidecar缺失/schema不受支持 | 不适用 | `FAILED/REQUIRED_EVIDENCE_MISSING` | new固定同一failed |
| sidecar存在且schema受支持，但某truth/occurrence无法唯一映射 | `NOT_EVALUABLE/OPERAND_MAPPING_UNRESOLVED`（只在该stratum无可评分值时） | 同左 | 同左 |
| document-arm output整体不可用 | `NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE` | 同左 | 同左 |

`AMBIGUOUS`不能按missing/capability absent降级；它产生唯一operand state `MAPPING_UNRESOLVED`，handler item写`NOT_SCORED_OPERAND_STATE`。只有SEAM_CAPTURE profile允许typed unsupported。`glossary.prompt_delivery`及raw trace相关handler的历史缺trace用`HISTORICAL_EVIDENCE_NOT_CAPTURED`，new中P08冻结为必需而缺失用`REQUIRED_EVIDENCE_MISSING`；final-PDF strict/variant和纯source census继续独立运行，不能继承tracking失败。

### 5.3 Output completeness

对 `25 seam points × 2 arms` 固定 50 slots，检查全部裁定 members 是否出现在唯一 target window。每个slot按source seam所属document/direction归入P02允许的`document|direction|overall` strata；arm由canonical key的`arm_id`表达，不额外创建`arm` stratum：

```text
failure_rate(arm) = failed_completeness_slots_in_arm / 25
```

每个 slot 的唯一`arm_seam_operands_v1` state恰落入一桶：document-arm PDF有效但单个裁定member被证明缺失为`EXPECTED_TARGET_ITEM_MISSING`（evidence detail=`member_missing`），对应target page缺失为`PAGE_MISSING`，二者是confirmed failure；本ID的formula令两者唯一映射为`SCORED_FROM_OPERAND_STATE,failure_i=1`并原样引用state path/hash。document-arm PDF缺失/不可打开/身份冲突为`ARM_UNAVAILABLE`且没有数值；`SOURCE_POINT_UNRESOLVED|MAPPING_UNRESOLVED|MULTIPLE_PLAUSIBLE|NOT_ASSESSABLE`为unknown；成功唯一定位全部members为`AVAILABLE`且handler=`SCORED,failure_i=0`。可归属单slot的抽取失败为operand `EXTRACTION_FAILED`；adapter/handler合同自身异常才是handler `RUNTIME_FAILED`并使verifier非零。`failed_completeness_slots`**只**等于前两个confirmed-failurestate数。

令`S_d`为25个positive source seam中owner document恰为`d`的集合，每个seam恰属一个document与一个direction。对每个arm独立定义固定分母：document `E_d=|S_d|`；direction `E_lang=sum_{d in lang}|S_d|`；overall `E_all=sum_d|S_d|=25`。每层的`eligible_count`与数值`denominator`都必须等于对应`E_s`，禁止把每个document/direction误写成25，也禁止从可观察subset重算；两个arm只做`25+25=50` accounting，绝不建立cross-arm row。`E_s=0`的document/direction view按P02 expected matrix唯一为`NOT_APPLICABLE/NO_CASE`。

对任一非空stratum，`confirmed_failure_count`是`arm_seam_operands_v1`中`PAGE_MISSING|EXPECTED_TARGET_ITEM_MISSING`且对应handler=`SCORED_FROM_OPERAND_STATE,failure_i=1`的两类item数，`determinate_count=success_count+confirmed_failure_count`，`unknown_count=E_s-determinate_count`。primary固定为保守全全集下界：`numerator=confirmed_failure_count`、`denominator=E_s`、`value=confirmed_failure_count/E_s`；secondary强制含`observable_failure_rate=confirmed_failure_count/determinate_count`、`lower_bound=value`、`upper_bound=(confirmed_failure_count+unknown_count)/E_s`和`coverage=determinate_count/E_s`。AVAILABLE且完整时handler=`SCORED,failure_i=0`；其余非AVAILABLE仍是`NOT_SCORED_OPERAND_STATE`。document-arm PDF为`ARM_UNAVAILABLE`时该document row固定`NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE`且数值null；direction/overall仍以`E_s`保留该document slots为unknown并重算bounds，只有该stratum所有document-arm均不可用时才同样not-evaluable。completeness失败不能用MQM penalty替代。

### 5.4 Source sentence/member → tracking → raw → PDF 的唯一映射合同

P04先从P03 frozen source paragraphs确定性生成sentence ledger，不调用模型/语言分句库：逐paragraph按Unicode code point扫描；句末串由`.?!。！？`之一加其后任意`"'’”）)]}` closing chars构成，只有其后为Unicode whitespace或paragraph end才切分；ASCII `.`两侧都是decimal digit时不切。paragraph末尾强制结束最后一个非空span，纯whitespace span丢弃；sentence永不跨paragraph。每句保留paragraph raw的0-based end-exclusive span、逐code-point raw↔NFKC index map及NFKC text。`source_sentence_id=lower_hex(SHA256(JCS({paragraph_id,start_0b,end_0b_exclusive,source_text_nfkc_sha256})))`；每个anchor的`source_char_span`同时保存`paragraph_raw_start_0b,paragraph_raw_end_0b_exclusive,sentence_nfkc_start_0b,sentence_nfkc_end_0b_exclusive`，禁止只写无坐标基准的`start/end`。`source_context_sha256=lower_hex(SHA256(JCS({left_nfkc,span_nfkc,right_nfkc})))`，左右各取同paragraph NFKC view最多32个code points，不能跨paragraph补文。

term occurrence先绑定唯一 `source_sentence_id + source_char_span + source_context_sha256`；seam point则对每个frozen `member_ref`独立绑定同样三元组。跨sentence的member必须在freeze时拆成按sentence有序的member refs，adapter不得临时合并。adapter只允许以下有序evidence tier；某层产生至少一个候选后，低层证据只能作一致性检查，不能用来打破同层tie：

1. `T0_NATIVE_STRUCTURAL_REF`：sidecar中的 source paragraph/member ID、0-based end-exclusive char span和source hash全部与freeze相等，并直接给出 request/translation-unit/response/render ref。
2. `T1_EXACT_REQUEST_SOURCE_SPAN`：没有结构ID时，只在同sample的实际request source payload中查找完整 NFKC source span；必须恰好命中一次、前后各最多32 code points的 context hash相等且request有唯一 response unit。substring、编辑距离、规定译法和跨request搜索均禁止。
3. `T2_RAW_TO_PDF_EXACT`：已有唯一 raw unit时，在其显式 render page/region内查找第6.4 normalization后的完整 raw target sequence；没有render region时只允许 P03/P10锁定的对应target page集合。保留全部 exact char/region matches；恰好一个才升级，多个不能按几何最近择一。
4. `T3_SEAM_GEOMETRY_PROXY_ONLY`：没有 raw/render ref时，可在对应target物理页/栏边界的12pt合同扩展区内，按P03 reading order生成“前一完整block + 跨界blocks + 后一完整block”的有限窗口候选。该层永远只能生成 `NEEDS_PROXY_ALIGNMENT`/`MAPPING_UNRESOLVED`，不能成为 automatic unique、不能证明prompt/raw delivery，也不能判定 omission。

candidate generation必须先逐 member 建有限列表，再构造 seam target window：同一 translation unit被多个相邻member引用时去重一次；不同unit必须按sidecar sequence和PDF reading order均单调，window从第一个member span起到最后一个member span止并保存左右一个完整context block。任一member无候选、同层多候选、交叉顺序、相同文本多区域、重复text layer或raw/PDF层不一致时，整个seam window不唯一。唯一性严格是“最高非空tier恰一候选 + 所有member覆盖 + 单调 + evidence hashes通过”；不使用confidence threshold、first match、lexical顺序或距离破tie。

无候选也不得自动写 `OMITTED`。只有唯一、完整的request/response unit明确返回空目标或唯一完整PDF限定窗口证明某source member不存在时，adapter写 `OMISSION_CANDIDATE`；term occurrence仍进入P14，由代理才能终结为 `OMITTED`，seam completeness则可按本节 `member_missing`记confirmed failure。缺完整限定窗口时是 `NOT_ASSESSABLE`/mapping unknown。

sidecar capability分支固定且逐层独立：

- `PRESENT_SUPPORTED`：只运行与P01锁定schema version匹配的adapter；结构ref不存在不妨碍request/raw层，但 `seam.upstream_capture_confusion` 只能在结构ref真实存在时评分。
- `PRESENT_SCHEMA_UNSUPPORTED`：禁止best-effort解析。历史 arm需要sidecar的handler为 `NOT_EVALUABLE/HISTORICAL_EVIDENCE_NOT_CAPTURED`；new arm若P08 capability lock声明该sidecar/schema为required则为 `FAILED/REQUIRED_EVIDENCE_MISSING`，若锁定为上游未暴露则对应内部handler为 `UNSUPPORTED/CAPABILITY_ABSENT`。final-PDF层仍可独立运行T3/proxy候选。
- `ABSENT`：历史 sidecar handler同上为 historical not-evaluable；new required sidecar缺失为failed，P01已证明生产者无该能力则unsupported。不得从PDF反推prompt/raw/internal capture。
- `AMBIGUOUS`：唯一operand producer写`MAPPING_UNRESOLVED`，相关handler item写`NOT_SCORED_OPERAND_STATE`并引用该row；不能选择“看起来最像”的文件。独立PDF可见指标仍运行，但不能继承sidecar结论。

`alignment_result.schema.json` 是 P10/P12/P14 间唯一canonical结果schema；`alignment_candidate.schema.json`只描述adapter内部候选，不能用作结果文件schema。结果schema必须是`additionalProperties=false`的JSON object，数组按本文规定的稳定key排序且元素唯一。每行精确包含：

```text
schema_version, batch_id, source_item_id, source_item_type = TERM_OCCURRENCE | SEAM_POINT
arm_id, document_id, direction
operand_universe_id = arm_term_occurrence_mappings_v1 | arm_seam_operands_v1
operand_key, operand_state_path, operand_state_sha256
source_anchors[]: {member_ref,source_sentence_id,source_char_span:{paragraph_raw_start_0b,paragraph_raw_end_0b_exclusive,sentence_nfkc_start_0b,sentence_nfkc_end_0b_exclusive},source_text_nfkc_sha256,source_context_sha256}
tracking: {tracking_state,tracking_schema_version,request_id,translation_unit_ids[],raw_response_ids[],native_structural_refs[]}
candidate_windows[]: {
  candidate_id,
  evidence_tier = T0_NATIVE_STRUCTURAL_REF | T1_EXACT_REQUEST_SOURCE_SPAN | T2_RAW_TO_PDF_EXACT | T3_SEAM_GEOMETRY_PROXY_ONLY,
  target_layer = RAW_RESPONSE | FINAL_PDF | RAW_AND_PDF | GEOMETRY_PROXY,
  target_pages[],
  target_char_spans[]: {layer,container_id,start_0b,end_0b_exclusive,text_nfkc_sha256},
  target_bboxes_normalized[]: {page_number,left,top,right,bottom},
  target_text_nfkc,
  member_coverage[]: {member_ref,target_char_span_indexes[],target_bbox_indexes[],translation_unit_ids[]},
  derivation_refs[], candidate_sha256
}
selected_candidate_id
mapping_outcome = AUTOMATIC_UNIQUE | NEEDS_PROXY_ALIGNMENT | MAPPING_UNRESOLVED | EVIDENCE_NOT_AVAILABLE
omission_state = NOT_INDICATED | OMISSION_CANDIDATE | PROXY_CONFIRMED_OMITTED
evidence_refs[], contract_hash, row_sha256
```

term row的`source_anchors`恰有一个元素，其`member_ref`等于occurrence ID；seam row按frozen member顺序一一列出全部anchors，禁止用一个sentence/context hash代表多个members。`AUTOMATIC_UNIQUE`必须有非null `selected_candidate_id`且引用的operand state为`AVAILABLE`。`NEEDS_PROXY_ALIGNMENT`不得选择candidate：存在两个以上同级合法候选时唯一operand state=`MULTIPLE_PLAUSIBLE`，仅有T3 proxy候选但证据不足时state=`NOT_ASSESSABLE`；没有可升级候选/必要ref时`mapping_outcome=MAPPING_UNRESOLVED`且state=`MAPPING_UNRESOLVED`。source anchor本身未解析为`SOURCE_POINT_UNRESOLVED`，source extractor有可审计的单项失败为`EXTRACTION_FAILED`；未捕获异常或合同执行崩溃不能伪装成operand state，必须写对应handler `RUNTIME_FAILED`并使stage verifier失败。target缺失分支引用canonical `ARM_UNAVAILABLE|PAGE_MISSING|EXPECTED_TARGET_ITEM_MISSING` operand row并保持`selected_candidate_id=null`。`PROXY_CONFIRMED_OMITTED`只会出现在P14自己的immutable裁定ledger；P12 canonical result保持`OMISSION_CANDIDATE`且不可覆写。

`target_char_spans`的offset相对其`container_id`所指raw response unit或PDF text block的NFKC view；`layer`只允许`RAW_RESPONSE|FINAL_PDF`。bbox只对应FINAL_PDF span，按P03 CropBox归一化；每个bbox四边满足`0<=left<right<=1,0<=top<bottom<=1`。所有index数组升序且无重复，每个frozen member在`member_coverage`恰出现一次；RAW-only candidate的`target_pages/target_bboxes_normalized`都必须空，PDF/RAW_AND_PDF candidate的pages是bbox/span出现页升序去重。RAW_AND_PDF只有两层`target_text_nfkc`完全相等才合法，否则按前文记不一致而不选。`candidate_id=lower_hex(SHA256(JCS(candidate object去掉candidate_id/candidate_sha256)))`，`candidate_sha256=lower_hex(SHA256(JCS(candidate object去掉candidate_sha256)))`；candidate数组按candidate_id UTF-8 byte lexical排序。这样P12/P14不能各自选择span坐标系、数组顺序或candidate ID算法。

P12 deterministic output canonical path固定为 `.runtime/e01/{batch_id}/candidates/alignment/alignment_results.jsonl`，每行只按`alignment_result.schema.json`编码；同目录 `manifest.lock.json` 保存row count、固定universe hash、文件SHA、result-schema SHA、candidate-schema SHA和P04 contract SHA。P14只能在自己的immutable final ledger中把 `OMISSION_CANDIDATE`裁为confirmed，不得覆写此文件或改用`alignment_candidate.schema.json`解释结果。

## 6. LTCR 与术语合同

### 6.1 Source occurrence census

每个人工term decision只在P03 source paragraph的NFKC view做exact code-point census，不casefold、不stem、不做substring/fuzzy translation。若term首/尾code point属于Latin/Greek/Cyrillic letter、combining mark、ASCII underscore或decimal digit，则该端相邻source code point不得属于同一集合；Han/Hiragana/Katakana/Hangul端点不加word-boundary门槛。scanner采用逐paragraph **leftmost-longest**：从index 0递增；同一start的合法候选取code-point长度最长者；等长且NFKC source相同/规定译法相同的duplicate decision rows共享一个occurrence并保留全部row IDs，规定译法冲突则P07 freeze失败而不是让Agent选择；选中后直接推进到span end，在被跳过区间内开始或与所选span重叠的其他候选记`NESTED_SHADOWED`，在其他不重叠位置仍正常计数。paragraph/页边界永不拼接term。

每个accepted occurrence保存paragraph raw与NFKC双坐标、source sentence anchor、decision row IDs和`occurrence_id=lower_hex(SHA256(JCS({document_id,paragraph_id,raw_start_0b,raw_end_0b_exclusive,term_source_nfkc_sha256,decision_row_ids})))`；decision row IDs先按UTF-8 bytes排序。census输入/输出计数必须能从这些原子records重算。守恒状态：

```text
ACCEPTED
ZERO_OCCURRENCE
NESTED_SHADOWED
AMBIGUOUS_NEEDS_PROXY
OUT_OF_SCOPE
EXTRACTION_FAILED
```

source denominator 在 P07 冻结，之后不得由 target 结果改动。

### 6.2 固定 aligner 和依赖

使用 `PINNED_DEPENDENCY`，不是 fork：

```text
simalign==0.4
simalign source archive sha256=7010699c15987a102860df136ca6b2fd761401b06e8df6138e2033f560bb4039
transformers==4.44.2
tokenizers==0.19.1
sentencepiece==0.2.0
torch==2.4.1
regex==2024.7.24
model=FacebookAI/xlm-roberta-base
model revision=e73636d4f797dec63c3081bb6ed5c7b0bb3f2089
matching methods=inter,mwmf,itermax
```

`uv.lock` 必须再记录实际平台所有 wheel/hash；上述任何 version 或 model file hash不一致即 build 失败。模型 snapshot 在 isolated cache 中按该 revision 物化；运行时 `local_files_only=true`，不得解析 floating `main`。

预分词固定用 NFKC 映射视图和 Python `regex` 的以下优先规则，并保留 raw char offset：

```text
Han/Hiragana/Katakana/Hangul 单 code point
Unicode letter run，可含内部 apostrophe 或 hyphen
Unicode number run，可含内部 decimal/group separator
其余每个非 separator、非 control code point单独成 token
```

source 与 target 使用同一规则；不使用 jieba、词干化或 LLM segmentation。SimAlign 在每个 lexical token 内使用上述 pinned XLM-R SentencePiece；subword edge collapse 为：某 method 中任一 source/target subword pair 相连，则对应 lexical token pair相连，重复 pair去重。

### 6.3 自动唯一升级规则

对一个 source occurrence，只有同时满足以下全部条件才能标 `AUTOMATIC_UNIQUE`：

1. `inter`、`mwmf`、`itermax` 各自得到非空 target lexical-token set；
2. 三个 set 完全相等，且 target token indexes 是一个连续 span；
3. 三种方法中该 span 的每个 target token都只连到当前 occurrence 的 source tokens；
4. 同一 source sentence内其他 occurrence 不占用该 target span；
5. 同一 source sentence 的 occurrence 与 candidate target spans 建二部图，边权为三个 method 对该 occurrence/span 支持的 lexical edge 去重总数；取总权重最大的 full one-to-one assignment；没有 full assignment 或最优 assignment 不唯一即 proxy，禁止用 lexical/index 顺序破 tie；
6. 该 target lexical span 到 PDF char span/region 唯一；重复 text layer、相同文本多区域或多页命中一律 proxy；
7. occurrence context hash 与 P10 mapping candidate一致。

任一 method 缺失、三者不一致、多对一、多处 duplicate、omitted/paraphrased 都进入 P14 packet；不得加“高分阈值”择优。alignment packet 禁止 prescribed target。

### 6.4 LTCR

目标实现相等 normalization：Unicode NFKC、去 soft hyphen、合并 PDF 布局断行/连续空白；英文 casefold；保留词汇内容、词序和标点。不做 stem、substring 或 semantic similarity。

主结果只比较 source page不同的可靠 occurrence 无序对：

```text
LTCR_cross_page(term) = equal_cross_page_pairs / all_reliable_cross_page_pairs
```

secondary：

```text
LTCR_document(term) = equal_document_pairs / C(k,2)
```

分别报告 pair micro、term macro、document、direction、arm、automatic/proxy coverage；unknown pairs保留 lower/upper bound。`k<2` 为 `NOT_APPLICABLE/NO_DENOMINATOR`。

两个 deterministic handler 的 terminal 主值都是 **pair micro**：`ltcr.cross_page_deterministic` 的 numerator/denominator 为该 stratum 全部 automatic-unique、跨 source page 的 equal/reliable pairs；`ltcr.document_wide_secondary` 为同文档全部 automatic-unique equal/reliable pairs。term macro、lower/upper bound与 occurrence/term coverage是强制 secondary fields，不得替换 terminal `value`。P14 在 immutable Agent alignment ledger 后计算 `ltcr.cross_page_agent_proxy`：唯一 primary realization 是 `alignment_C_adjudicated`，即 automatic-unique + A/B一致结果 + C对A/B分歧的已解决结果；未解决、C失败或A/B缺失 occurrence只进unknown bound。terminal numerator/denominator从该realization的全部可靠跨页pairs一次性micro求和，禁止用`(LTCR_A+LTCR_B)/2`或任何mean-of-ratios替代。A-only、B-only及未裁决分布只作secondary sensitivity。

`alignment.agent_proxy_agreement` 对每个需 proxy occurrence，把 A/B 选择的 target lexical-token index 集合记为 `A_i/B_i`：`F1_i=2|A_i∩B_i|/(|A_i|+|B_i|)`；两者都选择 `OMITTED` 时为1，一方 omitted 时为0，两者 `NOT_SCORABLE` 时 unknown。terminal `numerator=sum(F1_i)`、`denominator=comparable_A_B_items`、`value=mean(F1_i)`，另报 exact-span-match rate；eligible 是全部派发 occurrence，coverage 是可比 A/B pair 比例。

### 6.5 Glossary 四层证据

每个 eligible occurrence 独立追踪：

```text
human decision
-> upstream loader accepted exact CSV row
-> exact row delivered to the occurrence's actual translation request
-> prescribed target in the aligned raw model-output span
-> prescribed target in the independently mapped final-PDF span
```

loader success不得推断 prompt delivery；raw match不得推断 PDF match。strict normalization使用本节规则。raw variant 与 PDF variant是两个独立 packet、独立 verdict和独立 metric operand，任何一方不得继承另一方结论。

`exact row delivered`指P01锁定的tracking adapter能从实际request payload解析出同一source/target值；允许上游已审计的JSON/CSV escaping，但解码后的code-point序列必须等于decision原串。不能用整段prompt substring、loader accepted或文档级glossary启用代替occurrence request delivery；每项保存request ID、parsed-entry offset和payload hash。

历史 arm 没有人工 glossary delivery trace时，相关 delivery/compliance handler按 P02 status结束。允许在 item evidence 保存 `HISTORICAL_PASSIVE_STRING_MATCH`，但它不是 metric ID、`publishable=false`、不得进入 metric ledger或主报告；因此不产生未登记的“历史 passive metric”。

七个 glossary handler 的 numerator/denominator/value 固定如下；所有 occurrence denominator 都来自 P07 lock，raw 与 PDF 独立，不得互相填值：

| handler | eligible 与 terminal 主值 |
| --- | --- |
| `glossary.import_row_delivery` | new arm 全部 frozen human glossary rows；`accepted_exact_rows/all_frozen_eligible_rows`。parser reject和明确未送达为0；loader evidence不可读为unknown但仍留在固定eligible denominator并报告coverage。 |
| `glossary.import_occurrence_delivery` | new arm 全部 eligible source occurrences；其所属 exact row被loader接受为1、明确拒绝/缺行为0；`sum(accepted)/all_frozen_eligible_occurrences`。 |
| `glossary.prompt_delivery` | new arm全部 eligible occurrences；实际 occurrence request 的 parsed glossary entry与人工 source/target code-point序列完全一致为1，明确不含为0；request payload未暴露/映射不唯一为unknown。 |
| `glossary.raw_strict_compliance` | new arm全部 eligible occurrences；独立 raw alignment span经6.4 normalization后与 prescribed target完整相等为1、可判不等/omitted为0；raw未暴露/映射不唯一为unknown。 |
| `glossary.raw_variant_compliance` | 与 raw strict相同 universe；strict=1自动为 compliant；strict=0且P14 raw-variant A/B/C seal为 `ACCEPTABLE` 时1、`NOT_ACCEPTABLE` 时0、`NOT_ASSESSABLE` 时unknown；terminal仍为全部 frozen eligible occurrence中的accepted fraction。 |
| `glossary.final_pdf_strict_compliance` | 两臂各自全部 eligible occurrences；独立限定 PDF span normalization 与 prescribed target完整相等为1、可判不等/omitted为0，target/PDF/mapping不可用为相应missing/unknown。 |
| `glossary.final_pdf_variant_compliance` | 与 PDF strict相同 universe；strict=1自动为 compliant；strict=0且独立 PDF-variant A/B/C seal判 acceptable为1、noncompliant为0、not-scorable为unknown；不得读取raw verdict；terminal仍以全部 frozen eligible occurrence为分母。 |

七个 glossary handler 的共同主公式是 `numerator=accepted_or_compliant_count`、`denominator=all_frozen_eligible_rows_or_occurrences`、`value=numerator/denominator`，不是 scored-only fraction。unknown/不可观察项不加 numerator、也不从 denominator删除；另存 `scored_count`、`unknown_count`、`coverage=scored/eligible` 和 `observable_only_fraction=accepted/scored`（只作secondary）。一个document没有任何frozen eligible row/occurrence时按expected matrix唯一为`NOT_APPLICABLE/NO_CASE`；整个目标arm unavailable时相关operand state为`ARM_UNAVAILABLE`，consumer item写`NOT_SCORED_OPERAND_STATE`并引用原row，metric row固定`NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE`且数值全null，不能把全臂缺失当0%。arm存在时`PAGE_MISSING|EXPECTED_TARGET_ITEM_MISSING`两类operand在fixed eligible denominator贡献0，handler item仍不得复制state；证据不足是mapping/assessability unknown，不能误写missing。

`agreement.term_compliance_agent_proxy` 对 raw-variant 与 PDF-variant 两个独立 family 在**当前stratum内**的 A/B verdict池直接构建 pooled confusion matrix后计算 nominal Cohen kappa：`kappa=(p_o-p_e)/(1-p_e)`，类别为 `ACCEPTABLE/NOT_ACCEPTABLE`，任一 `NOT_ASSESSABLE` pair不进kappa分母但进coverage；若 `1-p_e=0` 为 `NO_DENOMINATOR`。document、direction、overall各自从其原子items重建矩阵，不能平均子stratum kappa。terminal `value` 是两个 family 可比 item合并后的pooled kappa，raw/PDF confusion matrix与各自kappa是强制secondary fields。

## 7. Mid-unit boundary 合同

```text
rate = determinable boundaries judged mid_unit / determinable eligible boundaries
coverage = determinable eligible boundaries / all frozen eligible boundaries
```

页界来自全部73个相邻边界；栏界来自 P07 确定性枚举的有限 reading-flow transitions。24个人工栏 pair只在 tuple精确匹配时覆盖 proxy label，不扩充分母。unknown进入 coverage但不进入 rate分子/分母。

因此 `layout.mid_unit_page_break_rate` 和 `layout.mid_unit_column_break_rate` 的 terminal `numerator=mid_unit_count`、`denominator=determinate_count`、`value=numerator/denominator`；`eligible_count` 分别是73×arm与锁定全栏 transition×arm，`coverage=determinate/eligible`。direction/overall row按边界 micro sum numerator/denominator，不做文档均值；document row使用本文件自己的边界。P14 reviewer只提供 verdict，不得改 universe 或公式。

每个 boundary-arm item 必须先形成唯一 final label，合并优先级固定为：

1. P12合同规则能从冻结source semantic unit、唯一target mapping与break位置确定时，写`DETERMINISTIC_MID_UNIT`或`DETERMINISTIC_NOT_MID_UNIT`，不得送reviewer；
2. 其余可评candidate送独立A/B；A/B verdict一致时，该共同verdict成为final label；
3. A/B实质分歧只送C；C的`adopt_A|adopt_B|new_resolution`产生唯一final label，`unresolved|c_failed`保持unknown；
4. A/B任一required response失败使包含该item的terminal stratum为`FAILED/REVIEW_FAILED`；合法`NOT_ASSESSABLE`只记unknown；
5. 一个item恰有一个final label或一个unknown/failure outcome，绝不对A/B编码取均值，也不把C仅作sensitivity。

`mid_unit_count`只数final label=`MID_UNIT`，`determinate_count`只数两类final label。P14必须保存逐item `label_source=DETERMINISTIC|AB_AGREEMENT|C_ADJUDICATED`与证据hash，按本规则micro聚合。

除上面明确指定 pair/boundary micro 的 handler 外，source resolution使用 `resolved/25`；glossary使用 occurrence micro；所有 direction/overall row都从document row的原子 counts求和，不能平均百分比；arm只写canonical key的`arm_id`，不得另造arm stratum。P04 build verifier必须逐一物化并验收 registry分配给P04的全部 formula refs，包括恰好五个Agent-proxy handler：`ltcr.cross_page_agent_proxy`、`glossary.raw_variant_compliance`、`glossary.final_pdf_variant_compliance`、`layout.mid_unit_column_break_rate`、`layout.mid_unit_page_break_rate`。`alignment.agent_proxy_agreement`与`agreement.term_compliance_agent_proxy`的方法按P02固定为`DETERMINISTIC`，不能算入这五个；P06只实现packet/journal，不重新定义P04公式。

## 8. Production CLI：必须真实实现，不只注册名称

P04 是以下命令的唯一 build owner：

```text
e01-eval source terms-census --repo-root PATH --batch-id ID
e01-eval source seams-resolve --repo-root PATH --batch-id ID --candidates-only
e01-eval source column-census --repo-root PATH --batch-id ID --candidates-only
e01-eval intake map --repo-root PATH --batch-id ID
e01-eval measure seams --repo-root PATH --batch-id ID --frozen-only
e01-eval measure term-alignment --repo-root PATH --batch-id ID --frozen-only
e01-eval measure ltcr --repo-root PATH --batch-id ID --subset deterministic --frozen-only
e01-eval measure glossary --repo-root PATH --batch-id ID --strict-only --frozen-only
e01-eval measure mid-unit --repo-root PATH --batch-id ID --candidates-only --frozen-only
e01-eval metrics verify-group --batch-id ID --group continuity_terminology --require-candidate-ledgers
e01-eval continuity verify-golden --strict
```

`intake map` 输出 source→tracking→raw→PDF 候选、evidence tier与mapping outcome，不产生或消费confidence分数，也不评分；tracking缺字段显式unknown。P12五个`measure`命令必须从fixed universes生成完整ledger和P14 candidate bases。verifier重算25/50/73/24/2N守恒、pair denominators和packet leak rules。

P10中`intake map`的canonical输出固定为 `.runtime/e01/{batch_id}/intake/tracking/**` 和 `.runtime/e01/{batch_id}/intake/mapping_candidates/**`；两棵目录各有不可覆盖`manifest.lock.json`，逐artifact保存source/tracking/raw/PDF mapping状态、input hash与P04 contract hash。不得由P10另取名或写进target lock目录。

P12五个measure命令共同产生以下canonical输出：

```text
evaluation/e01/reports/{batch_id}/ledgers/P12_items.jsonl
evaluation/e01/reports/{batch_id}/ledgers/P12_metrics.jsonl
evaluation/e01/reports/{batch_id}/seam_capture_and_completeness.json
evaluation/e01/reports/{batch_id}/ltcr_deterministic.json
evaluation/e01/reports/{batch_id}/glossary_strict_evidence.json
.runtime/e01/{batch_id}/candidates/alignment/**
.runtime/e01/{batch_id}/candidates/alignment/alignment_results.jsonl
.runtime/e01/{batch_id}/candidates/alignment/manifest.lock.json
.runtime/e01/{batch_id}/candidates/term_variant/**
.runtime/e01/{batch_id}/candidates/mid_unit/**
.runtime/e01/{batch_id}/candidates/P14_packet_manifest.json
.runtime/e01/{batch_id}/candidates/mqm_auto/anonymous_request_items.lock.jsonl
.runtime/e01/{batch_id}/candidates/mqm_auto/manifest.lock.json
```

candidate子目录各有manifest/hash；P14 packet manifest只索引匿名base，不得含arm或prescribed target。`measure seams`还必须从P10 frozen 50-slot anonymous commitment作exact join并原子写上述MQM operand：50行都只含P05 request schema允许的anonymous字段；两支都带`operand_state_commitment_sha256`，可评分行写`eligibility=ELIGIBLE`及完整source/context/target，其他行只写`eligibility=NOT_SUBMITTED_FIXED_REASON,not_submitted_reason=<P02非AVAILABLE operand state>`。两支都禁止`item_outcome`；真实item/arm/document/direction/path bytes必须为0。同目录manifest必须逐字段满足P05冻结的`mqm_auto_anonymous_manifest.v1.schema.json`，保存50-row file SHA、P10 anonymous-universe commitment、P04/P05 request-schema SHA和one-to-one accounting，P12不得增删字段或另造schema。P13 `mqm-auto plan/run/finalize/verify-run`只接受这个exact items path；不得另构selector或复制一份可漂移manifest。continuity verifier只接受这些路径。

## 9. 工具/fork 决策

`object tool_strategy`逐字引用P02 immutable registry；`stage_action`单独记录。`—`表示P04不生成该对象的action row，不是新strategy值。

| 对象 | object `tool_strategy`（不变） | P04 `stage_action` |
| --- | --- | --- |
| upstream tracking | `READ_ONLY_REFERENCE`，不改producer | `CONSUME_READ_ONLY` |
| upstream glossary loader | `REUSE_UNCHANGED` | `—`；P04只冻结consumer合同，P07/P08才调用 |
| 旧 substring LTCR/chain/mid-break | `DO_NOT_FORK` | `—`；不得调用 |
| SimAlign/XLM-R | `PINNED_DEPENDENCY` | `CALL_UNCHANGED` |
| census/resolver/adapter/LTCR/compliance/mid-unit | `NEW_IMPLEMENTATION` | `CREATE_IMPLEMENTATION` |

禁止复制 ArticleIR、joint translation、chain backfill、Repair 或 HITL consumer。

## 10. 实现、测试与允许写入

```text
evaluation/e01/src/e01_eval/continuity/**
evaluation/e01/src/e01_eval/terms/**
evaluation/e01/src/e01_eval/intake/mapping.py
evaluation/e01/src/e01_eval/cli.py
evaluation/e01/pyproject.toml
evaluation/e01/uv.lock
evaluation/e01/contracts/continuity_term_contract.v1.json
evaluation/e01/contracts/word_alignment_contract.v1.json
evaluation/e01/contracts/term_normalization_contract.v1.json
evaluation/e01/contracts/tracking_adapter_contract.v1.json
evaluation/e01/schemas/seam_point.schema.json
evaluation/e01/schemas/term_occurrence.schema.json
evaluation/e01/schemas/alignment_candidate.schema.json
evaluation/e01/schemas/alignment_result.schema.json
evaluation/e01/schemas/glossary_evidence.schema.json
evaluation/e01/provenance/alignment_dependencies.lock.json
evaluation/e01/contracts/build/P04/**
evaluation/e01/tests/fixtures/continuity_terms/**
evaluation/e01/reports/${E01_BATCH_ID}/build/P04_continuity_term_build_report.json
${E01_HANDOFF_PATH}
${E01_RECEIPT_PATH}
```

共享 `cli.py`、`pyproject.toml`、`uv.lock` 只能追加本节 command registration 与上述精确依赖；不得重排或升级无关依赖。不得读真实 target、调用模型、创建 glossary/source freeze、改 P02/P03/product/data。

fixtures 覆盖 positive/negative seam、T0/T1/T2/T3四级mapping、有/无/unsupported/ambiguous sidecar、missing member、同级多候选与低级证据不得破tie、member单调/交叉、omission candidate不得自动终结、四个 completeness unknown/failure桶和 extractor runtime failure、`page_boundary`/`column_candidate`两套独立capture矩阵及`pooled`逐cell和（固定25 positive/72 negative，拒绝`all`）、同页/跨页重复词、nested terms、三方法一致/不一致、多对一、重复 target span、unique assignment tie、omission/paraphrase、line-break normalization、loader/prompt/raw/PDF四层独立、raw/PDF variant相反、alignment F1、逐stratum pooled raw/PDF kappa、所有 glossary 以fixed eligible而非scored为denominator、arm unavailable、mid-unit unknown及逐 handler aggregation。

```bash
uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_seam_resolution.py
uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_tracking_adapter.py
uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_term_occurrences.py
uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_word_alignment.py
uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_ltcr.py
uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_glossary_evidence.py
uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_mid_unit_rate.py
uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_continuity_production_cli.py
uv run --frozen --no-sync --project evaluation/e01 e01-eval continuity verify-golden --strict
```

## 11. Executor handoff、receipt 与停止

build report 必须证明：所有 P04 handlers/CLI有实现；三 aligner方法同时运行；pinned model在依赖物化后可离线复现；未登记 passive metrics=0；prescribed target出现在alignment packet=0；target bytes=0；translation/judge API requests=0。首次取得按revision锁定的公开依赖/模型文件若需要网络，必须单列来源、revision、文件SHA并在测试阶段切到offline，不能混记为评测API调用。

第10节每个test只可通过`record-executor-test`实际执行并原子生成`${E01_STAGE_DIR}/tests/<command-id>.json`，不得裸跑后手填。tracked实现/build report提交后追加`HEAD_ADVANCED`；恢复已提交未入链的连续commits先追加`RECOVERED_HEAD_ADVANCE`。`artifact_index.json`和`receipt_write_input.json`只能由canonical producer创建；所有terminal分支在两者和prior index就绪后追加`TERMINAL_PREPARED`，再写handoff/receipt。receipt四个HEAD由writer派生，调用方只传`--accepted-head`。

`receipt_write_input.invariants`只能含六个boolean key：`plan_hashes_unchanged,branch_unchanged,worktree_unchanged,protected_hashes_unchanged,stage_scope_respected,next_stage_started`；所有闭合路径前五项按事实、最后一项固定false。aligner覆盖、target/API计数、packet leak等build facts只进build report/artifact index。只有READY使用next P05；blocked/aborted必须`NONE`+block code/evidence并闭合receipt。identity前preflight失败不建receipt；可恢复turn中断保持open并等`RESUME_OPEN`。

```bash
test -d "${E01_STAGE_DIR}" && test -f "${E01_PRIOR_RECEIPT_INDEX}"
git merge-base --is-ancestor "${E01_ACCEPTED_HEAD}" "$(git rev-parse HEAD)"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-executor-test \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --command-id p04_continuity_golden \
  --argv-redacted-json '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","continuity","verify-golden","--strict"]' \
  --out "${E01_STAGE_DIR}/tests/p04_continuity_golden.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval continuity verify-golden --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-artifact-index \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" \
  --artifact-spec 'p04_build_report|evaluation/e01/reports/'"${E01_BATCH_ID}"'/build/P04_continuity_term_build_report.json|e01.p04_continuity_term_build_report.v1|INTERNAL|application/json' \
  --artifact-spec 'p04_build_manifest|evaluation/e01/contracts/build/P04/build_manifest.lock.json|e01.contract_build_manifest.v1|INTERNAL|application/json' \
  --artifact-spec 'p04_alignment_dependencies|evaluation/e01/provenance/alignment_dependencies.lock.json|e01.alignment_dependencies.v1|INTERNAL|application/json' \
  --out "${E01_ARTIFACT_INDEX}"
case "${E01_EXECUTOR_OUTCOME}" in
  READY_FOR_VALIDATION) E01_RECEIPT_BRANCH=(--next-stage P05) ;;
  BLOCKED_EXTERNAL|BLOCKED_AUTHORITY|BLOCKED_PERMISSION|BLOCKED_PLAN_AMBIGUITY|ABORTED_PROTOCOL)
    : "${E01_BLOCK_CODE:?missing block code}"; : "${E01_BLOCK_EVIDENCE_REF:?missing block evidence}"
    E01_RECEIPT_BRANCH=(--next-stage NONE --block-code "${E01_BLOCK_CODE}" --block-evidence-ref "${E01_BLOCK_EVIDENCE_REF}") ;;
  *) exit 64 ;;
esac
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-receipt-input \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --executor-agent-id "${E01_EXECUTOR_AGENT_ID}" \
  --executor-outcome "${E01_EXECUTOR_OUTCOME}" --test-result "${E01_STAGE_DIR}/tests/p04_continuity_golden.json" \
  --invariant plan_hashes_unchanged=true --invariant branch_unchanged=true \
  --invariant worktree_unchanged=true --invariant protected_hashes_unchanged=true \
  --invariant stage_scope_respected=true --invariant next_stage_started=false \
  --output-artifact-id p04_build_report --output-artifact-id p04_build_manifest \
  --output-artifact-id p04_alignment_dependencies "${E01_RECEIPT_BRANCH[@]}" --out "${E01_RECEIPT_INPUT}"
: "${E01_TERMINAL_SEQUENCE:?controller must pass next six-digit journal sequence}"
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

三个顶层artifact中，build manifest必须逐文件列出第4/10节其余contract/schema/formula/threshold/golden及hash，verifier递归重哈希并拒绝漏项。READY前第10节其余测试都必须作为额外repeatable`--test-result`输入；示例不能替代完整测试集。prior index精确列P01–P03。executor不得写PASS。建议提交：`eval(e01): freeze continuity and terminology evaluators`。写receipt后停止。

## 12. 主控只读验收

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
E01_VALIDATION_DIR=".runtime/e01/${E01_BATCH_ID}/control/controller/validation/P04/${E01_ATTEMPT_ID}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control begin-controller-validation \
  --batch-id "${E01_BATCH_ID}" --stage P04 --attempt-id "${E01_ATTEMPT_ID}" \
  --receipt "${E01_RECEIPT_PATH}" --handoff "${E01_HANDOFF_PATH}" \
  --expected-head "${E01_HEAD_SHA}" --plan "${E01_STAGE_PLAN}" \
  --expect-command p04_receipt_strict --expect-command p04_handoff_rehash \
  --expect-command p04_continuity_golden --expect-command p04_test_suite \
  --expect-command p04_stage_journal --expect-command p04_git_scope \
  --out "${E01_VALIDATION_DIR}/validation_intent.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p04_receipt_strict \
  --argv-redacted-json "$(jq -cn --arg p "${E01_RECEIPT_PATH}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-receipt","--receipt",$p,"--strict"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p04_receipt_strict.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "${E01_RECEIPT_PATH}" --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p04_handoff_rehash \
  --argv-redacted-json "$(jq -cn --arg p "${E01_RECEIPT_PATH}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-handoff","--receipt",$p,"--rehash-all"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p04_handoff_rehash.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "${E01_RECEIPT_PATH}" --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p04_continuity_golden \
  --argv-redacted-json '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","continuity","verify-golden","--strict"]' \
  --out "${E01_VALIDATION_DIR}/verifier_results/p04_continuity_golden.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval continuity verify-golden --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p04_test_suite \
  --argv-redacted-json '["uv","run","--frozen","--no-sync","--project","evaluation/e01","pytest","-p","no:cacheprovider","-q","evaluation/e01/tests/test_seam_resolution.py","evaluation/e01/tests/test_tracking_adapter.py","evaluation/e01/tests/test_term_occurrences.py","evaluation/e01/tests/test_word_alignment.py","evaluation/e01/tests/test_ltcr.py","evaluation/e01/tests/test_glossary_evidence.py","evaluation/e01/tests/test_mid_unit_rate.py","evaluation/e01/tests/test_continuity_production_cli.py"]' \
  --out "${E01_VALIDATION_DIR}/verifier_results/p04_test_suite.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_seam_resolution.py evaluation/e01/tests/test_tracking_adapter.py evaluation/e01/tests/test_term_occurrences.py evaluation/e01/tests/test_word_alignment.py evaluation/e01/tests/test_ltcr.py evaluation/e01/tests/test_glossary_evidence.py evaluation/e01/tests/test_mid_unit_rate.py evaluation/e01/tests/test_continuity_production_cli.py
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p04_stage_journal \
  --argv-redacted-json "$(jq -cn --arg p "${E01_ATTEMPT_IDENTITY}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-stage-journal","--attempt-identity",$p,"--strict","--rehash-all"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p04_stage_journal.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-stage-journal --attempt-identity "${E01_ATTEMPT_IDENTITY}" --strict --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p04_git_scope \
  --argv-redacted-json "$(jq -cn --arg b "${E01_ACCEPTED_HEAD}" --arg h "${E01_HEAD_SHA}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-git-scope","--stage","P04","--accepted-head",$b,"--head",$h]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p04_git_scope.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-git-scope --stage P04 --accepted-head "${E01_ACCEPTED_HEAD}" --head "${E01_HEAD_SHA}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control seal-controller-verifier-index \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --results-dir "${E01_VALIDATION_DIR}/verifier_results" \
  --out "${E01_VALIDATION_DIR}/verifier_index.lock.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-controller-acceptance \
  --validation-intent "${E01_VALIDATION_DIR}/validation_intent.json" \
  --verifier-index "${E01_VALIDATION_DIR}/verifier_index.lock.json" \
  --acceptance-outcome "${E01_ACCEPTANCE_OUTCOME}" \
  --out ".runtime/e01/${E01_BATCH_ID}/control/controller/accepted/P04.json"
```

非READY分支在三项只读复验后以75暂停，不创建controller acceptance，也不启动P05。阻塞解除或修复获批后，主控必须运行`write-controller-disposition --batch-id "${E01_BATCH_ID}" --stage P04 --closed-attempt-id ... --receipt ... --receipt-sha256 ... --controller-conclusion "${E01_CONTROLLER_CONCLUSION}" --authorized-next-attempt-id ... --resolution-evidence-ref ... --out ".runtime/e01/${E01_BATCH_ID}/control/controller/dispositions/P04/${E01_ATTEMPT_ID}.json"`；随后只可开启同stage的`NEW_AFTER_DISPOSITION`，accepted head保持closed receipt的logical accepted head，working base/current HEAD等于closed receipt head。不得为非READY receipt写acceptance或开启P05。

主控的六条 verifier 只能通过 `record-controller-verifier` 的 `--` 后 argv 执行，不得先裸跑再补记录；它们全部使用 frozen/no-sync，测试关闭 pytest cache 且把临时文件与缓存放在 repo 外。主控另从已重哈希 handoff 核对 dependency/model SHA、P01–P03保护 hash 和 build report 的 target/API 均为0。只有 verifier index 封存并写入 canonical P04 controller acceptance 后才可开启 P05。
