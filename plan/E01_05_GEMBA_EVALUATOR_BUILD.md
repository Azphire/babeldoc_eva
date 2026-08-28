# P05 执行计划：自定义 GPT-4o 接缝 MQM evaluator

## 1. 名称、执行者与停止点

本计划只交给P05专用写入Agent `e01_p05_executor`；写receipt后停止，不能执行P06。本 evaluator 是独立测评harness在纯上游 BabelDOC之外新定义、使用GPT-4o的自定义MQM风格接缝judge，不是被测产品功能；合同ID固定为`custom_gpt4o_seam_mqm_v1`，不得修改或import上游产品代码。没有锁定某个公开GEMBA-MQM prompt的逐字来源、版本和license，因此不得称为“GEMBA-MQM”、不得引用其可比性；文件名虽然保留`E01_05_GEMBA...`以免破坏plan顺序，但代码、CLI、metric和报告均使用`mqm-auto` / `custom GPT-4o seam MQM`。

本阶段只开发 runner、完整 prompt/schema、parser、cache、预算公式和 fake transport fixtures；不读取真实 target、不读取 `OPENAI_API_KEY`、不发真实请求。主控验收后才可开启 P06。

## 2. 前置变量、receipt 与 rehash

```bash
: "${E01_REPO_ROOT:?controller must pass canonical repo root}"
: "${E01_BATCH_ID:?missing E01_BATCH_ID}"
: "${E01_STAGE_ID:?must be P05}"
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

test "${E01_STAGE_ID}" = P05
case "${E01_ATTEMPT_ID}" in attempt-[0-9][0-9][0-9]) ;; *) exit 64 ;; esac
case "${E01_DISPATCH_GENERATION}" in [0-9][0-9][0-9][0-9][0-9][0-9]) ;; *) exit 64 ;; esac
test "${E01_STAGE_PLAN}" = plan/E01_05_GEMBA_EVALUATOR_BUILD.md
cd "${E01_REPO_ROOT}"
git cat-file -e "${E01_ACCEPTED_HEAD}^{commit}"
git cat-file -e "${E01_BASE_SHA}^{commit}"
test "$(git rev-parse HEAD)" = "${E01_BASE_SHA}"
test "${E01_PREV_ACCEPTANCE}" = ".runtime/e01/${E01_BATCH_ID}/control/controller/accepted/P04.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-accepted-predecessor \
  --acceptance "${E01_PREV_ACCEPTANCE}" --acceptance-sha256 "${E01_PREV_ACCEPTANCE_SHA256}" \
  --receipt "${E01_PREV_RECEIPT}" --receipt-sha256 "${E01_PREV_RECEIPT_SHA256}" \
  --handoff "${E01_PREV_HANDOFF}" --handoff-sha256 "${E01_PREV_HANDOFF_SHA256}" \
  --attempt-id "${E01_PREV_ATTEMPT_ID}" --expected-stage P04 \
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
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt-chain --tip-acceptance "${E01_PREV_ACCEPTANCE}" --tip-acceptance-sha256 "${E01_PREV_ACCEPTANCE_SHA256}" --from P01 --through P04 --rehash-all --out "${E01_PRIOR_RECEIPT_INDEX}"
test -f "${E01_PRIOR_RECEIPT_INDEX}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-contracts --require-all-registered --reject-unassigned
uv run --frozen --no-sync --project evaluation/e01 e01-eval continuity verify-golden --strict
```

直接前驱preflight是identity前唯一允许的control read；失败立即停止并由主控记`PAUSED_PROTOCOL`，不得建attempt/receipt。preflight通过后init自动绑定`DISPATCH_BOUND`，executor随后追加`PREDECESSOR_VERIFIED`；每次commit后追加`HEAD_ADVANCED`，`RESUME_OPEN`接手已commit未入链的连续commits时先追加`RECOVERED_HEAD_ADVANCE`；terminal inputs后追加`TERMINAL_PREPARED`。缺事件不得写receipt。

双HEAD与入口固定：`NEW`仅attempt-001/generation-000001且accepted=base=current；`NEW_AFTER_DISPOSITION`仅新attempt/generation-000001且base=current=closed receipt head、accepted不变；`RESUME_OPEN`仅同一无receipt attempt的下一generation且base是origin descendant。`NEW`/`RESUME_OPEN` disposition为`NONE`；`NEW_AFTER_DISPOSITION`必须验证canonical disposition。全stage diff/scope从`E01_ACCEPTED_HEAD`计算。禁止目录发现、自造ID、猜latest或自行开始P06。另重哈希P01–P04 handoff中的registry/status、PDF/continuity contracts、dependency locks；identity后漂移按合法blocked/aborted receipt闭合。

## 3. P05 独占冻结的 canonical artifacts

```text
evaluation/e01/prompts/custom_gpt4o_seam_mqm.v1.md
evaluation/e01/prompts/custom_gpt4o_seam_mqm_schema_repair.v1.md
evaluation/e01/contracts/custom_gpt4o_seam_mqm.v1.json
evaluation/e01/contracts/custom_gpt4o_seam_mqm_schema_repair.v1.json
evaluation/e01/schemas/custom_gpt4o_seam_mqm_request_item.v1.schema.json
evaluation/e01/schemas/mqm_auto_anonymous_manifest.v1.schema.json
evaluation/e01/schemas/custom_gpt4o_seam_mqm_response.v1.schema.json
evaluation/e01/contracts/mqm_auto_budget_formula.v1.json
evaluation/e01/provenance/mqm_auto_dependencies.lock.json
evaluation/e01/contracts/build/P05/mqm.automated_gpt4o_accuracy.formula.json
evaluation/e01/contracts/build/P05/mqm.automated_gpt4o_fluency.formula.json
evaluation/e01/contracts/build/P05/mqm.automated_gpt4o_accuracy.threshold.json
evaluation/e01/contracts/build/P05/mqm.automated_gpt4o_fluency.threshold.json
evaluation/e01/contracts/build/P05/build_manifest.lock.json
```

这些路径和 SHA 必须进入 P05 handoff，P13只能消费。两个ID的formula/threshold只能使用上述 `evaluation/e01/contracts/build/P05/{metric_id}.formula.json|threshold.json` exact refs；threshold写`DESCRIPTIVE_ONLY`，不得另选路径。唯一terminal metric IDs是`mqm.automated_gpt4o_accuracy`和`mqm.automated_gpt4o_fluency`；所有key只用P02的canonical五字段。P02提供共享metric/status schema，不提供本 evaluator 的prompt、weights、budget、parse或retry规则。

P05必须逐ID引用P02的`automated_mqm_items_v1` universe、expected predicate matrix以及immutable `tool_object_id/tool_strategy`。P13解盲后，任何非`AVAILABLE` operand只能生成引用canonical `operand_state_path/operand_state_sha256`的`handler_item_result.item_outcome=NOT_SCORED_OPERAND_STATE`；judge/runtime失败才写`RUNTIME_FAILED`。匿名request中的eligibility/not-submission是网络路由合同，不是handler item outcome。terminal status/reason只可由expected matrix唯一推出；P05另记`stage_action`，不得把本阶段“创建runner”改写成object strategy。

## 4. 测评对象与固定 slot

该 judge 评价完整 source semantic unit 跨越物理页/栏接缝后，匿名 target window 中的 accuracy 与 fluency 错误。真实 slot 在 P10 固定为：

```text
(9 page positive seams + 16 scoped column positive seams) * 2 arms = 50 slots
```

source unresolved、output/page/member missing、mapping unresolved 的 slot仍保留，但不发送空请求；匿名request只保存operand-state commitment与not-submission路由原因，P13解盲后才引用P02两层ledger记账。一个可评分 slot只发一个 logical base request，同时产生 accuracy 与 fluency 两个 metric operand。

`automated_mqm_items_v1` 是 supporting universe，50个slot的terminal state全部由P13写，不能由P05/P10/P12预写。request-eligible且packet/commitment验证通过时，supporting automated-item固定为`AVAILABLE`；这个input事实不因最终response是`ERRORS|NO_ERROR|NOT_SCORABLE`或后续judge lifecycle失败而改变。fixed non-submission在解盲并验证commitment后，supporting item写与P12 canonical arm-seam不可用事实一致的非`AVAILABLE` state/reason；handler仍以P12 `arm_seam_operands_v1`为primary并引用其canonical state path/hash，P13 supporting state另存path/hash。故合法`NOT_SCORABLE`是supporting operand=`AVAILABLE`且handler=`OMITTED_BY_CONTRACT`；judge lifecycle/最终invalid是supporting operand=`AVAILABLE`且handler=`RUNTIME_FAILED`；fixed non-submission才是primary非`AVAILABLE`且handler=`NOT_SCORED_OPERAND_STATE`。不得把review verdict或runtime failure倒写为operand state。

`custom_gpt4o_seam_mqm_request_item.v1.schema.json` 是 `--items` 的唯一匿名operand schema，顶层`additionalProperties=false`并以`oneOf`冻结两种互斥row：

- eligible row恰含 `schema_version,anonymous_packet_id,eligibility=ELIGIBLE,operand_state_commitment_sha256,source_language,target_language,complete_source_unit,source_left_context,source_right_context,target_window,source_character_offsets,target_character_offsets,deterministic_completeness_status,source_packet_sha256,target_packet_sha256`；
- fixed non-submission row恰含 `schema_version,anonymous_packet_id,eligibility=NOT_SUBMITTED_FIXED_REASON,operand_state_commitment_sha256,not_submitted_reason,source_packet_sha256,target_packet_sha256`；`not_submitted_reason`只允许 `SOURCE_POINT_UNRESOLVED|ARM_UNAVAILABLE|PAGE_MISSING|EXPECTED_TARGET_ITEM_MISSING|MAPPING_UNRESOLVED|MULTIPLE_PLAUSIBLE|EXTRACTION_FAILED|NOT_ASSESSABLE`。该row不允许任何source/context/target文本或offset。

两支都明确禁止字段`item_outcome`；`operand_state_commitment_sha256`是P10/P12 sealed真实operand-state tuple的不可逆commitment，不是path/hash泄漏。P13 finalizer解盲后才把not-submitted row投影为`NOT_SCORED_OPERAND_STATE`并引用真实state path/hash。

两种row都明确禁止真实 `item_id,seam_point_id,arm_id,document_id,direction,filename,model,glossary_state` 及任何可逆路径。eligible row的`source_language,target_language`只允许`en|zh`且不得相同；`complete_source_unit,target_window`是非空UTF-8/NFC string，左右context是UTF-8/NFC且允许位于文档边缘时为空。两个offset字段都是`additionalProperties=false`对象`{start_0b,end_0b_exclusive}`，必须分别精确等于`{0,codepoint_length(complete_source_unit)}`和`{0,codepoint_length(target_window)}`；`deterministic_completeness_status`唯一值为`COMPLETE`。真实身份只存在P10 canonical `.runtime/e01/{batch_id}/blind/sealed_automated_mqm_map.json`，P05 runner在匿名结果锁定前无权读取。schema verifier还必须证明50行的两分支partition完整，不能让一个row同时满足两支。

同目录`manifest.lock.json`只允许`mqm_auto_anonymous_manifest.v1.schema.json`，root `additionalProperties=false`且字段名精确为：

```text
schema_version, batch_id, producer_command_id
items_path, items_sha256, row_count
public_anonymous_universe_path, public_anonymous_universe_sha256, public_universe_commitment_sha256
continuity_term_contract_sha256, request_item_schema_sha256, manifest_schema_sha256
eligible_count, fixed_non_submission_count
ordered_anonymous_packet_ids_sha256, eligibility_partition_sha256, one_to_one_accounting_sha256
manifest_body_sha256
```

`schema_version="mqm_auto_anonymous_manifest.v1"`、`producer_command_id="measure.seams.v1"`、`row_count=50`、`eligible_count+fixed_non_submission_count=50`。`items_path`必须是本batch canonical `.runtime/e01/{batch_id}/candidates/mqm_auto/anonymous_request_items.lock.jsonl`，public path必须是`evaluation/e01/frozen/target/automated_mqm_anonymous_universe.lock.json`。`ordered_anonymous_packet_ids_sha256`哈希items按ID UTF-8 byte lexical排序后的JCS ID数组；`eligibility_partition_sha256`哈希同序`{anonymous_packet_id,eligibility,operand_state_commitment_sha256,not_submitted_reason_or_null,source_packet_sha256,target_packet_sha256}`数组；`one_to_one_accounting_sha256`哈希同序exact join的`{anonymous_packet_id,public_packet_commitment,request_row_sha256}`数组。`manifest_body_sha256`是移除自身字段后整个manifest的RFC8785 JCS bytes SHA-256；完整文件SHA由stage artifact index保存，禁止自引用。manifest不得含真实item/arm/document/direction或sealed map bytes。

P10/P12 packet builder必须先按固定50-slot universe产生 canonical匿名manifest；每个真实slot恰好对应一个随机不可逆 `anonymous_packet_id`，public manifest只含50个匿名ID、上述eligible operand或fixed non-submission row和packet hash。request eligibility当且仅当匿名packet内source resolved、全部members complete、target window唯一映射、`complete_source_unit/target_window`非空、contexts/语言/hash/offset通过；member missing必须编码为`not_submitted_reason=EXPECTED_TARGET_ITEM_MISSING`，绝不提交judge，具体`member_missing`只可作为非公开evidence detail。

`plan` 对匿名manifest作 exact one-to-one accounting，把50个 `anonymous_packet_id` 的 `eligible|not_submitted_reason`、request packet hash和排序位置写进 budget lock；可评分请求顺序固定为 `anonymous_packet_id` UTF-8 byte lexicographic。重复、漏项、非manifest ID、身份字段泄漏或provenance/hash不符时在任何网络前非零退出。P13不得另写 selector，也不得在anonymous terminal lock完成前加载sealed map。

## 5. Response schema：verdict、omission anchor 与错误互斥

顶层必须是：

```text
schema_version
anonymous_packet_id
verdict = ERRORS | NO_ERROR | NOT_SCORABLE
not_scorable_reason = null | COMPLETENESS_FAILURE | INSUFFICIENT_SOURCE | INVALID_OFFSETS
errors[]
```

`NO_ERROR` 是顶层 verdict，不是 error category。约束：

- `NO_ERROR`：`errors=[]`、`not_scorable_reason=null`；
- `NOT_SCORABLE`：`errors=[]`、reason非空；
- `ERRORS`：至少一个 error、reason=null；
- 不允许 `no_error` 出现在 category，也不允许 no-error 与 errors 共存。

error 字段：

```text
error_id
dimension = accuracy | fluency
category
severity = major | minor | neutral
target_span = null | {start,end}
insertion_anchor = null | integer
source_evidence_span = {start,end}
reason
```

允许 category：

```text
accuracy/addition
accuracy/omission
accuracy/mistranslation
accuracy/untranslated
fluency/grammar
fluency/punctuation
fluency/spelling
fluency/typography_or_encoding
fluency/unintelligible
non_translation
```

offset 均为各 packet 字符串的 0-based、end-exclusive Unicode code-point offset。

- `accuracy/omission` 必须 `target_span=null`，并给出 `0 <= insertion_anchor <= len(target_window)`；这解决“缺失内容没有可圈 target span”的情况。
- 其他 category 必须有非空 target span，`insertion_anchor=null`。
- `non_translation` 必须 dimension=accuracy、severity=major、target span覆盖被判定的现有 target window；它与所有其他 errors互斥。
- 完全缺 target 是 deterministic completeness failure，顶层 `NOT_SCORABLE`，不是 non-translation。
- exact duplicate error非法；不同 category 的重叠 span允许但 validator记录 overlap。

validator 必须再强制：每个 `source_evidence_span` 非空且 `0 <= start < end <= len(complete_source_unit)`；每个非 omission `target_span` 非空且 `0 <= start < end <= len(target_window)`；`non_translation.target_span` 必须恰为 `{0,len(target_window)}`；`accuracy/*` 只能配 `dimension=accuracy`，`fluency/*` 只能配 `dimension=fluency`，`non_translation` 只能配 accuracy。`error_id` 在 item内唯一；上述跨字段约束由 schema `if/then/allOf` 加 parser 二次校验，不能只写在 prompt。任一非法 response 不得部分计分。

## 6. 权重与聚合

每个 error 的权重按以下优先级确定：

```text
category == non_translation                  -> 25
severity == major                            -> 5
severity == minor and category == fluency/punctuation -> 0.1
severity == minor                            -> 1
severity == neutral                          -> 0
```

non-translation 不再乘 major=5；它的最终权重就是25。每个匿名 logical item先只输出绑定 `anonymous_packet_id` 的 `accuracy_weighted_sum`、`fluency_weighted_sum`、total。50个匿名 terminal record全部 immutable lock后，P13才可用第11节 `mqm-auto finalize` 一次读取`sealed_automated_mqm_map.json`，把记录join回point/document/direction以及canonical `arm_id`；not-scorable率独立，不用0填分。finalize前的任何文件都不能含真实arm/document，两个metric的`measurement_method`在成功/非成功row上始终固定为`AUTOMATED_LLM_JUDGE`，绝不标deterministic/human；它不是status或reason字段。

两个 terminal metric 都是“penalty，越低越好”。逐 slot 的 `x_accuracy/x_fluency` 分别是该 dimension 的权重和；`NO_ERROR` 两者均为0；`non_translation` 只给 accuracy=25。P13解盲后的handler映射唯一为：合法`ERRORS|NO_ERROR`→`SCORED`；合法`NOT_SCORABLE`→`OMITTED_BY_CONTRACT,score_fields=null,quality_outcome=NOT_JUDGED`；非AVAILABLE operand→`NOT_SCORED_OPERAND_STATE`并引用state path/hash；最终invalid/judge lifecycle失败→`RUNTIME_FAILED`。后三者均不补0。document row：`numerator=sum(x_dimension)`、`denominator=scored_slots_in_document`、`value=numerator/denominator`。direction与overall row对有可评分值的document做**等权 macro**：`numerator=sum(document_value)`、`denominator=scored_document_count`、`value=numerator/denominator`；arm只写canonical key的`arm_id`。另存slot-level `eligible/scored/unknown/coverage`、total penalty与not-scorable率。point/item只保存原子penalty，不创建未注册metric key。P13无权改为每词归一、seam micro或两维总分。

metric status由P02 expected matrix冻结：任一纳入当前stratum的handler `RUNTIME_FAILED`触发`FAILED/EVALUATOR_RUNTIME_ERROR`且不可发布；operand state=`EXTRACTION_FAILED`本身只使handler=`NOT_SCORED_OPERAND_STATE`，不得冒充judge/runtime failure，其row分支按matrix的有序predicate唯一决定。document-arm整体不可用使document row=`NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE`；direction/overall仍只对其他有值document做macro并报告coverage，若没有任何有值document才同样not-evaluable。无可评分项且全因mapping/multiple plausible按matrix为`NOT_EVALUABLE/OPERAND_MAPPING_UNRESOLVED`；数值分母为0且全部是合法`NOT_SCORABLE`时为`NOT_APPLICABLE/NO_DENOMINATOR`；eligible_count=0按matrix的NO_CASE predicate，不得与数学零分母混写。其余为`execution_status=SUCCESS,reason_code=NONE`，而`measurement_method`独立固定为`AUTOMATED_LLM_JUDGE`。任何缺失分支都不生成合成0 penalty。

## 7. 完整自定义 prompt

`custom_gpt4o_seam_mqm.v1.md` 必须逐字包含下列 system 核心，不得在 P13 临时改写：

```text
You are a translation quality judge. Evaluate one complete source semantic unit and one translated target window that crosses a physical page or column boundary. Judge only translation accuracy and linguistic fluency in the supplied text. Do not judge page layout, glossary use, system identity, publication identity, or another system.

Return exactly one verdict: ERRORS, NO_ERROR, or NOT_SCORABLE. Use NOT_SCORABLE only when the packet itself lacks the text or offsets needed to judge. Use NO_ERROR only with an empty error list.

Allowed error categories are accuracy/addition, accuracy/omission, accuracy/mistranslation, accuracy/untranslated, fluency/grammar, fluency/punctuation, fluency/spelling, fluency/typography_or_encoding, fluency/unintelligible, and non_translation. Use major when meaning is materially changed, removed, invented, or obscured; minor for a local recoverable error; neutral only for a real issue with no quality penalty. Use non_translation only when target text exists but does not translate the source.

For omission, target_span must be null and insertion_anchor must identify the target code-point boundary where the omitted meaning belongs. For every other error, provide an exact non-empty target span and no insertion anchor. Cite an exact source evidence span. Offsets are zero-based, end-exclusive Unicode code-point offsets. Return JSON only and do not infer text outside the packet.
```

user fields顺序固定：`anonymous_packet_id`、`source_language`、`target_language`、`complete_source_unit`、`source_left_context`、`source_right_context`、`target_window`、`source_character_offsets`、`target_character_offsets`、`deterministic_completeness_status`。缺字段不发请求；system/user payload都不得出现真实item、arm、document、direction或path。

calibration 必须逐字冻结以下四例；未列出的顶层schema/version字段由fixture补齐，下面字段和值不可改：

```json
{
  "example": "major_omission",
  "source": "The device stores energy and releases it at night.",
  "target": "该设备储存能量。",
  "expected": {
    "verdict": "ERRORS",
    "not_scorable_reason": null,
    "errors": [{
      "error_id": "e1",
      "dimension": "accuracy",
      "category": "accuracy/omission",
      "severity": "major",
      "target_span": null,
      "insertion_anchor": 7,
      "source_evidence_span": {"start": 25, "end": 50},
      "reason": "The target omits the release-at-night proposition."
    }]
  }
}
```

```json
{
  "example": "minor_punctuation",
  "source": "该系统在夜间运行。",
  "target": "The system operates at night,",
  "expected": {
    "verdict": "ERRORS",
    "not_scorable_reason": null,
    "errors": [{
      "error_id": "e1",
      "dimension": "fluency",
      "category": "fluency/punctuation",
      "severity": "minor",
      "target_span": {"start": 28, "end": 29},
      "insertion_anchor": null,
      "source_evidence_span": {"start": 0, "end": 9},
      "reason": "A sentence-final comma is used where terminal punctuation is required."
    }]
  }
}
```

```json
{
  "example": "non_translation",
  "source": "The warning is a valid translation.",
  "target": "Bananas orbit quietly.",
  "expected": {
    "verdict": "ERRORS",
    "not_scorable_reason": null,
    "errors": [{
      "error_id": "e1",
      "dimension": "accuracy",
      "category": "non_translation",
      "severity": "major",
      "target_span": {"start": 0, "end": 22},
      "insertion_anchor": null,
      "source_evidence_span": {"start": 0, "end": 35},
      "reason": "The existing target is unrelated to the supplied source."
    }]
  },
  "expected_weight": 25
}
```

```json
{
  "example": "no_error",
  "source": "The committee adopted the proposal unanimously.",
  "target": "委员会一致通过了该提案。",
  "expected": {
    "verdict": "NO_ERROR",
    "not_scorable_reason": null,
    "errors": []
  }
}
```

四例只用 synthetic text，不含真实 corpus；parser golden必须逐字匹配offset和weight。

## 8. 模型、实际版本与独立性限制

固定请求参数：

```text
model alias=gpt-4o
temperature=0
API=OpenAI Responses API (`client.responses.create`)
structured output=`text.format={type:json_schema,name:custom_gpt4o_seam_mqm_v1,strict:true,schema:RESPONSE_SCHEMA_OBJECT}`，其中对象bytes来自冻结schema
max_output_tokens=2400
one logical item per base request
request_timeout_seconds=90
max_pre_send_retries=2
pre_send_backoff_seconds=[1,4]
```

若实际 endpoint/model 不支持上述 strict Responses API 形态，batch 阻塞；不得降级 Chat Completions、JSON mode或自由文本 parser。SDK固定 `openai==1.68.2`，tokenizer固定`tiktoken==0.9.0`；精确 sdist/wheel hashes写 dependency lock，`uv sync --frozen`不允许漂移。

每个 response 必须保存 API 返回的 `actual_model`；不能从 alias猜 snapshot。一个 batch 内所有成功 base/repair response 的 `actual_model` 必须完全一致。若出现多个 actual model，保留全部原始证据，停止后续提交，receipt 的 `executor_outcome=BLOCKED_EXTERNAL`，block详情列出实际model集合；不写未登记的metric reason code，不得合并打分或选择性重跑。

翻译与 judge 都使用 GPT-4o alias 是方法限制；报告必须披露，不能声称 evaluator 与被测模型独立。

## 9. Cache、提交状态与 retry

base cache/request identity使用唯一length-prefix编码：`LP(x1,...,xn)`把每个UTF-8/bytes分量编码为`uint64 big-endian byte_length || raw_bytes`并顺序连接；任何实现不得直接做无边界字符串拼接。固定为：

```text
base_cache_key = SHA256(LP(prompt_bytes,response_schema_bytes,contract_bytes,model_alias,canonical_parameter_json,source_packet_sha256,target_packet_sha256))
base_request_id = SHA256(LP("mqm-auto-base-v1",batch_id,anonymous_packet_id,base_cache_key))
```

其中`canonical_parameter_json = JCS({max_output_tokens: 2400, model: "gpt-4o", response_schema_sha256: lower_hex(SHA256(response_schema_bytes)), temperature: 0})`；这是构造规则而不是模板，序列化前必须代入实际冻结schema hash。所有`*_sha256`分量以64位小写ASCII hex进入LP。

只允许同一 batch、相同 key 断点恢复。每个可评分 operand必须有本批真实 `submission_id`；旧 batch response不得冒充。base状态固定：`PLANNED -> BASE_SUBMIT_INTENT -> BASE_SUBMITTED -> BASE_RESPONSE_RECEIVED -> BASE_VALIDATED`。intent后本地无法证明是否提交时先写durable intermediate `SUBMISSION_AMBIGUOUS`并做**一次**provider attach/reconcile；仍不能唯一识别submission/response时原子终结item=`RUNTIME_FAILED`、evidence `ambiguous_submission=true`，metric reason=`EVALUATOR_RUNTIME_ERROR`，禁止重发。

令`D=.runtime/e01/{batch_id}/mqm-auto/requests/{anonymous_packet_id}`；ambiguity/reconcile/terminal的canonical不可覆盖路径固定为：base `D/base.submission-ambiguous.lock.json`、`D/base.reconcile-001.lock.json`，repair `D/repair.submission-ambiguous.lock.json`、`D/repair.reconcile-001.lock.json`，最终`D/terminal.lock.json`。ambiguous lock必须在attach/reconcile前exclusive-create并fsync；reconcile lock以`attempt=1`记录provider query/attachment evidence hash和唯一结果，路径存在即证明一次机会已消费，禁止第二次query。仍歧义时terminal lock写canonical item outcome`RUNTIME_FAILED`和`ambiguous_submission=true`；能唯一attach时继续原状态机，但ambiguous/reconcile locks永久保留。任何命令都不得删除、改名或用sequence文件绕过一次上限。

只有 transport 明确证明 request未离开 client 时可重试；每个 proven-not-sent failure最多额外2次，分别等待1、4秒后把同一 immutable request追加到全局队尾，保证所有item按`anonymous_packet_id`排序的首轮机会先于任何第三次尝试。任何可能已送达的intent进入上述`SUBMISSION_AMBIGUOUS -> one reconcile -> RUNTIME_FAILED或attach`，不重试。

schema-invalid base response最多一次**持久、schema-only** repair；repair是第二次付费请求并使用同一 model alias/temperature/schema/actual-model一致性门禁。repair system prompt逐字固定为：

```text
The previous response failed the frozen response schema. Return exactly one corrected JSON object conforming to that schema. Preserve the original judgment, evidence, categories, severities, and spans except where a listed schema validation error makes that exact representation impossible. Correct structure only. Do not add evidence, reconsider translation quality, or discuss the correction. Return JSON only.
```

repair user payload是以下对象的RFC 8785 JCS UTF-8 bytes；所有object key递归按JCS排序、数组保持下述固定顺序、禁止NaN/Infinity和额外字段。`validation_errors`先按`(json_pointer,validator,error_code)`的UTF-8 bytes三元组排序，再进入JCS：

```text
schema_version = custom_gpt4o_seam_mqm_repair.v1
anonymous_packet_id
base_request_id
original_anonymous_request = 完整冻结request object
invalid_response_base64 = base response原始UTF-8 bytes的RFC4648 base64
base_response_sha256
validation_errors[] = 按(json_pointer,validator,error_code)排序的{json_pointer,validator,error_code,expected}
validation_errors_sha256
response_schema_sha256
repair_instruction_sha256 = 上述system prompt SHA-256
```

identity和cache固定为：

```text
repair_payload_sha256 = SHA256(canonical repair user payload bytes)
repair_request_id = SHA256("mqm-auto-repair-v1\0" || base_request_id || base_response_sha256 || validation_errors_sha256 || repair_payload_sha256)
repair_cache_key = SHA256(LP(repair_system_bytes,repair_payload_bytes,response_schema_bytes,contract_bytes,model_alias,canonical_parameter_json))
```

完整状态机只有两条成功路径与两条失败路径：`... -> BASE_RESPONSE_RECEIVED -> BASE_VALIDATED -> TERMINAL_VALIDATED`；或`... -> BASE_RESPONSE_RECEIVED -> REPAIR_REQUIRED -> REPAIR_SUBMIT_INTENT -> REPAIR_SUBMITTED -> REPAIR_RESPONSE_RECEIVED -> REPAIR_VALIDATED -> TERMINAL_VALIDATED`；base/repair非法且不可再修、或ambiguous reconcile失败则原子进入`TERMINAL_RUNTIME_FAILED`。runner必须在任何repair网络调用前以exclusive-create写 `.runtime/e01/{batch_id}/mqm-auto/requests/{anonymous_packet_id}/repair.intent.lock.json`，内容恰含`schema_version,anonymous_packet_id,base_request_id,base_response_sha256,validation_errors_sha256,repair_payload_sha256,repair_request_id,repair_cache_key,response_schema_sha256,created_at`，再fsync文件和parent；随后才可提交。同路径存在时只能byte-identical验证，绝不创建第二个repair。若intent存在而无可证明response/submission state，写intermediate `SUBMISSION_AMBIGUOUS`并对同一provider request做一次attach/reconcile；仍不能唯一识别时终结`RUNTIME_FAILED,ambiguous_submission=true`，不重发。response raw、submission ID、actual model和usage分别exclusive-create到同item目录；resume只能validate或attach，不能再次调用repair。

超过全批 repair cap时，按 `anonymous_packet_id` byte lexicographic选前 `repair_request_cap` 个 invalid item。未获选、repair payload `o200k_base>5000`、repair response再次非法、schema repair lifecycle异常，均终结为 item `RUNTIME_FAILED`；unblind后包含该item的accuracy/fluency document row及包含该document的direction/overall row均为`FAILED/EVALUATOR_RUNTIME_ERROR`，`value/numerator/denominator=null,publishable=false`，不含该item的其他document row仍可SUCCESS。具体repair accounting code只存在evidence字段，不能冒充P02 reason code。不得使用`REVIEW_FAILED`、`EVALUATOR_INVALID_RESPONSE`或任何未登记reason，也不得把invalid item补0/丢行。repair成功只接受一个response；没有第二次repair或无限retry。

base和repair各自的intent、provider submission、raw response、validation与terminal record都绑定request/cache/payload hash；同输入重复`run`只能attach、validate或byte-identical no-op。fixtures必须模拟 intent前crash、intent后未知、provider已接收但本地未attach、response已落盘、invalid后repair intent crash及重复resume，证明远程logical request数不会因恢复增加。

共享外部阻塞（认证/权限/额度、provider明确不可用、请求model不可用，或连续证明为provider级而非item级的连接失败）触发后，runner必须立即停止创建新的base/repair intent；所有尚无任何submit intent的剩余匿名slot追加transient状态`NOT_SUBMITTED_EXTERNAL_BLOCK`，它不是P02 item outcome、不是terminal、不得进入`anonymous_results.lock.jsonl`或metric ledger。已经有intent的slot仍按attach/ambiguous规则处理，不能回写成未提交。

每次`run`都把hash-chained状态追加到 `.runtime/e01/{batch_id}/mqm-auto/run_status/{sequence_6_digit}.lock.json`，字段固定含`run_state=COMPLETE|BLOCKED_EXTERNAL|ACTIVE|PROTOCOL_BLOCKED,pending_count,active_count,ambiguous_count,terminal_count,not_submitted_external_block_count,root_state_sha256`。共享外部阻塞是预期可恢复状态：`run`完成持久化后以命令级success返回并明确`run_state=BLOCKED_EXTERNAL`，使executor可写BLOCKED_EXTERNAL handoff；但只要`pending_count>0`，禁止创建anonymous results root lock、禁止`finalize`、禁止terminal metric。恢复时重跑同一immutable budget/items，只允许对最新transient状态且从未有intent的slot按anonymous ID顺序提交；已terminal/intent/ambiguous slot不能重发。`verify-run`必须验证并输出complete与blocked/pending的不同状态，绝不能把“journal合法”误报为evaluation complete。

## 10. 预算公式与 P13 实际 budget lock

P05 只冻结公式并在 fixtures验证，不为真实 batch提前写死“估计价格”。对 P13 提供的实际 `items`：

```text
n = count of complete, uniquely mapped, request-eligible slots
base_request_cap = n
repair_request_cap = ceil(0.10 * n), n=0时为0
total_request_cap = base_request_cap + repair_request_cap
base_input_token_cap = sum of o200k_base token counts for all exact request payloads
repair_input_token_cap = repair_request_cap * 5000
output_token_cap = total_request_cap * 2400
```

`--items`必须是P10/P12生成的50行匿名 MQM packet manifest，selection不能靠真实item字符串/arm/顺序：CLI逐 `anonymous_packet_id` 与public anonymous-universe commitment作exact join；恰好50项进入plan accounting。缺ID、重复ID、身份字段或额外伪anonymous ID使plan失败。runner不得读取 `item_universes.lock.json` 中的真实映射；只有finalize阶段可读`sealed_automated_mqm_map.json`。

`tiktoken`、encoding=`o200k_base` 和 package/hash写 dependency lock。P13 必须先运行 `plan --items --out` 生成本 batch immutable budget lock；`run` 缺 `--budget-lock`、items hash不符或 cap超限都拒绝网络。美元成本只按实际 usage和当时提供的外部价目记录，不能成为 P05 的固定方法合同。

budget lock同时冻结每个 eligible request 的 exact payload token count、全50项 selection outcome、lexicographic request order、base/repair caps与 input/output caps；只允许原子首次创建或 byte-identical复验。P05冻结的是上限公式，P13才基于实际 items物化该 batch lock。

## 11. 必须实现的四个 canonical production CLI

```text
e01-eval mqm-auto plan --items PATH --out PATH
e01-eval mqm-auto run --batch-id ID --items PATH --budget-lock PATH --allow-network
e01-eval mqm-auto finalize --batch-id ID --items PATH --budget-lock PATH --unblind-map PATH --require-all-anonymous-locked
e01-eval mqm-auto verify-run --batch-id ID --items PATH --budget-lock PATH --require-fixed-universe
```

P05 build阶段只通过pytest fake transport调用这四个command的Python entry points，不执行production `run --allow-network`。`run`在无`--allow-network`时必须使用deny transport并失败关闭；不能读取BabelDOC translator client。不得添加第五个production命令；offline golden由下列tests直接验证。

P13 production输出路径由P05固定：

```text
.runtime/e01/{batch_id}/mqm-auto/raw/**
.runtime/e01/{batch_id}/mqm-auto/cache/**
.runtime/e01/{batch_id}/mqm-auto/requests/{anonymous_packet_id}/**
.runtime/e01/{batch_id}/mqm-auto/run_status/{sequence_6_digit}.lock.json
.runtime/e01/{batch_id}/mqm-auto/anonymous_results.lock.jsonl
.runtime/e01/{batch_id}/mqm-auto/evaluation_budget.lock.json
evaluation/e01/reports/{batch_id}/ledgers/P13_operand_states.jsonl
evaluation/e01/reports/{batch_id}/ledgers/P13_items.jsonl
evaluation/e01/reports/{batch_id}/ledgers/P13_metrics.jsonl
evaluation/e01/reports/{batch_id}/automated_gpt4o_seam_mqm.json
```

`P13_operand_states.jsonl`恰含`automated_mqm_items_v1`的50条terminal `operand_state.v1`；`P13_items.jsonl`恰含两个MQM handler按metric/subtype展开的`handler_item_result.v1`，两者不得混用字段、owner或canonical key。finalize必须同时物化并交叉验证这两个ledger，后者逐项保存primary P12 arm-seam state ref及supporting P13 automated-item state ref。

`--items`只接受 `.runtime/e01/{batch_id}/candidates/mqm_auto/anonymous_request_items.lock.jsonl`及其同目录manifest，`plan --out`必须指向上述budget path；run/verify拒绝其他batch owner或items hash。`run`只写匿名request/raw/cache和append-only status；所有submission ambiguity完成一次reconcile并attach或终结RUNTIME_FAILED、且`pending=active=0`时，才由50个per-item terminal records原子物化唯一`anonymous_results.lock.jsonl`。运行期间由访问审计强制`sealed_automated_mqm_map.json` reads=0；50个anonymous ID最终必须各为immutable `VALIDATED|NOT_SUBMITTED_FIXED_REASON|RUNTIME_FAILED`，`SUBMISSION_AMBIGUOUS`只是journal intermediate，不是50-partition terminal；`NOT_SUBMITTED_EXTERNAL_BLOCK`仍是可恢复pending并禁止results root/finalize。`finalize`是唯一允许读取`.runtime/e01/{batch_id}/blind/sealed_automated_mqm_map.json`的MQM命令，且`--unblind-map`必须exact-equal该path；它先验证全部50行anonymous terminal record、raw/validation hash、results root SHA和result lock不可覆盖，只join身份并生成正式P13 ledger/report，不能改任何response、penalty或not-scorable verdict。RUNTIME_FAILED保留并使其所在strata failed/nonpublishable，但不阻止accounting/finalize。重复finalize只允许byte-identical。raw/cache不提交，ledger/report使用P02canonical keys和P05contract hash。

## 12. 工具/fork 决策、实现与测试

`object tool_strategy`逐字引用P02 immutable registry；`stage_action`单独记录。`—`表示P05不生成该对象的action row。

| 对象 | object `tool_strategy`（不变） | P05 `stage_action` |
| --- | --- | --- |
| 旧 GEMBA/splice 脚本 | `DO_NOT_FORK` | `—`；不得调用 |
| 公开 GEMBA-MQM prompt | `DO_NOT_FORK` | `—`；不得声称使用 |
| OpenAI SDK、tiktoken | `PINNED_DEPENDENCY` | `CALL_UNCHANGED` |
| custom prompt/runner/cache/budget/parser | `NEW_IMPLEMENTATION` | `CREATE_IMPLEMENTATION` |
| BabelDOC translator client | `REUSE_UNCHANGED` | `—`；P05不import、不调用 |

```text
evaluation/e01/src/e01_eval/judges/mqm_auto.py
evaluation/e01/src/e01_eval/judges/mqm_auto_cache.py
evaluation/e01/src/e01_eval/judges/mqm_auto_budget.py
evaluation/e01/src/e01_eval/cli.py
evaluation/e01/pyproject.toml
evaluation/e01/uv.lock
evaluation/e01/prompts/custom_gpt4o_seam_mqm.v1.md
evaluation/e01/prompts/custom_gpt4o_seam_mqm_schema_repair.v1.md
evaluation/e01/contracts/custom_gpt4o_seam_mqm.v1.json
evaluation/e01/contracts/custom_gpt4o_seam_mqm_schema_repair.v1.json
evaluation/e01/schemas/custom_gpt4o_seam_mqm_request_item.v1.schema.json
evaluation/e01/schemas/mqm_auto_anonymous_manifest.v1.schema.json
evaluation/e01/schemas/custom_gpt4o_seam_mqm_response.v1.schema.json
evaluation/e01/contracts/mqm_auto_budget_formula.v1.json
evaluation/e01/provenance/mqm_auto_dependencies.lock.json
evaluation/e01/contracts/build/P05/**
evaluation/e01/tests/fixtures/mqm_auto/**
evaluation/e01/reports/${E01_BATCH_ID}/build/P05_mqm_auto_build_report.json
${E01_HANDOFF_PATH}
${E01_RECEIPT_PATH}
```

共享 `cli.py`、`pyproject.toml`、`uv.lock` 只能追加本节 command registration及固定SDK/tokenizer依赖，禁止升级或重排无关依赖。fixtures覆盖50-slot匿名exact selector、真实item/arm/document/direction泄漏即失败、member missing不提交、三种顶层 verdict、dimension/category互斥、source/target span上下界、nullable omission anchor边界、non-translation权重、no-error互斥、invalid span、malformed JSON、base/repair cache hit、submit ambiguous只做一次reconcile且无法attach后terminal `RUNTIME_FAILED/ambiguous_submission=true`、pre-send 2次queue-tail retry、exact repair prompt/payload/request/cache IDs、repair intent-before-call、attach/reconcile、one-response/one-repair、deterministic selection/per-request 5000-token gate/cap、invalid terminal=`RUNTIME_FAILED`且metric=`FAILED/EVALUATOR_RUNTIME_ERROR`、shared external block立即停止新intent并写transient`NOT_SUBMITTED_EXTERNAL_BLOCK`、blocked run命令success但finalize/results-root拒绝、resume只提交无intent pending slots、actual-model混用、anonymous locks前blind-map reads=0、50行锁后single unblind finalize、document-macro aggregation和 accuracy/fluency共享 logical_request_id。

```bash
uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_mqm_auto_prompt.py
uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_mqm_auto_schema.py
uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_mqm_auto_weights.py
uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_mqm_auto_cache.py
uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_mqm_auto_budget.py
uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_mqm_auto_cli.py
```

sentinel transport必须证明真实 network=0、`OPENAI_API_KEY` reads=0。唯一 tracked 写入限上述 P05文件；不得读 target或改既有合同。

## 13. Executor handoff、receipt 与停止

第12节每个test只通过`record-executor-test`实际执行并原子生成`${E01_STAGE_DIR}/tests/<command-id>.json`。tracked实现/build report提交后追加`HEAD_ADVANCED`；恢复已提交未入链commits先追加`RECOVERED_HEAD_ADVANCE`。artifact/receipt inputs只能由`build-artifact-index`和`build-receipt-input`创建；二者与prior index就绪后追加`TERMINAL_PREPARED`，再写handoff/receipt。receipt四个HEAD由writer派生，调用方只传`--accepted-head`。

`receipt_write_input.invariants`只能含六个boolean key：`plan_hashes_unchanged,branch_unchanged,worktree_unchanged,protected_hashes_unchanged,stage_scope_respected,next_stage_started`；所有闭合路径最后一项false。网络/target/blind-map读取、retry/repair路径和prompt claim等build facts只写build report/artifact index。只有READY next=P06；blocked/aborted必须next=`NONE`并给block code/evidence。identity前preflight失败不建receipt；可恢复turn中断保持open等待`RESUME_OPEN`。

```bash
test -d "${E01_STAGE_DIR}" && test -f "${E01_PRIOR_RECEIPT_INDEX}"
git merge-base --is-ancestor "${E01_ACCEPTED_HEAD}" "$(git rev-parse HEAD)"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-executor-test \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --command-id p05_test_suite \
  --argv-redacted-json '["uv","run","--frozen","--no-sync","--project","evaluation/e01","pytest","-p","no:cacheprovider","-q","evaluation/e01/tests/test_mqm_auto_prompt.py","evaluation/e01/tests/test_mqm_auto_schema.py","evaluation/e01/tests/test_mqm_auto_weights.py","evaluation/e01/tests/test_mqm_auto_cache.py","evaluation/e01/tests/test_mqm_auto_budget.py","evaluation/e01/tests/test_mqm_auto_cli.py"]' \
  --out "${E01_STAGE_DIR}/tests/p05_test_suite.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_mqm_auto_prompt.py evaluation/e01/tests/test_mqm_auto_schema.py evaluation/e01/tests/test_mqm_auto_weights.py evaluation/e01/tests/test_mqm_auto_cache.py evaluation/e01/tests/test_mqm_auto_budget.py evaluation/e01/tests/test_mqm_auto_cli.py
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-artifact-index \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" \
  --artifact-spec 'p05_build_report|evaluation/e01/reports/'"${E01_BATCH_ID}"'/build/P05_mqm_auto_build_report.json|e01.p05_mqm_auto_build_report.v1|INTERNAL|application/json' \
  --artifact-spec 'p05_build_manifest|evaluation/e01/contracts/build/P05/build_manifest.lock.json|e01.contract_build_manifest.v1|INTERNAL|application/json' \
  --artifact-spec 'p05_dependencies|evaluation/e01/provenance/mqm_auto_dependencies.lock.json|e01.mqm_auto_dependencies.v1|INTERNAL|application/json' \
  --out "${E01_ARTIFACT_INDEX}"
case "${E01_EXECUTOR_OUTCOME}" in
  READY_FOR_VALIDATION) E01_RECEIPT_BRANCH=(--next-stage P06) ;;
  BLOCKED_EXTERNAL|BLOCKED_AUTHORITY|BLOCKED_PERMISSION|BLOCKED_PLAN_AMBIGUITY|ABORTED_PROTOCOL)
    : "${E01_BLOCK_CODE:?missing block code}"; : "${E01_BLOCK_EVIDENCE_REF:?missing block evidence}"
    E01_RECEIPT_BRANCH=(--next-stage NONE --block-code "${E01_BLOCK_CODE}" --block-evidence-ref "${E01_BLOCK_EVIDENCE_REF}") ;;
  *) exit 64 ;;
esac
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-receipt-input \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --executor-agent-id "${E01_EXECUTOR_AGENT_ID}" \
  --executor-outcome "${E01_EXECUTOR_OUTCOME}" --test-result "${E01_STAGE_DIR}/tests/p05_test_suite.json" \
  --invariant plan_hashes_unchanged=true --invariant branch_unchanged=true \
  --invariant worktree_unchanged=true --invariant protected_hashes_unchanged=true \
  --invariant stage_scope_respected=true --invariant next_stage_started=false \
  --output-artifact-id p05_build_report --output-artifact-id p05_build_manifest \
  --output-artifact-id p05_dependencies "${E01_RECEIPT_BRANCH[@]}" --out "${E01_RECEIPT_INPUT}"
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

build manifest必须逐文件列出第3/12节其余prompt/contract/schema/formula/threshold/test fixture及hash，verifier递归重哈希拒绝漏项；prior index精确列P01–P04。build report必须写`real_network_requests=0`、`target_bytes_read=0`、`sealed_automated_mqm_map_reads=0`、`unbounded_retry_paths=0`、`duplicate_repair_paths=0`、`gemba_public_prompt_claims=0`。executor不得写PASS；建议提交`eval(e01): build custom GPT-4o seam MQM judge`，写receipt后停止。

## 14. 主控只读验收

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
E01_VALIDATION_DIR=".runtime/e01/${E01_BATCH_ID}/control/controller/validation/P05/${E01_ATTEMPT_ID}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control begin-controller-validation \
  --batch-id "${E01_BATCH_ID}" --stage P05 --attempt-id "${E01_ATTEMPT_ID}" \
  --receipt "${E01_RECEIPT_PATH}" --handoff "${E01_HANDOFF_PATH}" \
  --expected-head "${E01_HEAD_SHA}" --plan "${E01_STAGE_PLAN}" \
  --expect-command p05_receipt_strict --expect-command p05_handoff_rehash \
  --expect-command p05_test_suite --expect-command p05_stage_journal \
  --expect-command p05_git_scope \
  --out "${E01_VALIDATION_DIR}/validation_intent.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p05_receipt_strict \
  --argv-redacted-json "$(jq -cn --arg p "${E01_RECEIPT_PATH}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-receipt","--receipt",$p,"--strict"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p05_receipt_strict.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "${E01_RECEIPT_PATH}" --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p05_handoff_rehash \
  --argv-redacted-json "$(jq -cn --arg p "${E01_RECEIPT_PATH}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-handoff","--receipt",$p,"--rehash-all"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p05_handoff_rehash.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "${E01_RECEIPT_PATH}" --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p05_test_suite \
  --argv-redacted-json '["uv","run","--frozen","--no-sync","--project","evaluation/e01","pytest","-p","no:cacheprovider","-q","evaluation/e01/tests/test_mqm_auto_prompt.py","evaluation/e01/tests/test_mqm_auto_schema.py","evaluation/e01/tests/test_mqm_auto_weights.py","evaluation/e01/tests/test_mqm_auto_cache.py","evaluation/e01/tests/test_mqm_auto_budget.py","evaluation/e01/tests/test_mqm_auto_cli.py"]' \
  --out "${E01_VALIDATION_DIR}/verifier_results/p05_test_suite.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_mqm_auto_prompt.py evaluation/e01/tests/test_mqm_auto_schema.py evaluation/e01/tests/test_mqm_auto_weights.py evaluation/e01/tests/test_mqm_auto_cache.py evaluation/e01/tests/test_mqm_auto_budget.py evaluation/e01/tests/test_mqm_auto_cli.py
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p05_stage_journal \
  --argv-redacted-json "$(jq -cn --arg p "${E01_ATTEMPT_IDENTITY}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-stage-journal","--attempt-identity",$p,"--strict","--rehash-all"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p05_stage_journal.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-stage-journal --attempt-identity "${E01_ATTEMPT_IDENTITY}" --strict --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p05_git_scope \
  --argv-redacted-json "$(jq -cn --arg b "${E01_ACCEPTED_HEAD}" --arg h "${E01_HEAD_SHA}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-git-scope","--stage","P05","--accepted-head",$b,"--head",$h]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p05_git_scope.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-git-scope --stage P05 --accepted-head "${E01_ACCEPTED_HEAD}" --head "${E01_HEAD_SHA}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control seal-controller-verifier-index \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --results-dir "${E01_VALIDATION_DIR}/verifier_results" \
  --out "${E01_VALIDATION_DIR}/verifier_index.lock.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-controller-acceptance \
  --validation-intent "${E01_VALIDATION_DIR}/validation_intent.json" \
  --verifier-index "${E01_VALIDATION_DIR}/verifier_index.lock.json" \
  --acceptance-outcome "${E01_ACCEPTANCE_OUTCOME}" \
  --out ".runtime/e01/${E01_BATCH_ID}/control/controller/accepted/P05.json"
```

非READY分支在三项只读复验后以75暂停，不创建controller acceptance，也不启动P06。阻塞解除或修复获批后，主控必须运行`write-controller-disposition --batch-id "${E01_BATCH_ID}" --stage P05 --closed-attempt-id ... --receipt ... --receipt-sha256 ... --controller-conclusion "${E01_CONTROLLER_CONCLUSION}" --authorized-next-attempt-id ... --resolution-evidence-ref ... --out ".runtime/e01/${E01_BATCH_ID}/control/controller/dispositions/P05/${E01_ATTEMPT_ID}.json"`；随后只可开启同stage的`NEW_AFTER_DISPOSITION`，accepted head保持closed receipt的logical accepted head，working base/current HEAD等于closed receipt head。不得为非READY receipt写acceptance或开启P06。

主控的五条 verifier 只能通过 `record-controller-verifier` 的 `--` 后 argv 执行；它们全部 frozen/no-sync，pytest 关闭 cache 并使用 repo 外临时目录。主控另从已重哈希 handoff 逐个重算第3节 artifact SHA，检查base/repair prompt文本、omission schema、weight25、匿名identity隔离、one-repair durable状态机、model consistency和budget公式。只有 sealed verifier index 和 canonical P05 controller acceptance 均写入后才可开启 P06。
