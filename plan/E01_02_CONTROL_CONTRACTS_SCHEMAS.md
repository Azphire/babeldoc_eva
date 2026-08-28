# P02 执行计划：控制协议、指标登记与数据 schema

## 1. 执行角色与停止点

本计划仅供P02专用写入Agent `e01_p02_executor`执行。它自足，只依赖主控显式提供且已验收的P01 acceptance、receipt、handoff及其中锁定的artifact；完成receipt后停止，不能执行P03。

本阶段建立独立评价 harness 的控制骨架、共同 ledger/status/tool-strategy schema，以及全部 handler 的 ID、阶段归属和允许维度。本阶段不冻结具体指标公式、阈值或评审 prompt；它们分别由 P03--P06 在各自 build plan 中实现并冻结，P06 汇成统一 contract bundle，P07 在任何 target runtime 前验收。P02 不读取目标输出、不调用 API、不计算真实分数。完成后写 receipt 并停止，不得执行 P03。

## 2. 固定对象与前置输入

- 纯上游产品：`babeldoc/**` 及 P01 `product_tree.lock.json` 所列全部产品文件，只读。
- 12 份 source、85 页、5 en→zh、7 zh→en，只读。
- 历史结果：`examples/ci/output_baseline`，只读；本阶段不得打开目标内容。
- 标注：`reviews/**`、`corpus/**`，只读；本阶段仅使用 P01 的计数和 schema inventory。
- 新输出根：`examples/ci/output_gpt4o_terms_once_v1`，本阶段不得创建。
- 前置 artifact：

```text
evaluation/e01/frozen/audit/batch_identity.lock.json
evaluation/e01/frozen/audit/product_tree.lock.json
evaluation/e01/frozen/audit/source_manifest.lock.json
evaluation/e01/frozen/audit/annotation_inventory.lock.json
evaluation/e01/frozen/audit/historical_artifacts.lock.json
evaluation/e01/frozen/audit/upstream_capabilities.lock.json
evaluation/e01/frozen/audit/tool_reuse.lock.json
```

开始前不得自行搜索 P01 receipt 或选择最大 attempt。主控派发必须逐字给出以下 frozen values；P02 在读取业务输入或写文件前先用 P01 bootstrap verifier 验证：

```bash
: "${E01_REPO_ROOT:?controller must pass canonical repo root}"
: "${E01_STAGE_PLAN:?controller must pass plan/E01_02_CONTROL_CONTRACTS_SCHEMAS.md}"
: "${E01_ACCEPTED_HEAD:?controller must pass the accepted P01 HEAD as logical predecessor}"
: "${E01_BASE_SHA:?controller must pass current P02 attempt working base}"
: "${E01_STAGE_ID:?must be P02}"
: "${E01_ATTEMPT_ID:?controller must pass attempt-NNN}"
: "${E01_ATTEMPT_MODE:?NEW, RESUME_OPEN, or NEW_AFTER_DISPOSITION}"
: "${E01_DISPATCH_GENERATION:?controller must pass six-digit generation}"
: "${E01_EXECUTOR_AGENT_ID:?controller must pass actual spawned agent id}"
: "${E01_CONTROLLER_DISPOSITION:?canonical path or NONE}"
: "${E01_CONTROLLER_DISPOSITION_SHA256:?sha256 or NONE}"
test "$E01_STAGE_ID" = P02
test "$E01_STAGE_PLAN" = plan/E01_02_CONTROL_CONTRACTS_SCHEMAS.md
cd "$E01_REPO_ROOT"
: "${E01_BATCH_ID:?}"
: "${E01_ACCEPTED_HEAD:?}"
: "${E01_PREV_ACCEPTANCE:?}"
: "${E01_PREV_ACCEPTANCE_SHA256:?}"
: "${E01_PREV_RECEIPT:?}"
: "${E01_PREV_RECEIPT_SHA256:?}"
: "${E01_PREV_HANDOFF:?}"
: "${E01_PREV_HANDOFF_SHA256:?}"
: "${E01_PREV_ATTEMPT_ID:?}"
git cat-file -e "${E01_ACCEPTED_HEAD}^{commit}"
git cat-file -e "${E01_BASE_SHA}^{commit}"
test "$(git rev-parse HEAD)" = "$E01_BASE_SHA"
case "$E01_ATTEMPT_ID" in attempt-[0-9][0-9][0-9]) ;; *) exit 64 ;; esac
test "$E01_PREV_ACCEPTANCE" = ".runtime/e01/$E01_BATCH_ID/control/controller/accepted/P01.json"
PYTHONDONTWRITEBYTECODE=1 python -B evaluation/e01/bootstrap/verify_p01.py \
  --repo-root . --verify-accepted-predecessor \
  --acceptance "$E01_PREV_ACCEPTANCE" --acceptance-sha256 "$E01_PREV_ACCEPTANCE_SHA256" \
  --receipt "$E01_PREV_RECEIPT" --receipt-sha256 "$E01_PREV_RECEIPT_SHA256" \
  --handoff "$E01_PREV_HANDOFF" --handoff-sha256 "$E01_PREV_HANDOFF_SHA256" \
  --attempt-id "$E01_PREV_ATTEMPT_ID" --expected-stage P01 \
  --batch-id "$E01_BATCH_ID" --accepted-head "$E01_ACCEPTED_HEAD" --strict
E01_STAGE_DIR=".runtime/e01/$E01_BATCH_ID/control/stages/P02/$E01_ATTEMPT_ID"
PYTHONDONTWRITEBYTECODE=1 python -B evaluation/e01/bootstrap/write_p01_control.py init-stage-attempt \
  --active-seed .runtime/e01/bootstrap/active_batch_seed.json \
  --batch-id "$E01_BATCH_ID" --stage P02 --attempt-id "$E01_ATTEMPT_ID" \
  --mode "$E01_ATTEMPT_MODE" --dispatch-generation "$E01_DISPATCH_GENERATION" \
  --accepted-head "$E01_ACCEPTED_HEAD" --working-base "$E01_BASE_SHA" \
  --controller-disposition "$E01_CONTROLLER_DISPOSITION" \
  --controller-disposition-sha256 "$E01_CONTROLLER_DISPOSITION_SHA256" \
  --plan "$E01_STAGE_PLAN" \
  --out "$E01_STAGE_DIR/attempt_identity.json"
PYTHONDONTWRITEBYTECODE=1 python -B evaluation/e01/bootstrap/write_p01_control.py verify-stage-journal \
  --attempt-identity "$E01_STAGE_DIR/attempt_identity.json" --strict --rehash-all
```

顺序是规范的一部分：显式 predecessor preflight 是 attempt 前唯一允许读取的 control metadata；它必须先重哈希 acceptance、其 validation/index/results、receipt、handoff，验证 path/hash/attempt/head 与派发值完全一致且 outcome 合法。任何 predecessor 漂移在 attempt 尚未创建时直接停止并由主控报告 `PAUSED_PROTOCOL`，不得为了“闭环”创建伪 blocked receipt。只有 preflight 成功后才调用 `init-stage-attempt`；该命令 containment-safe 创建 canonical parent，调用方不得提前 `mkdir`。随后重新哈希本节全部 artifact。P02 实现共同命令后必须对 bootstrap identity/dispatch/journal 做 byte-preserving validation，不能迁移或重写。

双 HEAD 规则固定：`E01_ACCEPTED_HEAD` 永远是 P01 accepted head；NEW 时 `E01_BASE_SHA=E01_ACCEPTED_HEAD=current HEAD`；NEW_AFTER_DISPOSITION 时 `E01_BASE_SHA=current HEAD=closed P02 receipt.head_sha`，accepted head 不变；RESUME_OPEN 时 base 是 current HEAD，必须由同 attempt 的连续 dispatch/journal 验证为 attempt origin 的 descendant。所有 P02 git scope/diff 从 `E01_ACCEPTED_HEAD` 计算，不能从恢复基点截断。

preflight 通过且 attempt identity 已 durable 后，artifact/authority 漂移为 `BLOCKED_AUTHORITY`；写入或执行权限不足为 `BLOCKED_PERMISSION`；计划存在多种会改变实验语义的解释为 `BLOCKED_PLAN_AMBIGUITY`；扫描 `accepted/`、`stages/`、latest symlink、mtime 或最大 attempt 号来补值属于 `ABORTED_PROTOCOL`。主控分别映射为 `PAUSED_AUTHORITY`、`PAUSED_PERMISSION`、`PAUSED_PLAN_AMBIGUITY`、`PAUSED_PROTOCOL`。

### 2.1 P02 共同 CLI 建成前的 blocked/aborted 闭环

attempt identity 已建立后若在共同 CLI 可用前合法阻塞，P02 必须用 P01 已验收 bootstrap 完成闭环，不能手写 JSON，也不能留下一个既非 open-resumable 又无 receipt 的半关闭目录：

```bash
E01_PRIOR_RECEIPT_INDEX="$E01_STAGE_DIR/prior_accepted_receipts.json"
: "${E01_BLOCK_EVIDENCE_REF:?canonical repo-relative bootstrap test/journal evidence path}"
: "${E01_EXECUTOR_AGENT_ID:?actual P02 executor agent id}"
: "${E01_EXECUTOR_OUTCOME:?one blocked or aborted executor outcome}"
: "${E01_BLOCK_CODE:?closed bootstrap block code}"
: "${E01_TERMINAL_SEQUENCE:?next six-digit journal sequence}"
python -B evaluation/e01/bootstrap/write_p01_control.py materialize-prior-index \
  --batch-id "$E01_BATCH_ID" --stage P02 --attempt-id "$E01_ATTEMPT_ID" \
  --acceptance "$E01_PREV_ACCEPTANCE" --acceptance-sha256 "$E01_PREV_ACCEPTANCE_SHA256" \
  --receipt "$E01_PREV_RECEIPT" --receipt-sha256 "$E01_PREV_RECEIPT_SHA256" \
  --handoff "$E01_PREV_HANDOFF" --handoff-sha256 "$E01_PREV_HANDOFF_SHA256" \
  --predecessor-attempt-id "$E01_PREV_ATTEMPT_ID" \
  --out "$E01_PRIOR_RECEIPT_INDEX"
python -B evaluation/e01/bootstrap/write_p01_control.py build-artifact-index \
  --attempt-identity "$E01_STAGE_DIR/attempt_identity.json" \
  --artifact-spec "block_evidence|$E01_BLOCK_EVIDENCE_REF|null|INTERNAL|application/json" \
  --out "$E01_STAGE_DIR/artifact_index.json"
python -B evaluation/e01/bootstrap/write_p01_control.py build-receipt-input \
  --attempt-identity "$E01_STAGE_DIR/attempt_identity.json" \
  --executor-agent-id "$E01_EXECUTOR_AGENT_ID" \
  --executor-outcome "$E01_EXECUTOR_OUTCOME" \
  --invariant plan_hashes_unchanged=true --invariant branch_unchanged=true \
  --invariant worktree_unchanged=true --invariant protected_hashes_unchanged=true \
  --invariant stage_scope_respected=true --invariant next_stage_started=false \
  --output-artifact-id block_evidence --next-stage NONE \
  --block-code "$E01_BLOCK_CODE" --block-evidence-ref "$E01_BLOCK_EVIDENCE_REF" \
  --out "$E01_STAGE_DIR/receipt_write_input.json"
python -B evaluation/e01/bootstrap/write_p01_control.py build-journal-payload \
  --attempt-identity "$E01_STAGE_DIR/attempt_identity.json" \
  --event-type TERMINAL_PREPARED \
  --evidence-ref "artifact_index=$E01_STAGE_DIR/artifact_index.json" \
  --evidence-ref "receipt_input=$E01_STAGE_DIR/receipt_write_input.json" \
  --evidence-ref "prior_index=$E01_PRIOR_RECEIPT_INDEX" \
  --out "$E01_STAGE_DIR/journal/payloads/terminal_prepared.json"
python -B evaluation/e01/bootstrap/write_p01_control.py append-stage-journal \
  --attempt-identity "$E01_STAGE_DIR/attempt_identity.json" \
  --sequence "$E01_TERMINAL_SEQUENCE" --event-type TERMINAL_PREPARED \
  --payload "$E01_STAGE_DIR/journal/payloads/terminal_prepared.json" \
  --out "$E01_STAGE_DIR/journal/events/$E01_TERMINAL_SEQUENCE.json"
python -B evaluation/e01/bootstrap/write_p01_control.py write-handoff \
  --stage P02 --batch-id "$E01_BATCH_ID" --attempt-id "$E01_ATTEMPT_ID" \
  --artifact-index "$E01_STAGE_DIR/artifact_index.json" \
  --out "$E01_STAGE_DIR/handoff_manifest.json"
python -B evaluation/e01/bootstrap/write_p01_control.py write-receipt \
  --stage P02 --batch-id "$E01_BATCH_ID" --attempt-id "$E01_ATTEMPT_ID" \
  --plan "$E01_STAGE_PLAN" --accepted-head "$E01_ACCEPTED_HEAD" \
  --receipt-input "$E01_STAGE_DIR/receipt_write_input.json" \
  --handoff "$E01_STAGE_DIR/handoff_manifest.json" \
  --prior-receipt-index "$E01_PRIOR_RECEIPT_INDEX" \
  --out "$E01_STAGE_DIR/receipt.json"
```

这里 `E01_EXECUTOR_OUTCOME` 只能是一个 `BLOCKED_*` 或 `ABORTED_PROTOCOL`，因此 JSON 的 `next_stage_suggested` 必须为 null。若只是 Agent turn 中断且工作可恢复，保持 open attempt 并使用 `RESUME_OPEN`，不得假造 block receipt。若失败发生在 attempt 前 predecessor preflight，本节禁止运行。

## 3. 本阶段要解决的问题

旧式“一个状态字段包办所有情况”会把能力缺失、无样本、历史证据未采集和程序失败混为一谈。本阶段要冻结：

1. 每个测评 handler 的名字、测量对象、build stage、execution stage、允许 arm/subtype/stratum、允许终态和预期能力；
2. operand state、handler item result 与 metric result 的三层分离 schema；
3. numerator/denominator/value 字段 schema、unknown、coverage、publishable 和聚合层级；具体公式与阈值由 P03--P06 冻结；
4. stage receipt、handoff、run journal 和 artifact index；
5. 主控能够独立重跑的只读 verifier；
6. 后续工具的复用、包装、全新实现和 probe-only 决策。

## 4. 既有工具策略

| 对象 | 决策 | 理由 |
| --- | --- | --- |
| BabelDOC 产品代码 | `REUSE_UNCHANGED`，仅由 P08/P09 调用 | 它是受测系统，不能成为 evaluator 的可修改依赖 |
| `babeldoc.main.cli()` | `REUSE_UNCHANGED` | 保持真实运行路径，不 fork 翻译器；wrapper 属于新的 launcher，不改变该依赖策略 |
| `Glossary.from_csv()` | `REUSE_UNCHANGED` | 以实际上游 loader 验证 glossary |
| `translate_tracking.json` | `READ_ONLY_REFERENCE` | 消费真实产物；consumer 是 `NEW_IMPLEMENTATION`，producer 不改 |
| 顶层 `tools/eval_report.py` 或功能项目 evaluator | `DO_NOT_FORK` | 官方上游没有稳定的该接口；整套工具绑定新增功能和旧路径 |
| PDF/JSON/对齐第三方库 | `PINNED_DEPENDENCY` | 精确版本写入 evaluation 自己的 lock；不依赖 root 环境漂移 |
| PDF 数学指标 | `NEW_IMPLEMENTATION` | 公式由 P03 冻结，并用 golden fixture 独立复核 |
| LTCR、seam、自定义 GPT-4o 自动 MQM、proxy、capability、report | `NEW_IMPLEMENTATION` | 当前上游无满足本合同的工具；相应公式/rubric 由 P04--P06 冻结 |
| ArticleIR、Repair、两遍式 HITL | `PROBE_ONLY` | 上游没有 operand，禁止移植功能以制造可评分结果 |

本阶段把上述决策写入 `contracts/tool_strategy.v1.json`。它是按 `object_id` 唯一的 immutable object registry；`tool_strategy` 的唯一合法枚举是 `REUSE_UNCHANGED`、`NEW_IMPLEMENTATION`、`PINNED_DEPENDENCY`、`PROBE_ONLY`、`READ_ONLY_REFERENCE`、`DO_NOT_FORK`。一个对象只能取一个值，禁止 `DO_NOT_FORK/READ_ONLY_REFERENCE` 这种组合值。任何后续 Agent 都无权改成“择优复用”。

运行/构建记录另有独立字段 `stage_action`，封闭枚举为 `CREATE_IMPLEMENTATION`、`CALL_UNCHANGED`、`CONSUME_READ_ONLY`、`RUN_PROBE`、`VALIDATE_FROZEN_IMPLEMENTATION`、`EXECUTE_FROZEN_IMPLEMENTATION`、`AGGREGATE_EXISTING_RESULTS`。同一对象在 P04 可能是 `CREATE_IMPLEMENTATION`，在 P12 是 `EXECUTE_FROZEN_IMPLEMENTATION`，但两处都引用同一个 immutable `object_id/tool_strategy=NEW_IMPLEMENTATION`；不得把后续复用动作写成新的 `REUSE_UNCHANGED` strategy。每个 stage action 行固定含 `stage_id,object_id,stage_action,evidence_refs[]`，不能覆写或复制 object registry 字段。

metric registry 的 object routing 也固定：P03/P04/P05 的 build rows 分别引用 `e01.pdf_metric_core`、`e01.continuity_terminology_core`、`e01.automated_mqm_evaluator`，均为 `NEW_IMPLEMENTATION`；P06 的 proxy/report/pathology rows引用相应 `e01.proxy_review_harness` 或 `e01.report_capability_core`，均为 `NEW_IMPLEMENTATION`。CAP rows 的 primary `tool_object_id` 是被探测的 `upstream_capability.<metric_id>` 且 strategy=`PROBE_ONLY`，另在 `supporting_tool_object_ids[]` 引用 `e01.capability_probe_harness/NEW_IMPLEMENTATION`；不能因为 harness 是新写的就把被测上游 capability 改为 NEW，也不能因为运行阶段执行 frozen harness 就把 harness 改为 REUSE_UNCHANGED。

## 5. 状态模型

每个 metric row 必须同时有三组独立字段：

```text
execution_status:
  SUCCESS
  UNSUPPORTED
  NOT_APPLICABLE
  NOT_EVALUABLE
  FAILED

measurement_method:
  DETERMINISTIC
  AUTOMATED_LLM_JUDGE
  AGENT_PROXY
  CAPABILITY_PROBE

claim_scope:
  UPSTREAM_ABSOLUTE
  DIAGNOSTIC
  NONE
```

固定 reason codes：

| 场景 | status | reason_code |
| --- | --- | --- |
| 上游没有对应机制 | `UNSUPPORTED` | `CAPABILITY_ABSENT` |
| 语料没有该类 case | `NOT_APPLICABLE` | `NO_CASE` |
| 公式无有效分母，例如 `k<2` | `NOT_APPLICABLE` | `NO_DENOMINATOR` |
| 配置主动没有触发竞争机制 | `NOT_APPLICABLE` | `NOT_EXERCISED` |
| 历史运行没有采集 sidecar | `NOT_EVALUABLE` | `HISTORICAL_EVIDENCE_NOT_CAPTURED` |
| 两臂配置不可比 | `NOT_EVALUABLE` | `NONCOMPARABLE_ARMS` |
| 没有正式比较所需的处理臂 | `NOT_EVALUABLE` | `NO_VALID_TREATMENT` |
| 输出存在但无法可靠映射 | `NOT_EVALUABLE` | `OPERAND_MAPPING_UNRESOLVED` |
| 新臂成功后 evaluator 协议要求的证据丢失 | `FAILED` | `REQUIRED_EVIDENCE_MISSING` |
| 翻译臂未产出可用 target | `NOT_EVALUABLE` | `ARM_OUTPUT_UNAVAILABLE` |
| evaluator 自身异常 | `FAILED` | `EVALUATOR_RUNTIME_ERROR` |
| reviewer 结果无效 | `FAILED` | `REVIEW_FAILED` |
| receipt/handoff/ledger 协议破坏 | `FAILED` | `PROTOCOL_VALIDATION_FAILED` |

`reason_code=NONE` 只允许与 `SUCCESS` 同时出现。其余 status/reason 组合不是从上表自由选择；第 7.8 节为每个 metric ID 指定一个封闭 status profile，registry 必须展开 profile 的精确 pair，runtime 发现未列 pair 即协议失败。`measurement_method` 也不是 Agent 自选：第 7.8 节给出每个 ID 的唯一方法。`CAPABILITY_PROBE` 可产出 `UNSUPPORTED`；以已有 Agent 结果计算 agreement 的 handler 使用 `DETERMINISTIC`，不因输入来自代理而标 `AGENT_PROXY`。

`diagnostic.pathological_failure_catalog` 的 `reason_code` stratum 不是上表 status reason 的自由并集，而是以下恰好九个封闭值：

```text
hard_failure
metric_extreme_low
metric_extreme_high
operand_unknown
expected_non_success
unexpected_non_success
review_disagreement
external_block
protocol_failure
```

P06 只能为这九个 stratum 冻结判定规则，不能增加、改名或把 status reason 原样当作 stratum；P15/P16 遇到未知 taxonomy 值必须协议失败。最终 quality gate 发生在 P15 catalog seal之后，只能由P16写入独立非metric `quality_gate_failures[]` 报告字段，不能追加或改写P15 terminal row。

每行还必须有：

```text
eligible_count
scored_count
unknown_count
coverage = scored_count / eligible_count
numerator / denominator / value
publishable
evidence_refs[]
contract_hash
handler_version
expected_predicate_id
expected_predicate_inputs_sha256
```

每个 terminal metric row 的唯一键固定为：

```text
metric_row_key = metric_id × arm_id × subtype_id × stratum_type × stratum_value
```

`arm_id` 只能取 `historical`、`new`、`cross_arm`、`upstream_capability`；`subtype_id` 为 registry 明示的封闭枚举，未再细分时必须写字面量 `all`，不能为 null。`stratum_type` 只能取 `document`、`direction`、`overall`、`page_label`、`decision_branch`、`reason_code`；缺陷类别只能进入 `subtype_id`，不存在 `defect_class` stratum，禁止形成 taxonomy×taxonomy 的 10×10 笛卡尔积。`stratum_value` 必须符合相应 frozen universe，`overall` 时固定为 `all`。`contract_hash` 是每行必填 provenance，但不参与 logical key；一个 batch 只能接受 P06 bundle 锁定的唯一 contract hash，旧 hash 行必须拒绝而不是并存。每一臂独立写 status，因此 historical 成功而 new 整臂缺失时，前者可为 `SUCCESS`、后者为 `NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE`，不能合成一行。

`SUCCESS` 只表示该方法按合同运行。自动 MQM 必须同时是 `AUTOMATED_LLM_JUDGE`，不能标成 deterministic/exact；Agent 代理结果必须带 `AGENT_PROXY`，不能标成人工真值。测到缺陷、低分、不遵从或未过预注册质量阈值不是执行失败：另写 `quality_outcome=PASS|FAIL|NOT_JUDGED`、`quality_reason_codes[]`，metric 仍可为 `SUCCESS`。`FAILED` 只用于 evaluator、reviewer 或控制协议未能按合同完成。

## 6. Operand state 与 handler item result 两层合同

不能让多个 handler 各自重复声明“同一页缺失”并产生相互矛盾的 item outcome。P02 必须冻结两个不同 schema 和两个不同 ledger：

### 6.1 `operand_state.v1`

operand 是被测实体能否被取得/定位的事实。唯一键为：

```text
operand_key = operand_universe_id × operand_arm_id × canonical_item_id
```

`operand_arm_id` 允许 `source,historical,new,upstream_capability,cross_arm`；它不同于 metric row 的 allowed arms。每个 key 只能由 universe registry 指定的 `terminal_state_producer_stage` 写一条 terminal row。状态封闭为：

```text
AVAILABLE
ARM_UNAVAILABLE
PAGE_MISSING
EXPECTED_TARGET_ITEM_MISSING
SOURCE_POINT_UNRESOLVED
MAPPING_UNRESOLVED
MULTIPLE_PLAUSIBLE
EXTRACTION_FAILED
NOT_ASSESSABLE
```

每行固定含 `schema_version,batch_id,operand_key,operand_universe_id,operand_arm_id,canonical_item_id,definition_owner_stage,terminal_state_producer_stage,operand_status,reason_code,evidence_refs[],producer_contract_hash`，拒绝未知字段。`EXPECTED_TARGET_ITEM_MISSING` 只允许 arm artifact 已通过 intake 且 source-only universe 证明具体 expected unit 应存在；`ARM_UNAVAILABLE` 只表示整臂不可用；`PAGE_MISSING` 只表示已存在可打开 PDF 内缺预期页。旧字面量 `OUTPUT_MISSING` 永远非法。

operand reason 不是 metric reason：合法配对恰为 `AVAILABLE/NONE`、`ARM_UNAVAILABLE/ARM_ARTIFACT_UNAVAILABLE`、`PAGE_MISSING/EXPECTED_PAGE_ABSENT`、`EXPECTED_TARGET_ITEM_MISSING/EXPECTED_UNIT_ABSENT`、`SOURCE_POINT_UNRESOLVED/SOURCE_ANCHOR_UNRESOLVED`、`MAPPING_UNRESOLVED/TARGET_MAPPING_UNRESOLVED`、`MULTIPLE_PLAUSIBLE/MULTIPLE_CANDIDATES`、`EXTRACTION_FAILED/EXTRACTION_ERROR`、`NOT_ASSESSABLE/NOT_ASSESSABLE_BY_CONTRACT`。handler/metric 将 operand facts按 expected predicate映射为自己的 status/reason，不能原样复制 reason 字符串。

### 6.2 `handler_item_result.v1`

handler item 是某个指标如何处理一个已冻结 operand，不再拥有 operand 状态。唯一键为：

```text
handler_item_key = metric_id × operand_universe_id × operand_key × subtype_id
```

这保证同一 item 可被多个 metric 合法消费，却不能在同一 metric/subtype 下重复。字段固定含 `schema_version,batch_id,handler_item_key,metric_id,operand_universe_id,operand_key,operand_state_path,operand_state_sha256,subtype_id,execution_stage,item_outcome,score_fields,automated_judge_provenance,quality_outcome,quality_reason_codes,evidence_refs[],contract_hash,handler_version`；非 automated-judge handler 的 `automated_judge_provenance` 必须为 JSON null。`item_outcome` 只允许：

```text
SCORED
SCORED_FROM_OPERAND_STATE
NO_DEFECT
NOT_SCORED_OPERAND_STATE
OMITTED_BY_CONTRACT
REVIEW_FAILED
RUNTIME_FAILED
```

operand 非 `AVAILABLE` 时默认 `NOT_SCORED_OPERAND_STATE`，并原样引用唯一 operand row；不得把 `PAGE_MISSING` 等复制进 handler item。只有 formula contract 预先声明某个 operand status 本身就是可确定评分事实时，才可用 `SCORED_FROM_OPERAND_STATE`，例如 completeness 把 `EXPECTED_TARGET_ITEM_MISSING` 计为确定失败；score_fields保存派生值而不复制状态。`ARM_UNAVAILABLE`、全局 mapping unresolved 或 extraction failed 永远不能这样评分。`OMITTED_BY_CONTRACT` 只能由冻结 predicate明示。`REVIEW_FAILED`/`RUNTIME_FAILED`使metric row FAILED。固定全集不得删除；聚合从operand universe得eligible，从handler items得scored/unknown并报告coverage。

### 6.3 Operand universe 的 owner/consumer/terminal producer

`operand_universe_registry.v1.json` 必须把下表逐行展开成机器对象；`consumers[]` 排序、无 wildcard。definition owner 只定义 canonical IDs，terminal producer 只写 operand state，consumer 只写 handler item或派生 view：

| operand_universe_id | definition owner | terminal state producer | consumers |
| --- | --- | --- | --- |
| `source_documents_v1` | P07 | P07 | P08,P10,P11,P12,P15 |
| `source_pages_v1` | P07 | P07 | P11,P14,P15 |
| `historical_target_documents_v1` | P10 | P10 | P11,P12,P13,P14,P16 |
| `new_target_documents_v1` | P10 | P10 | P11,P12,P13,P14,P16 |
| `target_pages_v1` | P10 | P10 | P11,P14 |
| `page_extraction_operands_v1` | P10 | P11 | P11 |
| `page_boundary_truth_v1` | P07 | P07 | P12 |
| `column_candidate_truth_v1` | P07 | P07 | P12 |
| `positive_source_seams_v1` | P07 | P07 | P12,P13,P14 |
| `arm_seam_operands_v1` | P10 | P12 | P12,P13,P14,P16 |
| `term_decision_rows_v1` | P07 | P07 | P12,P14,P15 |
| `source_term_occurrences_v1` | P07 | P07 | P12,P14 |
| `arm_term_occurrence_mappings_v1` | P10 | P12 | P12,P14 |
| `page_kind_decisions_v1` | P07 | P07 | P14,P15 |
| `drop_cap_decisions_v1` | P07 | P07 | P14,P15 |
| `source_fixed_assets_v1` | P07 | P07 | P11 |
| `source_formula_placeholders_v1` | P07 | P07 | P11 |
| `tracking_events_v1` | P10 | P10 | P12 |
| `automated_mqm_items_v1` | P10 | P13 | P13,P16 |
| `proxy_review_items_v1` | P10 | P14 | P14,P16 |
| `capability_probe_operands_v1` | P06 | P15 | P15 |
| `cross_arm_pairs_v1` | P10 | P16 | P16 |
| `evaluation_terminal_records_v1` | P02 | P15 | P15,P16 |

任何 universe 只能有一个 definition owner 和一个 terminal producer；P02 verifier 必须检查所有 registry handler 的 `operand_universe_ids[]` 至少一项且其 execution stage 在对应 consumers 中。若一个 handler 需要多个 operand，registry 显式列出主 universe 与 `supporting_operand_universe_ids[]`，仍不能拼一个新的匿名 universe。

registry 的 universe 路由必须按以下规则逐 metric 展开为 literal IDs：所有 CAP/Repair/HITL/ablation handler 以 `capability_probe_operands_v1` 为主；`decision.source_reference_validity` 以 `term_decision_rows_v1` 为主并支持 `page_kind_decisions_v1,drop_cap_decisions_v1`；page-kind/drop-cap 可见结果及其 agreement 分别以对应 decision universe 为主、支持 `proxy_review_items_v1`；seam source/capture/completeness 分别以 `positive_source_seams_v1`、`page_boundary_truth_v1`（支持 column truth/tracking）、`arm_seam_operands_v1` 为主；四个 MQM 与 MQM agreement 以 `arm_seam_operands_v1` 为主，分别支持 automated/proxy review items；LTCR、alignment、prompt/raw/final glossary compliance 以 `arm_term_occurrence_mappings_v1` 为主并支持 `source_term_occurrences_v1`，`glossary.import_occurrence_delivery` 只以 `source_term_occurrences_v1` 为主，glossary row delivery 以 `term_decision_rows_v1` 为主；PDF deterministic page/layout/text/defect handler 以 `page_extraction_operands_v1` 为主并按需支持 target/source pages、fixed assets或formula placeholders，视觉 proxy handler以`proxy_review_items_v1`为主并支持target pages；page count以target documents为主并支持source documents；source-to-translation/prompt/raw handler支持`tracking_events_v1`；mid-unit与official-editorial以`proxy_review_items_v1`为主；historical/new comparison与automated-vs-proxy agreement以`cross_arm_pairs_v1`为主；pathology以`evaluation_terminal_records_v1`为主。historical/new两个target-document universe在同一handler中通过arm predicate分别选择，不能union成无arm第三universe。

alias/view 不能创建新 operand identity。`operand_view_registry.v1.json` 的每行只能含 `view_id,base_universe_id,selection_predicate_id,projection_fields[],consumer_stages[]`；view 的 item 必须保留 base `operand_key` 和 state hash，禁止复制 row、换 owner、换 terminal producer或用 blind token作 canonical key。document/direction/page-label/decision-branch 都是 view/aggregation predicate，不是新的 operand universe。

25 个正接缝的跨臂配对必须使用 arm-neutral key：

```text
arm_neutral_seam_pair_key = lowercase_hex(
  SHA256(LP("e01-arm-neutral-seam-pair-v1", canonical_source_seam_id))
)
arm_seam_operand_key = lowercase_hex(
  SHA256(LP("e01-arm-seam-operand-v1", arm_neutral_seam_pair_key, operand_arm_id))
)
```

`LP` 是 P02 固定的 UTF-8 length-prefix 编码。neutral key 的输入严禁含 arm、输出文件名、匿名 packet ID 或 target text；historical/new 两个 operand 以同一 neutral key配对，arm-specific key 才含 arm。blind token 只是 P10/P13/P14 的 view alias，解盲后必须回到这两个 canonical key。

### 6.4 Reviewer spawn 与可恢复 generation

P07/P14/P15 的 reviewer 调度必须写 `review_task_generation.v1`，唯一键为 `review_program_id × reviewer_role × shard_id × generation`；role 只允许 `a,b,c`，generation 从 `g0001` 连续。每个 generation 先 exclusive-create intent，随后恰调用一次协作 spawn 接口，再写一个 terminal spawn result。spawn result 状态封闭为：

```text
SPAWN_ACCEPTED
SPAWN_REJECTED_CONFIRMED_NO_AGENT
SPAWN_AMBIGUOUS
```

`SPAWN_REJECTED_CONFIRMED_NO_AGENT` 必须带 `rejection_code=CAPACITY_UNAVAILABLE|PERMISSION_DENIED|TOOL_UNAVAILABLE|INVALID_REQUEST|OTHER_CONFIRMED_REJECTION` 和原调用结果 hash，明确证明没有 reviewer 被创建；不能把异常或超时猜成拒绝。`SPAWN_AMBIGUOUS` 表示无法证明 Agent 是否创建，当前 reviewer task 与 stage 必须 `ABORTED_PROTOCOL`，禁止自动再 spawn。

被接受的 generation 后续状态只能单调经历 `RESPONSE_PENDING -> RESPONSE_RECEIVED -> RESPONSE_VALIDATED`，或终止为 `RESPONSE_SCHEMA_REJECTED`、`RESPONSE_TASK_FAILED`。只有 `SPAWN_REJECTED_CONFIRMED_NO_AGENT`、`RESPONSE_SCHEMA_REJECTED` 或 `RESPONSE_TASK_FAILED` 才允许按相应阶段预冻结 retry 上限创建下一连续 generation；新 generation 必须引用前 generation terminal record path/hash和固定不变的 packet/prompt/rubric hashes。`RESPONSE_PENDING` 可由同一 task ID 恢复等待，不能生成下一 generation。A/B 各自锁定前不能创建 C；C 的 packet 只含 A/B 的结构化分歧。每个 response 必须保存真实 collaboration task/agent ID；本地自造 ID 或同一 Agent 冒充 A/B/C 为协议失败。

reviewer task terminal ledger 必须保留所有 generations，而不是只保留最后成功的一次。metric handler 只消费唯一 `RESPONSE_VALIDATED` generation；若达到上限仍无合法 response，handler item 为 `REVIEW_FAILED`，metric predicate 得 `FAILED/REVIEW_FAILED`。common verifier 必须覆盖 spawn 明确拒绝可恢复、pending 不重复 spawn、ambiguous 永不自动重试、packet hash 跨 generation 不变。

### 6.5 批次总体状态合同

共同 schema 还要冻结四个独立布尔状态及其 evidence：

- `attempt_complete=true`：固定 12 个 sample 均有 durable launch intent、`process_spawn_count` 恰好等于 1 和无歧义 terminal attempt state，且无重复启动。任一样本 `process_spawn_count=0`、`START_AMBIGUOUS`、未落终态或共享阻塞后未尝试都会使其为 false；“最多一次”只是不重复约束，不能据此把 0 次写成 complete。
- `run_valid=true`：`attempt_complete=true`，且 12/12 新 PDF 均通过身份、可打开性、页数和必需 sidecar 验收，无 output identity conflict。
- `evaluation_complete=true`：P07/P10 冻结的全部 item keys 和 metric row keys 恰好各有一个 terminal row；无缺行、重复行、未决 reviewer 或未决付费 evaluator item。terminal `FAILED` 仍可使“记账完成”为 true。
- `experiment_pass=true`：前三者均 true，evaluator/reviewer/protocol failure 为 0，意外 `UNSUPPORTED/NOT_APPLICABLE/NOT_EVALUABLE` 为 0，且产品与 protected data hash 不变。

另有必填 `completion_outcome`，封闭枚举为 `EXPERIMENT_PASS`、`COMPLETE_PARTIAL`、`BLOCKED_EXTERNAL`、`BLOCKED_AUTHORITY`、`BLOCKED_PERMISSION`、`BLOCKED_PLAN_AMBIGUITY`、`ABORTED_PROTOCOL`。它不覆盖上述四个布尔值，优先级固定为 protocol abort > plan ambiguity > permission block > authority block > external block > experiment pass > complete partial。若外部账户、quota、model access 或付费 judge 阻塞发生前已经有 `process_spawn_count>0` 或 `submitted_request_count>0`，P16 仍必须完整保存 launch/request ledger，并写 `completion_outcome=BLOCKED_EXTERNAL`；不得因已有付费动作而伪造 `attempt_complete`、`run_valid` 或改称 `COMPLETE_PARTIAL`。`PAUSED_NO_PROGRESS` 只是 controller 防空转标签，必须映射回上述一个底层 block，永远不是 executor outcome 或 completion outcome。

另设 `quality_gate_pass`，仅汇总预注册质量阈值。质量低不把 `experiment_pass` 改写为 false；它表明系统质量结果不达门槛，而不是实验协议失败。`COMPLETE_PARTIAL` 是 report state，不是上述布尔值的替代品。

## 7. 指标登记范围

`metric_registry.v1.json` 必须显式登记以下 81 个 handler。P02 现在就按第 7.8 节逐 ID 冻结 `description`、`operand_class`、`operand_universe_ids[]`、`supporting_operand_universe_ids[]`、`build_stage`、`execution_stage`、`allowed_arms[]`、`allowed_subtypes[]`、`allowed_strata[]`、`allowed_stratum_values_by_type{}`、逐 arm 的精确 status/reason whitelist、逐 arm 的有序 `expected_result_predicates[]`、唯一 `measurement_method`、`claim_scope`、immutable `tool_object_id/tool_strategy`、build `stage_action`、formula/threshold ref；任何字段都不留给 executor 选择。P03--P06 只能实现并冻结这些 ref 指向的内容和 hash，不能改 registry 值。

### 7.1 接缝与翻译质量

```text
seam.source_point_resolution_coverage
seam.upstream_capture_confusion
seam.output_completeness_failure_rate
mqm.automated_gpt4o_accuracy
mqm.automated_gpt4o_fluency
mqm.agent_proxy_accuracy
mqm.agent_proxy_fluency
comparison.formal_page_block_vs_article_seam
comparison.historical_vs_new_upstream_descriptive
agreement.mqm_agent_proxy
agreement.automated_gpt4o_vs_agent_proxy
```

### 7.2 LTCR 与人工术语

```text
ltcr.cross_page_deterministic
ltcr.cross_page_agent_proxy
ltcr.document_wide_secondary
alignment.agent_proxy_agreement
glossary.import_row_delivery
glossary.import_occurrence_delivery
glossary.prompt_delivery
glossary.raw_strict_compliance
glossary.raw_variant_compliance
glossary.final_pdf_strict_compliance
glossary.final_pdf_variant_compliance
agreement.term_compliance_agent_proxy
```

### 7.3 PDF 版面与硬守恒

```text
layout.overlap
layout.alignment
layout.fixed_image_iou
layout.page_furniture_iou
layout.article_region_envelope_iou
layout.primary_grid_preservation
layout.mid_unit_column_break_rate
layout.mid_unit_page_break_rate
conservation.page_count
conservation.page_dimensions
conservation.fixed_asset_presence
conservation.fixed_asset_position
conservation.source_to_translation
conservation.translation_to_render
conservation.article_attribution
conservation.continuity_chain_text
conservation.backfill_interval_no_gap_overlap
conservation.formula_placeholder
conservation.reading_order
conservation.untouched_after_repair
text_layer.searchable
text_layer.selectable
```

### 7.4 可见缺陷与代理视觉

```text
defects.final_deterministic_census
defects.final_agent_proxy_census
agreement.visual_agent_proxy
```

缺陷 census 的封闭子类：未译残留、异常碎片聚集、text-image overlap、text-text collision、正文/标题越界、异常空白、broken glyph、可见缺失、可见重复、阅读顺序/栏连续性。

### 7.5 Repair、审计与复现能力

```text
repair.pre_post_reduction
repair.closed_action_schema
repair.parameter_bounds
repair.executor_revalidation
repair.invariant_protection
repair.detector_recheck
repair.round_acceptance
repair.audit_log
repair.rollback
repair.replay
repair.termination_bounds
repair.residual_issue_report
repair.agent_proxy_residual_acceptance
```

### 7.6 人工决定的引用、执行与可见结果

```text
decision.source_reference_validity
hitl.formal_two_stage_term_delivery
hitl.formal_term_priority
hitl.human_over_auto_term_priority
hitl.page_policy_delivery
hitl.page_policy_priority
decision.visible_page_kind_preservation
hitl.drop_cap_delivery
hitl.drop_cap_priority
decision.visible_drop_cap_preservation
decision.drop_cap_keep_zh_branch
decision.drop_cap_keep_en_branch
decision.drop_cap_flatten_branch
hitl.decision_persistence
agreement.page_kind_agent_proxy
agreement.drop_cap_agent_proxy
```

### 7.7 诊断、消融与失败分析

```text
diagnostic.official_editorial_comparison
diagnostic.pathological_failure_catalog
diagnostic.upstream_configuration_comparability
ablation.project_mechanism_arms
```

留一刊物相关 handler 不登记。BLEU、BlonDe、通用 1–5 分和早期 pilot 数字不登记。

### 7.8 每个 Handler 的完整权威登记

以下别名只用于缩短本计划表；`metric_registry.v1.json` 必须把它们展开成 literal arrays/objects，不能保存别名或 wildcard。

- arms：`HN=[historical,new]`，`N=[new]`，`C=[cross_arm]`，`U=[upstream_capability]`，`HNU=[historical,new,upstream_capability]`。
- subtype：`A=[all]`；`SC3=[page_boundary,column_candidate,pooled]`；`D10` 精确展开为 `untranslated_residual,fragment_cluster,text_image_overlap,text_text_collision,body_or_title_overflow,abnormal_whitespace,broken_glyph,visible_omission,visible_duplication,reading_or_column_discontinuity`；`PK11` 精确展开为 `advertisement,article_body,article_opener,editorial,front_cover,infographic,masthead,photo_spread,section_divider,sidebar_heavy,toc`。
- strata：`DDO=[document,direction,overall]`，`DDOP=[document,direction,overall,page_label]`，`DDOD3=[document,direction,overall,decision_branch{drop_cap_keep_zh,drop_cap_keep_en,drop_cap_flatten}]`，`DDOD_ZH=[document,direction,overall,decision_branch{drop_cap_keep_zh}]`，`DDOD_EN=[document,direction,overall,decision_branch{drop_cap_keep_en}]`，`DDOD_FLAT=[document,direction,overall,decision_branch{drop_cap_flatten}]`，`DDOR=[document,direction,overall,reason_code{hard_failure,metric_extreme_low,metric_extreme_high,operand_unknown,expected_non_success,unexpected_non_success,review_disagreement,external_block,protocol_failure}]`，`O=[overall]`。`defect_class` 不是合法 stratum。每行必须展开 `allowed_strata[]` 和 `allowed_stratum_values_by_type{}`；只声明 type 不声明值非法。
- status profile 别名不是一个跨臂 pair 集，而是下面的精确 `arm_id -> [{execution_status,reason_code}]` 映射；registry 每行只展开自己 `allowed_arms[]` 对应的键，禁止 union 后让每臂任取：
  - `TGT.historical={SUCCESS/NONE,NOT_APPLICABLE/NO_CASE,NOT_APPLICABLE/NO_DENOMINATOR,NOT_EVALUABLE/HISTORICAL_EVIDENCE_NOT_CAPTURED,NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE,NOT_EVALUABLE/OPERAND_MAPPING_UNRESOLVED,FAILED/EVALUATOR_RUNTIME_ERROR,FAILED/PROTOCOL_VALIDATION_FAILED}`；`TGT.new={SUCCESS/NONE,NOT_APPLICABLE/NO_CASE,NOT_APPLICABLE/NO_DENOMINATOR,NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE,NOT_EVALUABLE/OPERAND_MAPPING_UNRESOLVED,FAILED/REQUIRED_EVIDENCE_MISSING,FAILED/EVALUATOR_RUNTIME_ERROR,FAILED/PROTOCOL_VALIDATION_FAILED}`。
  - `SEAM_CAPTURE.historical={SUCCESS/NONE,UNSUPPORTED/CAPABILITY_ABSENT,NOT_APPLICABLE/NO_CASE,NOT_APPLICABLE/NO_DENOMINATOR,NOT_EVALUABLE/HISTORICAL_EVIDENCE_NOT_CAPTURED,NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE,NOT_EVALUABLE/OPERAND_MAPPING_UNRESOLVED,FAILED/EVALUATOR_RUNTIME_ERROR,FAILED/PROTOCOL_VALIDATION_FAILED}`；`SEAM_CAPTURE.new={SUCCESS/NONE,UNSUPPORTED/CAPABILITY_ABSENT,NOT_APPLICABLE/NO_CASE,NOT_APPLICABLE/NO_DENOMINATOR,NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE,NOT_EVALUABLE/OPERAND_MAPPING_UNRESOLVED,FAILED/REQUIRED_EVIDENCE_MISSING,FAILED/EVALUATOR_RUNTIME_ERROR,FAILED/PROTOCOL_VALIDATION_FAILED}`。该 profile 只供 `seam.upstream_capture_confusion`，因为 tracking producer 在任一实际运行配置中都可能经双证据 probe 证明无 capture operand；不得把 unsupported 扩散给其他 target metric。
  - `LLM.historical={SUCCESS/NONE,NOT_APPLICABLE/NO_CASE,NOT_APPLICABLE/NO_DENOMINATOR,NOT_EVALUABLE/HISTORICAL_EVIDENCE_NOT_CAPTURED,NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE,NOT_EVALUABLE/OPERAND_MAPPING_UNRESOLVED,FAILED/EVALUATOR_RUNTIME_ERROR,FAILED/PROTOCOL_VALIDATION_FAILED}`；`LLM.new={SUCCESS/NONE,NOT_APPLICABLE/NO_CASE,NOT_APPLICABLE/NO_DENOMINATOR,NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE,NOT_EVALUABLE/OPERAND_MAPPING_UNRESOLVED,FAILED/REQUIRED_EVIDENCE_MISSING,FAILED/EVALUATOR_RUNTIME_ERROR,FAILED/PROTOCOL_VALIDATION_FAILED}`。
  - `PROXY.historical={SUCCESS/NONE,NOT_APPLICABLE/NO_CASE,NOT_APPLICABLE/NO_DENOMINATOR,NOT_EVALUABLE/HISTORICAL_EVIDENCE_NOT_CAPTURED,NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE,NOT_EVALUABLE/OPERAND_MAPPING_UNRESOLVED,FAILED/REVIEW_FAILED,FAILED/PROTOCOL_VALIDATION_FAILED}`；`PROXY.new={SUCCESS/NONE,NOT_APPLICABLE/NO_CASE,NOT_APPLICABLE/NO_DENOMINATOR,NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE,NOT_EVALUABLE/OPERAND_MAPPING_UNRESOLVED,FAILED/REQUIRED_EVIDENCE_MISSING,FAILED/REVIEW_FAILED,FAILED/PROTOCOL_VALIDATION_FAILED}`。
  - `AGREE.historical={SUCCESS/NONE,NOT_APPLICABLE/NO_CASE,NOT_APPLICABLE/NO_DENOMINATOR,NOT_EVALUABLE/HISTORICAL_EVIDENCE_NOT_CAPTURED,NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE,NOT_EVALUABLE/OPERAND_MAPPING_UNRESOLVED,FAILED/REVIEW_FAILED,FAILED/PROTOCOL_VALIDATION_FAILED}`；`AGREE.new={SUCCESS/NONE,NOT_APPLICABLE/NO_CASE,NOT_APPLICABLE/NO_DENOMINATOR,NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE,NOT_EVALUABLE/OPERAND_MAPPING_UNRESOLVED,FAILED/REQUIRED_EVIDENCE_MISSING,FAILED/REVIEW_FAILED,FAILED/PROTOCOL_VALIDATION_FAILED}`。agreement handler 的 method 仍固定为 deterministic。
  - `CROSS.cross_arm={SUCCESS/NONE,NOT_EVALUABLE/NONCOMPARABLE_ARMS,NOT_EVALUABLE/NO_VALID_TREATMENT,NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE,FAILED/EVALUATOR_RUNTIME_ERROR,FAILED/PROTOCOL_VALIDATION_FAILED}`；`CROSS_AGREE.cross_arm={SUCCESS/NONE,NOT_APPLICABLE/NO_DENOMINATOR,NOT_EVALUABLE/NONCOMPARABLE_ARMS,NOT_EVALUABLE/NO_VALID_TREATMENT,NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE,FAILED/REVIEW_FAILED,FAILED/EVALUATOR_RUNTIME_ERROR,FAILED/PROTOCOL_VALIDATION_FAILED}`。`NO_DENOMINATOR` 只表示已存在合法paired treatment但可评分pair少于3或rank方差为0；不得改写成`NO_VALID_TREATMENT`。
  - `CAP.upstream_capability={UNSUPPORTED/CAPABILITY_ABSENT,FAILED/EVALUATOR_RUNTIME_ERROR,FAILED/PROTOCOL_VALIDATION_FAILED}`。
  - `SOURCE.upstream_capability={SUCCESS/NONE,NOT_APPLICABLE/NO_CASE,NOT_EVALUABLE/OPERAND_MAPPING_UNRESOLVED,FAILED/REQUIRED_EVIDENCE_MISSING,FAILED/EVALUATOR_RUNTIME_ERROR,FAILED/PROTOCOL_VALIDATION_FAILED}`。
  - `PATH.historical={SUCCESS/NONE,NOT_APPLICABLE/NO_CASE,NOT_EVALUABLE/HISTORICAL_EVIDENCE_NOT_CAPTURED,NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE,FAILED/EVALUATOR_RUNTIME_ERROR,FAILED/REVIEW_FAILED,FAILED/PROTOCOL_VALIDATION_FAILED}`；`PATH.new={SUCCESS/NONE,NOT_APPLICABLE/NO_CASE,NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE,FAILED/REQUIRED_EVIDENCE_MISSING,FAILED/EVALUATOR_RUNTIME_ERROR,FAILED/REVIEW_FAILED,FAILED/PROTOCOL_VALIDATION_FAILED}`；`PATH.upstream_capability={SUCCESS/NONE,NOT_APPLICABLE/NO_CASE,FAILED/REQUIRED_EVIDENCE_MISSING,FAILED/EVALUATOR_RUNTIME_ERROR,FAILED/REVIEW_FAILED,FAILED/PROTOCOL_VALIDATION_FAILED}`。

因此任何 new-only 行都不可能接受 `HISTORICAL_EVIDENCE_NOT_CAPTURED`，任何 historical 行都不可能接受 `REQUIRED_EVIDENCE_MISSING`。P02 fixture 必须逐一展开并验证 81 行 × 各自行允许臂，而不是只验证 profile 名存在。
- 每个 handler/arm 还必须把 profile 展开为机器可执行的有序 `expected_result_predicates[]`，不能只保存 allowed pair。每个 predicate 恰含 `priority`（从1连续）、`when_all[]`、`expected_execution_status`、`expected_reason_code`、`expected_measurement_method`、`expected_claim_scope`；method/scope 在 SUCCESS 与非成功行都逐字等于该 handler 唯一登记值，不能在 N/A 时改成 `NONE`。`when_all` 只允许以下布尔 atom，均由带 hash 的 operand/accounting 事实计算：
  - `protocol_invalid`
  - `evaluator_runtime_failed`
  - `review_failed`
  - `required_new_evidence_missing`
  - `arm_output_unavailable`
  - `historical_sidecar_required_and_absent`
  - `tracking_capability_absent`
  - `operand_mapping_unresolved`
  - `noncomparable_arms`
  - `valid_treatment_absent`
  - `eligible_count_zero`
  - `effective_group_count_lt_2`
  - `paired_count_lt_3_or_rank_variance_zero`
  - `automated_judge_contract_fields_invalid`
  - `otherwise`
- 优先级固定为 protocol invalid → method-specific runtime/review/judge-contract failure → capability absent → arm unavailable → required new evidence missing/historical sidecar absent → mapping unresolved → cross-arm comparability/treatment → no case → insufficient denominator → success。这样 tracking capability 确认不存在时不会先被“sidecar 缺失”遮盖；只有 capability 存在才判缺证据。每个 handler/arm 的最后一项必须是唯一 `otherwise -> SUCCESS/NONE`，但 CAP profile 例外：最后一项固定 `capability absent -> UNSUPPORTED/CAPABILITY_ABSENT`，不存在 SUCCESS。predicate 的 status/reason 必须属于同一行 whitelist。
- `seam.upstream_capture_confusion` 对每臂显式包含：`tracking_capability_absent -> UNSUPPORTED/CAPABILITY_ABSENT`；historical 的 tracking sidecar 缺失但 capability 存在时为 `NOT_EVALUABLE/HISTORICAL_EVIDENCE_NOT_CAPTURED`；new 在 capability 存在且要求的 tracking 缺失时为 `FAILED/REQUIRED_EVIDENCE_MISSING`。不能把“文件没找到”直接推断为 capability absent。
- tracking/raw evidence 依赖集合严格为 `seam.upstream_capture_confusion`、`glossary.prompt_delivery`、`glossary.raw_strict_compliance`、`glossary.raw_variant_compliance`、`conservation.source_to_translation`。这些行逐臂展开 historical-sidecar/new-required-evidence predicate；其他 handler 禁止仅因 tracking 文件缺失选择这两个 reason。seam capture 另有上项 capability predicate，其他四项不能把 tracking absent 写成 UNSUPPORTED，除非其独立 capability probe handler得出该机制缺失。
- N<2 集合严格为三个 `ltcr.*`、`agreement.mqm_agent_proxy`、`alignment.agent_proxy_agreement`、`agreement.term_compliance_agent_proxy`、`agreement.visual_agent_proxy`、`agreement.page_kind_agent_proxy`、`agreement.drop_cap_agent_proxy`；它们用 `effective_group_count_lt_2`。`agreement.automated_gpt4o_vs_agent_proxy` 单独用 `paired_count_lt_3_or_rank_variance_zero`。有 case 但未达最低数不能写 SUCCESS；不在此集合的 handler 禁止套用该 atom。
- `decision.source_reference_validity` 的 denominator 是当前 stratum 冻结的 107+53+4 decision records；零记录的 document/direction view 使用 `eligible_count_zero -> NOT_APPLICABLE/NO_CASE`，有记录但零个引用可解析仍是 `SUCCESS/NONE` 且 numerator=0、denominator>0，不得误写 NO_CASE 或 mapping unresolved。
- `seam.source_point_resolution_coverage` 的 overall denominator 固定25；逐点 `SOURCE_POINT_UNRESOLVED` 计为未解析并保留item evidence，不能触发整行 `OPERAND_MAPPING_UNRESOLVED`。该行在25项均已记账时为 `SUCCESS/NONE`，哪怕 numerator=0。一般 atom `operand_mapping_unresolved` 只在合同要求的全局 join/identity 无法建立、导致公式没有任何合法逐项判定时为true；部分 item unknown通过 coverage表达，不得把整行降级以隐藏分母。
- 两个 automated MQM handler 的每个 SCORED item 必须具备 `model_id=gpt-4o`、model snapshot/实际响应 model、prompt hash、rubric hash、request generation、request/response hashes、parse status、token/finish metadata（供应商未返回的可为显式 null）和 score/error spans；缺必填 provenance 触发 `automated_judge_contract_fields_invalid -> FAILED/EVALUATOR_RUNTIME_ERROR`。这组字段必须由 `handler_item_result` 的 `automated_judge_provenance` 严格对象承载，其他 method 禁止该对象。

P02 同时生成 `contracts/expected_result_predicate_matrix.v1.json`，它按 `metric_id,arm_id` 展开 81 个 handler 的所有 arm 行，逐行嵌入 method/scope/predicates 和 registry row hash。`verify-contracts` 必须证明 registry 与 matrix 双向 1:1、无 alias、无漏臂、predicate priority连续、所有 expected pair 合法。运行阶段只能以该 matrix 判 terminal status，不能现场选 allowed pair。
- method：`DET=DETERMINISTIC`，`LLMJ=AUTOMATED_LLM_JUDGE`，`AP=AGENT_PROXY`，`CP=CAPABILITY_PROBE`。claim：`ABS=UPSTREAM_ABSOLUTE`，`DIA=DIAGNOSTIC`，`NON=NONE`。strategy：`NEW=NEW_IMPLEMENTATION`，`PROBE=PROBE_ONLY`。

每行的 `formula_contract_ref` 和 `threshold_contract_ref` 也已完全确定：分别是 `evaluation/e01/contracts/build/<B>/<metric_id>.formula.json` 与 `evaluation/e01/contracts/build/<B>/<metric_id>.threshold.json`，其中 `<B>` 和 `<metric_id>` 必须逐字取同一行值；不能改目录、文件名、扩展名或共用别的 ID 的 ref。以下是 81 行 normative mapping：

| metric_id | description | operand_class | B/R | arms | subtype | strata | profile | method | claim | strategy |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `seam.source_point_resolution_coverage` | 25个人工正接缝能否在source中唯一还原member refs、完整语义单元、上下文与页/栏anchors；不测target mapping | frozen source seam points + source PDF | P04/P12 | U | A | O | SOURCE | DET | DIA | NEW |
| `seam.upstream_capture_confusion` | 分别计算 73 个页界真值（9 正/64 负）与 24 个限定栏候选真值（16 正/8 负）的混淆矩阵，并以 25 正/72 负给出 pooled 次级矩阵 | page-boundary truths + scoped column-candidate truths + tracking events | P04/P12 | HN | SC3 | DDO | SEAM_CAPTURE | DET | ABS | NEW |
| `seam.output_completeness_failure_rate` | 50 个固定 arm-seam 是否缺失预期 target 单元 | frozen arm-seam universe + target | P04/P12 | HN | A | DDO | TGT | DET | ABS | NEW |
| `mqm.automated_gpt4o_accuracy` | 固定接缝译文的自动 accuracy 加权错误分 | blinded seam source/target pair | P05/P13 | HN | A | DDO | LLM | LLMJ | ABS | NEW |
| `mqm.automated_gpt4o_fluency` | 固定接缝译文的自动 fluency 加权错误分 | blinded seam target text | P05/P13 | HN | A | DDO | LLM | LLMJ | ABS | NEW |
| `mqm.agent_proxy_accuracy` | 独立代理对固定接缝 accuracy 的 MQM 分 | blinded seam source/target pair | P06/P14 | HN | A | DDO | PROXY | AP | ABS | NEW |
| `mqm.agent_proxy_fluency` | 独立代理对固定接缝 fluency 的 MQM 分 | blinded seam target text | P06/P14 | HN | A | DDO | PROXY | AP | ABS | NEW |
| `comparison.formal_page_block_vs_article_seam` | 是否存在正式 page-block 与 article 处理臂可比较接缝 | upstream feature/config/schema evidence | P06/P15 | U | A | O | CAP | CP | NON | PROBE |
| `comparison.historical_vs_new_upstream_descriptive` | 可比时描述两次纯上游运行的指标差，不作因果归因 | frozen historical/new terminal rows | P06/P16 | C | A | DDO | CROSS | DET | DIA | NEW |
| `agreement.mqm_agent_proxy` | MQM 代理 A/B 及裁决后的协议一致性 | locked proxy MQM judgments | P06/P14 | HN | A | DDO | AGREE | DET | DIA | NEW |
| `agreement.automated_gpt4o_vs_agent_proxy` | 自动 MQM 与代理 MQM 的一致性 | locked automated/proxy MQM rows | P06/P16 | C | A | DDO | CROSS_AGREE | DET | DIA | NEW |
| `ltcr.cross_page_deterministic` | 同一术语跨页出现的严格归一译法一致率 | cross-page aligned term occurrences | P04/P12 | HN | A | DDO | TGT | DET | ABS | NEW |
| `ltcr.cross_page_agent_proxy` | 自动对齐不唯一时代理判断的跨页一致率 | ambiguous cross-page term packet | P04/P14 | HN | A | DDO | PROXY | AP | ABS | NEW |
| `ltcr.document_wide_secondary` | 同文档全出现位置的次级术语一致率 | all aligned term occurrences in document | P04/P12 | HN | A | DDO | TGT | DET | ABS | NEW |
| `alignment.agent_proxy_agreement` | 术语对齐代理 A/B/C 的一致性 | locked term alignment judgments | P04/P14 | HN | A | DDO | AGREE | DET | DIA | NEW |
| `glossary.import_row_delivery` | 107 行人工术语是否被上游 loader 接受 | frozen glossary rows + loader evidence | P04/P12 | N | A | DDO | TGT | DET | ABS | NEW |
| `glossary.import_occurrence_delivery` | 每个 source occurrence 是否对应已导入词条 | source term census + imported rows | P04/P12 | N | A | DDO | TGT | DET | ABS | NEW |
| `glossary.prompt_delivery` | 激活词条是否实际送达对应 GPT-4o prompt | source occurrences + tracking prompt | P04/P12 | N | A | DDO | TGT | DET | ABS | NEW |
| `glossary.raw_strict_compliance` | raw LLM 响应是否严格命中规定译法 | raw response + prescribed target term | P04/P12 | N | A | DDO | TGT | DET | ABS | NEW |
| `glossary.raw_variant_compliance` | raw 响应的非严格变体是否由代理判可接受 | blinded raw variant packet | P04/P14 | N | A | DDO | PROXY | AP | ABS | NEW |
| `glossary.final_pdf_strict_compliance` | 最终 PDF 是否严格保留规定译法 | mapped final-PDF occurrence + term rule | P04/P12 | HN | A | DDO | TGT | DET | ABS | NEW |
| `glossary.final_pdf_variant_compliance` | 最终 PDF 非严格变体是否由代理判可接受 | blinded final-PDF variant packet | P04/P14 | HN | A | DDO | PROXY | AP | ABS | NEW |
| `agreement.term_compliance_agent_proxy` | 术语变体代理 A/B/C 的一致性 | locked term-compliance judgments | P04/P14 | HN | A | DDO | AGREE | DET | DIA | NEW |
| `layout.overlap` | 译文文本框重叠面积率 | target PDF text boxes | P03/P11 | HN | A | DDOP | TGT | DET | ABS | NEW |
| `layout.alignment` | 目标页合格元素框经页面归一后的六轴页内最近邻距离，并作 `-log` 聚合 | target-page eligible boxes | P03/P11 | HN | A | DDOP | TGT | DET | ABS | NEW |
| `layout.fixed_image_iou` | 固定图像在 source/target 的 IoU | mapped fixed-image boxes | P03/P11 | HN | A | DDOP | TGT | DET | ABS | NEW |
| `layout.page_furniture_iou` | 页眉页脚页码等 furniture 的 IoU | mapped furniture boxes | P03/P11 | HN | A | DDOP | TGT | DET | ABS | NEW |
| `layout.article_region_envelope_iou` | 是否存在 ArticleIR 区域 envelope 可计算 IoU | upstream article-region operand evidence | P06/P15 | U | A | O | CAP | CP | NON | PROBE |
| `layout.primary_grid_preservation` | 主栏数、栏界与沟槽是否保持 | source/target primary-grid model | P03/P11 | HN | A | DDOP | TGT | DET | ABS | NEW |
| `layout.mid_unit_column_break_rate` | 语义单元是否在栏中间被不当切断 | proxy-reviewed column-break candidates | P04/P14 | HN | A | DDO | PROXY | AP | ABS | NEW |
| `layout.mid_unit_page_break_rate` | 语义单元是否在页中间被不当切断 | proxy-reviewed page-break candidates | P04/P14 | HN | A | DDO | PROXY | AP | ABS | NEW |
| `conservation.page_count` | target 文档页数是否等于 source | source/target document page counts | P03/P11 | HN | A | DDO | TGT | DET | ABS | NEW |
| `conservation.page_dimensions` | 对应页 MediaBox/CropBox/rotation 是否守恒 | source/target page geometry | P03/P11 | HN | A | DDOP | TGT | DET | ABS | NEW |
| `conservation.fixed_asset_presence` | source 固定资产在 target 是否存在 | frozen fixed-asset census + target | P03/P11 | HN | A | DDOP | TGT | DET | ABS | NEW |
| `conservation.fixed_asset_position` | 存在的固定资产位置是否守恒 | mapped fixed-asset boxes | P03/P11 | HN | A | DDOP | TGT | DET | ABS | NEW |
| `conservation.source_to_translation` | source 单元是否都有 translation evidence | source units + translation/tracking units | P03/P11 | HN | A | DDOP | TGT | DET | ABS | NEW |
| `conservation.translation_to_render` | 是否存在 translation-to-render 显式映射 operand | upstream render mapping evidence | P06/P15 | U | A | O | CAP | CP | NON | PROBE |
| `conservation.article_attribution` | 是否存在文章级 attribution operand | upstream ArticleIR/attribution evidence | P06/P15 | U | A | O | CAP | CP | NON | PROBE |
| `conservation.continuity_chain_text` | 是否存在正式 continuity chain text operand | upstream chain operand evidence | P06/P15 | U | A | O | CAP | CP | NON | PROBE |
| `conservation.backfill_interval_no_gap_overlap` | 是否存在回填区间可检查无缝无叠 | upstream backfill interval evidence | P06/P15 | U | A | O | CAP | CP | NON | PROBE |
| `conservation.formula_placeholder` | 公式/占位符身份与数量是否守恒 | frozen source placeholders + target | P03/P11 | HN | A | DDOP | TGT | DET | ABS | NEW |
| `conservation.reading_order` | 页内阅读顺序约束是否守恒 | source/target reading-order graph | P03/P11 | HN | A | DDOP | TGT | DET | ABS | NEW |
| `conservation.untouched_after_repair` | 是否有 repair 后未触及区域可验证 | upstream repair before/after evidence | P06/P15 | U | A | O | CAP | CP | NON | PROBE |
| `text_layer.searchable` | target 页是否有可搜索文本层 | target PDF page text layer | P03/P11 | HN | A | DDOP | TGT | DET | ABS | NEW |
| `text_layer.selectable` | target 页文本是否可选择且有 glyph mapping | target PDF character mappings | P03/P11 | HN | A | DDOP | TGT | DET | ABS | NEW |
| `defects.final_deterministic_census` | 十类可确定性缺陷的逐页普查 | target PDF geometric/text evidence | P03/P11 | HN | D10 | DDOP | TGT | DET | ABS | NEW |
| `defects.final_agent_proxy_census` | 十类可见缺陷的逐页代理普查 | blinded rendered page packet | P06/P14 | HN | D10 | DDOP | PROXY | AP | ABS | NEW |
| `agreement.visual_agent_proxy` | 十类可见缺陷代理 A/B/C 一致性 | locked visual defect judgments | P06/P14 | HN | D10 | DDOP | AGREE | DET | DIA | NEW |
| `repair.pre_post_reduction` | 是否存在 repair 前后缺陷缩减 operand | upstream repair capability evidence | P06/P15 | U | A | O | CAP | CP | NON | PROBE |
| `repair.closed_action_schema` | 是否存在封闭 repair action schema | upstream repair capability evidence | P06/P15 | U | A | O | CAP | CP | NON | PROBE |
| `repair.parameter_bounds` | repair 参数是否有边界合同 | upstream repair capability evidence | P06/P15 | U | A | O | CAP | CP | NON | PROBE |
| `repair.executor_revalidation` | repair 执行后是否重新验证 | upstream repair capability evidence | P06/P15 | U | A | O | CAP | CP | NON | PROBE |
| `repair.invariant_protection` | repair 是否保护不变量 | upstream repair capability evidence | P06/P15 | U | A | O | CAP | CP | NON | PROBE |
| `repair.detector_recheck` | repair 后是否重跑 detector | upstream repair capability evidence | P06/P15 | U | A | O | CAP | CP | NON | PROBE |
| `repair.round_acceptance` | repair 每轮是否有验收门禁 | upstream repair capability evidence | P06/P15 | U | A | O | CAP | CP | NON | PROBE |
| `repair.audit_log` | repair 是否保存可审计 action log | upstream repair capability evidence | P06/P15 | U | A | O | CAP | CP | NON | PROBE |
| `repair.rollback` | repair 是否支持失败回滚 | upstream repair capability evidence | P06/P15 | U | A | O | CAP | CP | NON | PROBE |
| `repair.replay` | repair 是否可由日志重放 | upstream repair capability evidence | P06/P15 | U | A | O | CAP | CP | NON | PROBE |
| `repair.termination_bounds` | repair 是否有轮次/动作终止界 | upstream repair capability evidence | P06/P15 | U | A | O | CAP | CP | NON | PROBE |
| `repair.residual_issue_report` | repair 是否输出残留问题报告 | upstream repair capability evidence | P06/P15 | U | A | O | CAP | CP | NON | PROBE |
| `repair.agent_proxy_residual_acceptance` | 是否存在 repair 残留产物供代理验收 | upstream repair residual operand evidence | P06/P15 | U | A | O | CAP | CP | NON | PROBE |
| `decision.source_reference_validity` | 107/53/4 决定的 source 引用是否解析 | frozen decision references + source | P06/P15 | U | A | DDO | SOURCE | DET | DIA | NEW |
| `hitl.formal_two_stage_term_delivery` | 是否存在正式两阶段术语交付链 | upstream HITL capability evidence | P06/P15 | U | A | O | CAP | CP | NON | PROBE |
| `hitl.formal_term_priority` | 是否存在人工术语优先级机制 | upstream HITL capability evidence | P06/P15 | U | A | O | CAP | CP | NON | PROBE |
| `hitl.human_over_auto_term_priority` | 是否证明人工词条覆盖自动词条 | upstream HITL capability evidence | P06/P15 | U | A | O | CAP | CP | NON | PROBE |
| `hitl.page_policy_delivery` | 是否存在 page policy 交付链 | upstream HITL capability evidence | P06/P15 | U | A | O | CAP | CP | NON | PROBE |
| `hitl.page_policy_priority` | 是否存在 page policy 优先级 | upstream HITL capability evidence | P06/P15 | U | A | O | CAP | CP | NON | PROBE |
| `decision.visible_page_kind_preservation` | target 是否视觉保持 53 个 page-kind 决定 | blinded page-kind decision packet | P06/P14 | HN | PK11 | DDO | PROXY | AP | DIA | NEW |
| `hitl.drop_cap_delivery` | 是否存在 drop-cap policy 交付链 | upstream HITL capability evidence | P06/P15 | U | A | O | CAP | CP | NON | PROBE |
| `hitl.drop_cap_priority` | 是否存在 drop-cap policy 优先级 | upstream HITL capability evidence | P06/P15 | U | A | O | CAP | CP | NON | PROBE |
| `decision.visible_drop_cap_preservation` | target 是否视觉保持 4 个 drop-cap 决定 | blinded drop-cap decision packet | P06/P14 | HN | A | DDOD3 | PROXY | AP | DIA | NEW |
| `decision.drop_cap_keep_zh_branch` | keep 决定在中文 target 分支是否保持 | keep-zh decision packet | P06/P14 | HN | A | DDOD_ZH | PROXY | AP | DIA | NEW |
| `decision.drop_cap_keep_en_branch` | keep 决定在英文 target 分支是否保持 | keep-en decision packet | P06/P14 | HN | A | DDOD_EN | PROXY | AP | DIA | NEW |
| `decision.drop_cap_flatten_branch` | flatten 分支是否有 case 且保持 | flatten decision packet | P06/P14 | HN | A | DDOD_FLAT | PROXY | AP | DIA | NEW |
| `hitl.decision_persistence` | 是否存在跨阶段人工决定持久化机制 | upstream HITL persistence evidence | P06/P15 | U | A | O | CAP | CP | NON | PROBE |
| `agreement.page_kind_agent_proxy` | page-kind 代理 A/B/C 一致性 | locked page-kind judgments | P06/P14 | HN | PK11 | DDO | AGREE | DET | DIA | NEW |
| `agreement.drop_cap_agent_proxy` | drop-cap 代理 A/B/C 一致性 | locked drop-cap judgments | P06/P14 | HN | A | DDOD3 | AGREE | DET | DIA | NEW |
| `diagnostic.official_editorial_comparison` | 官方 editorial source-source 参考与两臂现象对照 | source reference sites + blinded target pages | P06/P14 | HN | A | DDO | PROXY | AP | DIA | NEW |
| `diagnostic.pathological_failure_catalog` | 按冻结 taxonomy 汇总两臂失败及能力缺失证据 | item/metric/launch/probe evidence | P06/P15 | HNU | A | DDOR | PATH | DET | DIA | NEW |
| `diagnostic.upstream_configuration_comparability` | 历史与新臂配置是否足以作描述性对照 | two-arm config/provenance locks | P06/P16 | C | A | DDO | CROSS | DET | DIA | NEW |
| `ablation.project_mechanism_arms` | 是否存在项目机制消融臂 | upstream feature/config evidence | P06/P15 | U | A | O | CAP | CP | NON | PROBE |

表中每个 ID 必须且只能出现一次；`B/R` 左右分别是唯一 build/execution owner。`direction` 值只允许 `en_to_zh,zh_to_en`，`overall` 只允许 `all`，`document` 来自 P01 的 12 个 sample ID，`page_label` 来自 PK11。`decision_branch` 不存在全局自由集：`decision.visible_drop_cap_preservation` 与 `agreement.drop_cap_agent_proxy` 恰允许三值 `drop_cap_keep_zh,drop_cap_keep_en,drop_cap_flatten`；三个分支 handler 各自只允许与其 metric ID 同名的单一 branch。`term`、`page_policy` 不是这五个 metric 的合法 stratum value。`reason_code` stratum 只允许第 5 节冻结的九个 pathology 值，runtime 与 P06 都不得新增。

build-owner/method 矩阵还有一个必须机器断言的交叉计数：`build_stage=P04 AND measurement_method=AGENT_PROXY` 恰好 5 行，且集合必须严格等于 `ltcr.cross_page_agent_proxy`、`glossary.raw_variant_compliance`、`glossary.final_pdf_variant_compliance`、`layout.mid_unit_column_break_rate`、`layout.mid_unit_page_break_rate`。P04 其他 build-owned handler 仍按表保留，但不能被误计入这五个 Agent-proxy 公式合同；`verify-contracts` 对少一项、多一项或集合不等都失败。

`repair.agent_proxy_residual_acceptance` 只能有 `allowed_arms=[upstream_capability]`，当前纯上游预期终态是 `UNSUPPORTED/CAPABILITY_ABSENT`，其实际 `measurement_method=CAPABILITY_PROBE`；P15 不能拿 historical/new 的一般可见缺陷代理结果冒充 repair residual acceptance。`diagnostic.pathological_failure_catalog` 必须恰有 `historical,new,upstream_capability` 三臂；其 `measurement_method=DETERMINISTIC`，因为它只按冻结 taxonomy 汇总已锁 evidence，不发起新的 Agent 判断；不得漏掉 capability 证据、改成 cross-arm 或在 P15 临时改 method。

所有使用 `CAP` profile 的行都以 P01 已锁定的“纯上游能力缺失”为前提，因此合法业务终态只有 `UNSUPPORTED/CAPABILITY_ABSENT`；两个 `FAILED/*` 只用于 probe 自身或协议异常。若 P01 实际证明某能力存在，P02 必须 `BLOCKED_PLAN_AMBIGUITY`，不能临时给 CAP profile 增加 `SUCCESS` 或发明评分公式。

前一阶段可以产出 candidate/provisional evidence，但只有 registry 行的 `execution_stage` 能写该 `metric_id` 的 terminal row。P16 只能创建三个登记给 P16 的 derived terminal handler：`comparison.historical_vs_new_upstream_descriptive`、`agreement.automated_gpt4o_vs_agent_proxy`、`diagnostic.upstream_configuration_comparability`。P16 不得补写、重算、覆盖或“固化”P11--P15 负责的 terminal row。

## 8. 公式、阈值与 aggregation 的无循环冻结

P02 冻结第 7.8 节的完整 registry 与公式/阈值精确目标路径，但不越权替 P03--P06 决定文件内容。每个 handler 的 ref 必须严格按第 7.8 节路径函数展开，例如 `evaluation/e01/contracts/build/P03/layout.overlap.formula.json`；P02 verifier 验证精确路径、build owner 和尚未运行状态，不要求未来文件已经存在。

公式/阈值所有权固定如下：

| build stage | 必须冻结的内容 |
| --- | --- |
| P03 | PDF 抽取坐标、Overlap/Alignment/IoU、硬守恒、文本层、固定资产/grid/formula/reading-order 和 deterministic defect 规则 |
| P04 | seam、捕获 confusion、output completeness、LTCR、alignment、glossary 四层证据、strict normalization、mid-unit 的公式与 unknown 规则 |
| P05 | 自定义 GPT-4o 自动 MQM 的固定 prompt、error taxonomy、权重、一次逻辑请求解析、聚合和离线校准门禁 |
| P06 | Agent proxy rubric、agreement、能力探针、Repair/HITL typed result、pathology、cross-arm derived join 和 report rule |

每个 build stage 只能创建自己名下的 `formula_contract`、`threshold_contract`、golden fixtures 和 lock manifest。阈值必须在查看 target 前带来源、方向、inclusive/exclusive 语义、fixture 和 hash 冻结；没有阈值的指标必须显式写 `threshold_policy=DESCRIPTIVE_ONLY`，禁止使用看完输出后的分位数。

P06 结束前必须运行共同命令，把 P03--P06 四个已验收 build manifests 合并为：

```text
evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json
```

bundle 每个 registry ID 恰有一项，保存 `metric_id`、`build_stage`、formula/threshold/rubric ref 及 SHA-256、fixture refs/hashes、handler version、immutable `tool_object_id/tool_strategy`、该 build 的 `stage_action` 和 `frozen_before_target=true`。P07 首先重哈希该 bundle；bundle 未覆盖 81/81、owner 不符、仍有 pending ref 或任一 target 已被读取时立即 `ABORTED_PROTOCOL`。P02 的 common aggregation schema 只冻结合法层级 `item -> page/point/term -> document -> direction -> arm -> cross_arm` 和禁止把同一文档内多个点当作独立文档；具体 numerator/denominator 由对应 build owner 冻结。

## 9. Harness 文件结构

```text
evaluation/e01/
  pyproject.toml
  uv.lock
  src/e01_eval/
    cli.py
    control/
    ledger/
    schemas/
  contracts/
    status_contract.v1.json
    metric_registry.v1.json
    aggregation_contract.v1.json
    tool_strategy.v1.json
    stage_action.v1.json
    operand_universe_registry.v1.json
    operand_view_registry.v1.json
    expected_result_predicate_matrix.v1.json
  schemas/
    stage_receipt.schema.json
    handoff_manifest.schema.json
    operand_state.schema.json
    handler_item_result.schema.json
    metric_result.schema.json
    artifact_index.schema.json
    receipt_write_input.schema.json
    stage_attempt_identity.schema.json
    stage_dispatch.schema.json
    stage_journal_event.schema.json
    journal_payload.schema.json
    executor_test_result.schema.json
    review_task_generation.schema.json
    controller_acceptance.schema.json
    controller_validation_intent.schema.json
    controller_verifier_result.schema.json
    controller_verifier_index.schema.json
    controller_disposition.schema.json
    controller_final.schema.json
    prior_accepted_receipts.schema.json
    batch_status.schema.json
  tests/
```

统一入口：

```bash
uv sync --project evaluation/e01 --frozen
uv run --frozen --no-sync --project evaluation/e01 e01-eval --help
```

`stage_receipt.schema.json` 与 `handoff_manifest.schema.json` 必须接纳并严格执行 P01 bootstrap schema 的全部字段、枚举和 `additionalProperties=false`，不得删字段或改变语义。所有 stage receipt 的 `invariants` 都使用同一个 sealed 六布尔键对象：`plan_hashes_unchanged`、`branch_unchanged`、`worktree_unchanged`、`protected_hashes_unchanged`、`stage_scope_respected`、`next_stage_started`，禁止 stage-specific extension；launch、request、review、sample terminal 等事实只能放进有 schema/hash 的 handoff artifact。P02 可增加向后兼容约束，但必须通过同一 verifier 对 P01 receipt/handoff 做 round-trip-free validation；验证绝不能重写 P01 文件。

executor outcome 仍严格限于 `READY_FOR_VALIDATION`、`BLOCKED_EXTERNAL`、`BLOCKED_AUTHORITY`、`BLOCKED_PERMISSION`、`BLOCKED_PLAN_AMBIGUITY`、`ABORTED_PROTOCOL`。controller conclusion 封闭为 `STAGE_ACCEPTED`、`STAGE_ACCEPTED_WITH_DATA_FAILURES`、`REPAIR_REQUIRED`、`PAUSED_EXTERNAL`、`PAUSED_AUTHORITY`、`PAUSED_PERMISSION`、`PAUSED_PLAN_AMBIGUITY`、`PAUSED_PROTOCOL` 和仅供防空转报告的 `PAUSED_NO_PROGRESS`。映射固定为：四个 `BLOCKED_*` 逐名映射到对应 `PAUSED_*`，`ABORTED_PROTOCOL -> PAUSED_PROTOCOL`；`PAUSED_NO_PROGRESS` 必须另带底层 conclusion，不能进入 receipt、acceptance 或 batch completion schema。

## 10. 允许写入与禁止动作

允许：`evaluation/e01/pyproject.toml`、`uv.lock`、`src/e01_eval/control/**`、`ledger/**`、`schemas/**`、`contracts/**`、相关 tests。

禁止：修改 P01 frozen locks、任何上游 tracked file、root dependency 文件、source、annotation、historical output；禁止访问 output 内容、调用 API、生成 blind map。

依赖全部放在 evaluation 自己的 project/lock，不改 root 环境定义。

## 11. 必须实现并冻结的控制命令

共同 CLI 必须包含以下命令，参数名在 P02 后不得更改：

```text
e01-eval control write-handoff
e01-eval control write-receipt
e01-eval control build-artifact-index
e01-eval control build-receipt-input
e01-eval control record-executor-test
e01-eval control init-stage-attempt
e01-eval control build-journal-payload
e01-eval control append-stage-journal
e01-eval control verify-stage-journal
e01-eval control begin-controller-validation
e01-eval control record-controller-verifier
e01-eval control seal-controller-verifier-index
e01-eval control write-controller-acceptance
e01-eval control write-controller-disposition
e01-eval control write-controller-final
e01-eval control verify-receipt
e01-eval control verify-handoff
e01-eval control verify-accepted-predecessor
e01-eval control verify-controller-acceptance
e01-eval control verify-receipt-chain
e01-eval control accepted-head
e01-eval control verify-git-scope
e01-eval control verify-contracts
e01-eval ledger validate-operands
e01-eval ledger validate-handler-items
e01-eval ledger validate-metrics
e01-eval ledger validate-review-generations
e01-eval ledger check-accounting
```

P03--P16 在创建本阶段 attempt identity 前，必须由各自计划把 `Pxx` 替换为唯一直接前驱的 literal stage ID，并先运行以下 exact read-only predecessor preflight；P02 使用第 2 节 P01 bootstrap 等价命令。preflight 失败时停止且不写 receipt。禁止通过目录发现补齐任一变量：

```bash
: "${E01_BATCH_ID:?}"
: "${E01_ACCEPTED_HEAD:?}"
: "${E01_PREV_ACCEPTANCE:?}"
: "${E01_PREV_ACCEPTANCE_SHA256:?}"
: "${E01_PREV_RECEIPT:?}"
: "${E01_PREV_RECEIPT_SHA256:?}"
: "${E01_PREV_HANDOFF:?}"
: "${E01_PREV_HANDOFF_SHA256:?}"
: "${E01_PREV_ATTEMPT_ID:?}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-accepted-predecessor \
  --acceptance "$E01_PREV_ACCEPTANCE" --acceptance-sha256 "$E01_PREV_ACCEPTANCE_SHA256" \
  --receipt "$E01_PREV_RECEIPT" --receipt-sha256 "$E01_PREV_RECEIPT_SHA256" \
  --handoff "$E01_PREV_HANDOFF" --handoff-sha256 "$E01_PREV_HANDOFF_SHA256" \
  --attempt-id "$E01_PREV_ATTEMPT_ID" --expected-stage Pxx \
  --batch-id "$E01_BATCH_ID" --accepted-head "$E01_ACCEPTED_HEAD" --strict
test "$(uv run --frozen --no-sync --project evaluation/e01 e01-eval control accepted-head --acceptance "$E01_PREV_ACCEPTANCE")" = "$E01_ACCEPTED_HEAD"
```

### 11.1 共同 attempt identity 与 stage journal

每个阶段 attempt 的 canonical 控制路径固定为：

```text
.runtime/e01/<batch_id>/control/stages/<stage_id>/<attempt_id>/attempt_identity.json
.runtime/e01/<batch_id>/control/stages/<stage_id>/<attempt_id>/dispatches/<generation>.json
.runtime/e01/<batch_id>/control/stages/<stage_id>/<attempt_id>/journal/events/<sequence>.json
.runtime/e01/<batch_id>/control/stages/<stage_id>/<attempt_id>/journal/payloads/<payload-id>.json
```

dispatch generation 与 journal sequence 都从 `000001` 开始、六位连续。attempt identity immutable 保存 `accepted_head_sha` 与 `attempt_origin_sha`；每份 dispatch immutable 保存 generation/mode、同一 accepted head、本次 `dispatched_working_base_sha`、observed current HEAD、前一 dispatch hash、disposition path/hash。NEW/NEW_AFTER_DISPOSITION 创建 identity+generation 1；RESUME_OPEN 不能改 identity，只能追加 generation，并验证 working base 是 origin descendant。若 HEAD 在上次 journal checkpoint 后已有新 commit，新 dispatch 必须列出完整 commit 序列，随后以 `RECOVERED_HEAD_ADVANCE` payload绑定；这就是 commit 后无 receipt 的合法恢复路径。

每个 immutable journal event 拒绝未知字段，并固定 `schema_version=e01.stage_journal_event.v1`、batch/stage/attempt、sequence、`event_type`、`previous_event_sha256`（首条为 null）、`payload_ref`、`payload_sha256`。event type 只允许 `DISPATCH_BOUND,PREDECESSOR_VERIFIED,MILESTONE_STARTED,MILESTONE_COMPLETED,HEAD_ADVANCED,RECOVERED_HEAD_ADVANCE,REVIEW_SPAWN_INTENT,REVIEW_SPAWN_RESULT,PAID_REQUEST_INTENT,PAID_REQUEST_RESULT,TERMINAL_PREPARED`。payload 必须位于同 attempt `journal/payloads/`，通过 event-type discriminator 的严格 schema；HEAD payload 含 old/new HEAD、连续 commits 与 changed-path digest，spawn/request payload 含 stable task/request key、generation、intent/result hash。不得含密钥或任意自由文本日志。writer 使用临时文件、file+parent `fsync` 与 exclusive-create；禁止 append JSONL、覆盖或跳号。receipt 只能在最后一条 `TERMINAL_PREPARED` 已绑定 artifact index、receipt input、prior index hashes后发布；发布后所有 attempt writer 拒绝。

每次派发先完成第11节的 read-only predecessor preflight；成功后、任何业务读写前执行：

```bash
: "${E01_STAGE_ID:?controller-dispatched literal P02 through P16}"
: "${E01_ATTEMPT_ID:?controller-dispatched attempt-NNN}"
: "${E01_ATTEMPT_MODE:?NEW, RESUME_OPEN, or NEW_AFTER_DISPOSITION}"
: "${E01_DISPATCH_GENERATION:?controller-dispatched six-digit generation}"
: "${E01_ACCEPTED_HEAD:?logical predecessor accepted head}"
: "${E01_BASE_SHA:?current attempt working base}"
: "${E01_CONTROLLER_DISPOSITION:?canonical path or NONE}"
: "${E01_CONTROLLER_DISPOSITION_SHA256:?sha256 or NONE}"
: "${E01_STAGE_PLAN:?controller-dispatched repo-relative stage plan}"
: "${E01_EXECUTOR_AGENT_ID:?actual spawned executor id}"
E01_STAGE_DIR=".runtime/e01/$E01_BATCH_ID/control/stages/$E01_STAGE_ID/$E01_ATTEMPT_ID"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control init-stage-attempt \
  --batch-id "$E01_BATCH_ID" --stage "$E01_STAGE_ID" --attempt-id "$E01_ATTEMPT_ID" \
  --mode "$E01_ATTEMPT_MODE" --dispatch-generation "$E01_DISPATCH_GENERATION" \
  --accepted-head "$E01_ACCEPTED_HEAD" --working-base "$E01_BASE_SHA" \
  --controller-disposition "$E01_CONTROLLER_DISPOSITION" \
  --controller-disposition-sha256 "$E01_CONTROLLER_DISPOSITION_SHA256" \
  --plan "$E01_STAGE_PLAN" \
  --out "$E01_STAGE_DIR/attempt_identity.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-stage-journal \
  --attempt-identity "$E01_STAGE_DIR/attempt_identity.json" --strict --rehash-all
```

attempt identity 必须保存并重哈希 `stage_plan_path/stage_plan_sha256,accepted_head_sha,attempt_origin_sha`；`--plan` 只能接受与 stage ID 对应的 repo-relative canonical plan 路径。`NEW` 只接受 attempt-001/generation-000001 且 accepted=working=current；`NEW_AFTER_DISPOSITION` 只接受连续 attempt/generation-000001，working=current=closed receipt head，accepted 与关闭 attempt identity 相同；`RESUME_OPEN` 只接受下一连续 generation、既有 identity、无 receipt、disposition NONE，working=current 且为 origin descendant。任何 receipt 存在都会关闭 attempt。修复/解除阻塞用新 attempt，turn/进程中断或 commit 后无 receipt 用同 attempt 新 dispatch generation；禁止 discovery/latest/max/mtime。

业务里程碑用以下唯一 writer：

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-journal-payload \
  --attempt-identity "$E01_STAGE_DIR/attempt_identity.json" \
  --event-type "$E01_JOURNAL_EVENT_TYPE" \
  --field 'name=value' \
  --out "$E01_STAGE_DIR/journal/payloads/$E01_JOURNAL_PAYLOAD_ID.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control append-stage-journal \
  --attempt-identity "$E01_STAGE_DIR/attempt_identity.json" \
  --sequence "$E01_JOURNAL_SEQUENCE" --event-type "$E01_JOURNAL_EVENT_TYPE" \
  --payload "$E01_JOURNAL_PAYLOAD" \
  --out "$E01_STAGE_DIR/journal/events/$E01_JOURNAL_SEQUENCE.json"
```

`build-journal-payload` 根据 event type 选择严格 schema，`--field` 可重复且只接纳该 type 的封闭字段；`--evidence-ref name=path` 只用于 schema 明示的引用字段并由 producer 计算 canonical path/hash。hash、identity、sequence不由调用方提供。`init-stage-attempt` 和 `append-stage-journal` 自己验证连续 generation/sequence/hash chain。P02 自身在共同 CLI 尚未构建前使用 P01 bootstrap 同名语义初始化/journal；共同实现完成后，fixture 必须证明 bootstrap 文件可原样验证且不会被重写。

P02 实现的共同 canonical JSON publisher，以及本阶段所有 schema、journal、ledger、artifact index、receipt/handoff、controller evidence 与 final writer，必须逐字复用 P01 冻结的可移植规则：`canonical_bytes()` 使用 `ensure_ascii=False`、排序键、紧凑 separators 和唯一 LF 终止符并拒绝任何 `0x0D`；exclusive-create 的 fd flags 必须包含 `getattr(os, "O_BINARY", 0)`；完整写入后强制 file `fsync` 并重新读取做 post-write byte verification；已有目标只允许 byte-identical 幂等成功，不同 bytes 必须 immutable collision；parent directory sync 在 Windows 固定跳过并返回 `SKIPPED_UNSUPPORTED_WINDOWS`，在其他平台执行目录 `fsync` 或记录明确的 `SKIPPED_UNSUPPORTED_ERRNO_*`。directory sync mode 必须进入非 seed control/audit evidence，绝不能改变 seed schema/bytes。P03--P16 通过 P02 共同 writer 继承同一实现，不得各自复制、弱化或改用文本模式 writer。

P02--P16 的 executor 都必须先运行本节后面的 receipt-chain prelude，再使用下列精确 writer 语法。任何阶段都不能手工拼最终 JSON：

```bash
: "${E01_STAGE_ID:?set a stage ID from P02 through P16}"
: "${E01_BATCH_ID:?set the frozen batch ID}"
: "${E01_ATTEMPT_ID:?set an attempt ID such as attempt-001}"
: "${E01_ACCEPTED_HEAD:?set the logical predecessor accepted commit}"
: "${E01_BASE_SHA:?set the last dispatched working base}"
: "${E01_STAGE_PLAN:?set the repo-relative stage plan path}"
: "${E01_EXECUTOR_AGENT_ID:?actual spawned executor id}"
: "${E01_EXECUTOR_OUTCOME:?terminal executor outcome}"
: "${E01_TERMINAL_SEQUENCE:?next six-digit journal sequence}"
case "$E01_STAGE_ID" in P0[2-9]|P1[0-6]) ;; *) exit 64 ;; esac
case "$E01_ATTEMPT_ID" in attempt-[0-9][0-9][0-9]) ;; *) exit 64 ;; esac
case "$E01_STAGE_ID" in
  P02) E01_READY_NEXT_STAGE=P03 ;; P03) E01_READY_NEXT_STAGE=P04 ;;
  P04) E01_READY_NEXT_STAGE=P05 ;; P05) E01_READY_NEXT_STAGE=P06 ;;
  P06) E01_READY_NEXT_STAGE=P07 ;; P07) E01_READY_NEXT_STAGE=P08 ;;
  P08) E01_READY_NEXT_STAGE=P09 ;; P09) E01_READY_NEXT_STAGE=P10 ;;
  P10) E01_READY_NEXT_STAGE=P11 ;; P11) E01_READY_NEXT_STAGE=P12 ;;
  P12) E01_READY_NEXT_STAGE=P13 ;; P13) E01_READY_NEXT_STAGE=P14 ;;
  P14) E01_READY_NEXT_STAGE=P15 ;; P15) E01_READY_NEXT_STAGE=P16 ;;
  P16) E01_READY_NEXT_STAGE=NONE ;;
esac
case "$E01_EXECUTOR_OUTCOME" in
  READY_FOR_VALIDATION) E01_RECEIPT_TERMINAL_ARGS=(--next-stage "$E01_READY_NEXT_STAGE") ;;
  BLOCKED_EXTERNAL|BLOCKED_AUTHORITY|BLOCKED_PERMISSION|BLOCKED_PLAN_AMBIGUITY|ABORTED_PROTOCOL)
    : "${E01_BLOCK_CODE:?required for non-ready receipt}"
    : "${E01_BLOCK_EVIDENCE_REF:?canonical repo-relative evidence for non-ready receipt}"
    E01_RECEIPT_TERMINAL_ARGS=(--next-stage NONE --block-code "$E01_BLOCK_CODE" --block-evidence-ref "$E01_BLOCK_EVIDENCE_REF")
    ;;
  *) exit 64 ;;
esac
git cat-file -e "${E01_BASE_SHA}^{commit}"
git cat-file -e "${E01_ACCEPTED_HEAD}^{commit}"
git merge-base --is-ancestor "$E01_ACCEPTED_HEAD" "$E01_BASE_SHA"
E01_STAGE_DIR=".runtime/e01/$E01_BATCH_ID/control/stages/$E01_STAGE_ID/$E01_ATTEMPT_ID"
E01_ARTIFACT_INDEX="$E01_STAGE_DIR/artifact_index.json"
E01_RECEIPT_INPUT="$E01_STAGE_DIR/receipt_write_input.json"
if [ "$E01_STAGE_ID" = P16 ]; then
  E01_PRIOR_RECEIPT_INDEX="$E01_STAGE_DIR/accepted_receipts_P01_P15.json"
else
  E01_PRIOR_RECEIPT_INDEX="$E01_STAGE_DIR/prior_accepted_receipts.json"
fi
test -d "$E01_STAGE_DIR"
test -f "$E01_STAGE_PLAN"
test -f "$E01_PRIOR_RECEIPT_INDEX"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-artifact-index \
  --attempt-identity "$E01_STAGE_DIR/attempt_identity.json" \
  --artifact-spec 'artifact_id|repo-relative-path|schema-version-or-null|sensitivity|content-type' \
  --out "$E01_ARTIFACT_INDEX"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-receipt-input \
  --attempt-identity "$E01_STAGE_DIR/attempt_identity.json" \
  --executor-agent-id "$E01_EXECUTOR_AGENT_ID" \
  --executor-outcome "$E01_EXECUTOR_OUTCOME" \
  --test-result "$E01_STAGE_DIR/tests/<command-id>.json" \
  --invariant plan_hashes_unchanged=true --invariant branch_unchanged=true \
  --invariant worktree_unchanged=true --invariant protected_hashes_unchanged=true \
  --invariant stage_scope_respected=true --invariant next_stage_started=false \
  --input-artifact-id '<repeat>' --output-artifact-id '<repeat>' \
  "${E01_RECEIPT_TERMINAL_ARGS[@]}" \
  --out "$E01_RECEIPT_INPUT"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-journal-payload \
  --attempt-identity "$E01_STAGE_DIR/attempt_identity.json" \
  --event-type TERMINAL_PREPARED \
  --evidence-ref "artifact_index=$E01_ARTIFACT_INDEX" \
  --evidence-ref "receipt_input=$E01_RECEIPT_INPUT" \
  --evidence-ref "prior_index=$E01_PRIOR_RECEIPT_INDEX" \
  --out "$E01_STAGE_DIR/journal/payloads/terminal_prepared.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control append-stage-journal \
  --attempt-identity "$E01_STAGE_DIR/attempt_identity.json" \
  --sequence "$E01_TERMINAL_SEQUENCE" --event-type TERMINAL_PREPARED \
  --payload "$E01_STAGE_DIR/journal/payloads/terminal_prepared.json" \
  --out "$E01_STAGE_DIR/journal/events/$E01_TERMINAL_SEQUENCE.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-handoff --stage "$E01_STAGE_ID" --batch-id "$E01_BATCH_ID" --attempt-id "$E01_ATTEMPT_ID" --artifact-index "$E01_ARTIFACT_INDEX" --out "$E01_STAGE_DIR/handoff_manifest.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-receipt --stage "$E01_STAGE_ID" --batch-id "$E01_BATCH_ID" --attempt-id "$E01_ATTEMPT_ID" --plan "$E01_STAGE_PLAN" --accepted-head "$E01_ACCEPTED_HEAD" --receipt-input "$E01_RECEIPT_INPUT" --handoff "$E01_STAGE_DIR/handoff_manifest.json" --prior-receipt-index "$E01_PRIOR_RECEIPT_INDEX" --out "$E01_STAGE_DIR/receipt.json"
```

`artifact-spec` 与 P01 相同，producer 自己算 hash/size；非READY必须把 `E01_BLOCK_EVIDENCE_REF` 纳入 artifact index。test result 必须先由 `record-executor-test` 实际运行命令并原子生成，不能手写。上面的封闭 stage map 和 outcome case 是唯一 next/block参数来源：READY得到下一 literal stage（P16 为 NONE），blocked/aborted得到 NONE+block args，writer在JSON中把NONE派生为null。

`write-handoff` 自行读取 current HEAD，重哈希 artifact、做 path containment、排序并原子创建文件；若目标已存在只允许 byte-identical idempotent success。`write-receipt` 自行读取 current HEAD/repo/branch/worktree、17 个 plan hash、identity/全部 dispatch/journal、handoff和 prior chain，派生 `accepted_head_sha,attempt_origin_sha,last_dispatch_base_sha,head_sha`；`receipt_write_input` 只提供 executor fields。六个 invariants 之外的事实必须是 artifact，writer拒绝stage-specific key或调用方覆写derived head。只有 READY 可建议下一阶段；blocked/aborted/P16 为JSON null。

上面派生出的文件名是 canonical：P02--P16 只能用已命名的 `build-artifact-index` 与 `build-receipt-input` producer 原子创建 `artifact_index.json`、`receipt_write_input.json`，不能先手写一个还需 canonical writer 验证的 draft。producer output 自身经过 schema/containment/hash 检查，随后以 `TERMINAL_PREPARED` journal payload同时绑定两者和 prior index hash，才可写 handoff/receipt。prior index 一律由下面的 chain verifier从主控显式派发的 predecessor acceptance生成。P02--P15 输出名固定为 `prior_accepted_receipts.json`，P16 固定为 `accepted_receipts_P01_P15.json`。不得改名为 draft/final，也不得放进 tracked 目录。

`prior_receipt_index` schema 是按 stage 升序的对象数组，每项必须且只能有 `stage_id`、`attempt_id`、`acceptance_path`、`acceptance_sha256`、`receipt_path`、`receipt_sha256`、`handoff_manifest_path`、`handoff_manifest_sha256`、`accepted_head_sha`。P02 必须只有 P01；Pn 必须恰有 P01--P(n-1)，无缺失、重复或 extra。每一项都以 controller acceptance 为 authority；chain verifier 必须先重哈希 acceptance 及 record 引用的 validation intent、sealed verifier index 和逐 command result，再用其内容重哈希同项 receipt/handoff 并核对 attempt/head。每个阶段在进入 writer block 前运行以下冻结模板；各独立计划必须把两个 `Pxx` 都替换为唯一直接前驱 literal，并按本段固定输出名设置 `E01_PRIOR_RECEIPT_INDEX`：

```bash
: "${E01_PREV_ACCEPTANCE:?set the canonical directly preceding acceptance path}"
: "${E01_PREV_ACCEPTANCE_SHA256:?set its controller-provided hash}"
: "${E01_STAGE_DIR:?set the current runtime attempt directory}"
: "${E01_PRIOR_RECEIPT_INDEX:?set the canonical output filename described above}"
test -f "$E01_PREV_ACCEPTANCE"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt-chain \
  --tip-acceptance "$E01_PREV_ACCEPTANCE" \
  --tip-acceptance-sha256 "$E01_PREV_ACCEPTANCE_SHA256" \
  --from P01 --through Pxx --rehash-all \
  --out "$E01_PRIOR_RECEIPT_INDEX"
test -f "$E01_PRIOR_RECEIPT_INDEX"
```

`verify-receipt-chain` 不允许 receipt tip，只接受 controller acceptance tip，并验证从 P01 到 `--through` 的每一份 acceptance record，不能只验证最后一项。所有 `verify-*` 和 `ledger validate/check` 默认只读；若发现错误返回非零，不自动修复。`verify-receipt-chain --out` 是唯一 executor 侧显式例外：只在调用方给出 `--out` 时原子写已验证 hash summary，且绝不修改 receipt/acceptance。writer 命令不属于 verifier。

### 11.2 主控 validation、verifier evidence 与 acceptance

主控不得把终端里临时跑过的命令直接概括成 accepted。每个 stage/attempt 必须使用 canonical 目录：

```text
.runtime/e01/<batch_id>/control/controller/validation/<stage_id>/<attempt_id>/validation_intent.json
.runtime/e01/<batch_id>/control/controller/validation/<stage_id>/<attempt_id>/verifier_results/<command_id>.json
.runtime/e01/<batch_id>/control/controller/validation/<stage_id>/<attempt_id>/verifier_index.lock.json
```

冻结命令与顺序如下：

```bash
E01_VALIDATION_DIR=".runtime/e01/$E01_BATCH_ID/control/controller/validation/$E01_STAGE_ID/$E01_ATTEMPT_ID"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control begin-controller-validation \
  --batch-id "$E01_BATCH_ID" --stage "$E01_STAGE_ID" --attempt-id "$E01_ATTEMPT_ID" \
  --receipt "$E01_RECEIPT" --handoff "$E01_HANDOFF" \
  --expected-head "$E01_HEAD_SHA" --plan "$E01_STAGE_PLAN" \
  --expect-command '<first literal command_id from the stage plan>' \
  --expect-command '<repeat in the stage-plan order for every remaining literal ID>' \
  --out "$E01_VALIDATION_DIR/validation_intent.json"

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" \
  --command-id '<one expected literal>' \
  --argv-redacted-json '<JSON array; every secret replaced by REDACTED>' \
  --out "$E01_VALIDATION_DIR/verifier_results/<same-command-id>.json" \
  -- '<the exact frozen read-only verifier argv>'

uv run --frozen --no-sync --project evaluation/e01 e01-eval control seal-controller-verifier-index \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" \
  --results-dir "$E01_VALIDATION_DIR/verifier_results" \
  --out "$E01_VALIDATION_DIR/verifier_index.lock.json"

uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-controller-acceptance \
  --validation-intent "$E01_VALIDATION_DIR/validation_intent.json" \
  --verifier-index "$E01_VALIDATION_DIR/verifier_index.lock.json" \
  --acceptance-outcome "$E01_ACCEPTANCE_OUTCOME" \
  --out ".runtime/e01/$E01_BATCH_ID/control/controller/accepted/$E01_STAGE_ID.json"
```

`begin-controller-validation` exclusive-create `e01.controller_validation_intent.v1`，字段固定为 batch/stage/attempt、receipt/handoff path+重算 hash、expected HEAD、stage plan path/hash、顺序唯一 `expected_command_ids[]` 和首次创建的稳定 `created_at_utc`；恢复只可 byte-identical reuse。`record-controller-verifier` 实际执行 `--` 后 argv，每个 ID exclusive-create 一份 `e01.controller_verifier_result.v1`，只保存 intent hash、脱敏 argv、exit code、stdout/stderr SHA-256 和 byte counts，不保存原始流。已有相同 bytes 可 idempotent success，不同 bytes 不能覆盖。

`seal-controller-verifier-index` exclusive-create `e01.controller_verifier_index.v1`；它要求 expected IDs 恰好各一份、无 extra/重复、全部 exit 0，并按 intent 顺序保存 result path/hash，同时重哈希 intent、receipt、handoff。任何非零 verifier 都不允许 seal；修复必须按 disposition 新建 attempt。acceptance writer 只消费 canonical intent 与 sealed index，自行派生 receipt/handoff/head、稳定 created time 和 verifier IDs；不接受另传 timestamp、command-index、receipt/hash 或 HEAD。writer 只允许 `STAGE_ACCEPTED` 或 `STAGE_ACCEPTED_WITH_DATA_FAILURES`，生成与 P01 完全相同的 `e01.controller_acceptance.v1`，exclusive-create 且只允许 byte-identical idempotence。主控不得调用 executor receipt/handoff writer；executor 不得调用四个 controller validation/acceptance 命令。

### 11.3 P16 后的 controller final writer

P02 必须实现且冻结唯一最终封口命令：

```text
e01-eval control write-controller-final --batch-id ID --p16-acceptance PATH --run-acceptance PATH --final-artifact-manifest PATH --out PATH
```

它只能由主控在P16 canonical acceptance存在后调用。`--p16-acceptance`必须等于`.runtime/e01/{batch_id}/control/controller/accepted/P16.json`，`--run-acceptance`必须等于`evaluation/e01/reports/{batch_id}/final/run_acceptance.json`，`--final-artifact-manifest`必须等于同目录`artifact_manifest.json`，`--out`必须等于`.runtime/e01/{batch_id}/control/controller/final_acceptance.json`；两个report path必须位于P16 receipt/handoff已锁定的final artifacts中。命令重哈希并验证P01–P16全部canonical acceptance、receipt、handoff与连续accepted HEAD链，验证P16 receipt引用的prior index恰含P01–P15；它必须以 `batch_status.schema.json` 严格验证 `run_acceptance.json`，以 final artifact manifest 自身的严格 schema 验证 `artifact_manifest.json`，再执行二者、P16 receipt/handoff 和所有 terminal ledger 的交叉一致性检查，然后exclusive-create `e01.controller_final.v1`。root字段固定为`schema_version,batch_id,stages,final_accepted_head,attempt_complete,run_valid,evaluation_complete,experiment_pass,completion_outcome,quality_gate_pass,product_data_protection,final_report_path,final_report_sha256,p16_acceptance_path,p16_acceptance_sha256,created_at_utc,controller_final_sha256`；`stages`恰16键P01–P16，每键恰含`attempt_id,acceptance_sha256,receipt_sha256,handoff_manifest_sha256`。`created_at_utc`逐字继承P16 controller acceptance，不另取时钟；`controller_final_sha256=SHA256(JCS(root移除自身))`。已有输出只允许byte-identical验证，禁止覆盖。任何hash、枚举、四布尔、completion优先级或保护证据不一致均拒绝写入。executor不得调用本命令。

修复或解除阻塞时，主控只能使用以下冻结接口，不能手写 JSON：

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-controller-disposition \
  --batch-id "$E01_BATCH_ID" --stage "$E01_STAGE_ID" \
  --closed-attempt-id "$E01_CLOSED_ATTEMPT_ID" \
  --receipt "$E01_CLOSED_RECEIPT" \
  --receipt-sha256 "$E01_CLOSED_RECEIPT_SHA256" \
  --controller-conclusion "$E01_CONTROLLER_CONCLUSION" \
  --authorized-next-attempt-id "$E01_AUTHORIZED_NEXT_ATTEMPT_ID" \
  --resolution-evidence-ref "$E01_RESOLUTION_EVIDENCE_REF" \
  --out ".runtime/e01/$E01_BATCH_ID/control/controller/dispositions/$E01_STAGE_ID/$E01_CLOSED_ATTEMPT_ID.json"
```

`--resolution-evidence-ref` 是可重复参数且至少一项；禁止调用方自建 evidence index。每项必须是 repo-relative canonical path，属于关闭 receipt/handoff、canonical controller verifier result 或明确的外部阻塞解除凭证。writer 做 containment、重哈希、按 path 排序去重并派生 `resolution_evidence_refs[]`；从 closed receipt/identity 派生并写入 `logical_accepted_head_sha` 与 `closed_head_sha`，验证 conclusion 和 next attempt 连续性后，以 `e01.controller_disposition.v1` exclusive-create。NEW_AFTER_DISPOSITION init 强制本次 accepted head 等于前者、working base/current HEAD 等于后者。`PAUSED_NO_PROGRESS` 非法。已有输出只允许全部业务输入相同且 bytes 完全一致。

## 12. 测试

```bash
uv sync --project evaluation/e01 --frozen
PYTHONDONTWRITEBYTECODE=1 uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_status_contract.py
PYTHONDONTWRITEBYTECODE=1 uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_metric_registry.py
PYTHONDONTWRITEBYTECODE=1 uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_expected_predicate_matrix.py
PYTHONDONTWRITEBYTECODE=1 uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_operand_ledgers.py
PYTHONDONTWRITEBYTECODE=1 uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_reviewer_generations.py
PYTHONDONTWRITEBYTECODE=1 uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_receipt_schema.py
PYTHONDONTWRITEBYTECODE=1 uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_handoff_hashes.py
PYTHONDONTWRITEBYTECODE=1 uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_receipt_writers.py
PYTHONDONTWRITEBYTECODE=1 uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_receipt_chain.py
PYTHONDONTWRITEBYTECODE=1 uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_accounting.py
PYTHONDONTWRITEBYTECODE=1 uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_stage_journal.py
PYTHONDONTWRITEBYTECODE=1 uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_controller_validation.py
PYTHONDONTWRITEBYTECODE=1 uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_controller_outcomes.py
PYTHONDONTWRITEBYTECODE=1 uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_controller_final.py
PYTHONDONTWRITEBYTECODE=1 uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_canonical_publisher.py
PYTHONDONTWRITEBYTECODE=1 uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-contracts --require-all-registered --reject-unassigned
```

fixture 必须证明：unsupported/no case/no denominator/history evidence missing/failed runtime 不会互相转换；`OUTPUT_MISSING` 被 schema 拒绝；operand state 的 target-missing/arm-unavailable/page-missing 不得复制为 handler outcome，handler key 必含 metric+universe+operand+subtype且无重复；每个 universe 的 owner/consumer/terminal producer、alias/view 不换 key 规则有效；arm-neutral seam pair key 对两臂相同而 arm operand key不同；自动 MQM 不能标 deterministic，SCORED item 缺 automated-judge provenance 必须失败；Agent proxy 不能标 human；quality failure 不会变成 evaluator `FAILED`；81 个 ID × arm 的 whitelist 与 ordered expected predicate matrix 双向一致，tracking 缺失、N<2、source-reference zero-case 均命中唯一预期 pair；P04+AGENT_PROXY build set恰为冻结五项；tool strategy immutable而stage action可变化；new-only拒绝historical-evidence reason，historical拒绝required-evidence reason；seam capture两臂只额外允许 capability absent；PATH三臂不串臂；drop-cap branch subset精确；pathology reason strata恰九值；只有三个注册ID由P16写terminal row；reviewer明确spawn拒绝可开连续generation、pending不重复、ambiguous禁止重试；attempt_complete任一spawn count=0为false；journal拒绝closed续写/跳号/latest discovery且可用RECOVERED_HEAD_ADVANCE恢复commit后无receipt；双HEAD修复attempt从logical accepted head验scope；artifact/receipt input只能由producer生成；controller validation与final writer全部严格且byte-identical。canonical publisher fixture 必须覆盖 LF-only canonical bytes、`O_BINARY`、强制 file `fsync`、post-write byte verification、Windows `SKIPPED_UNSUPPORTED_WINDOWS`、非 Windows directory sync 结果、byte-identical 幂等和 immutable collision；所有 canonical JSON writers 必须通过同一 fixture/spy 证明调用共同 publisher。

## 13. 主控验收命令

```bash
export PYTHONDONTWRITEBYTECODE=1
export UV_NO_SYNC=1
: "${E01_VERIFY_TMP:?set E01_VERIFY_TMP to an existing temp directory outside the repo}"
E01_REPO_ROOT="$(git rev-parse --show-toplevel)"
E01_VERIFY_TMP_REAL="$(python -B -c 'import os,sys; print(os.path.realpath(sys.argv[1]))' "$E01_VERIFY_TMP")"
case "$E01_VERIFY_TMP_REAL" in "$E01_REPO_ROOT"|"$E01_REPO_ROOT"/*) exit 64 ;; esac
export TMPDIR="$E01_VERIFY_TMP_REAL"
export XDG_CACHE_HOME="$E01_VERIFY_TMP_REAL/xdg-cache"
export UV_CACHE_DIR="$E01_VERIFY_TMP_REAL/uv-cache"
: "${E01_BATCH_ID:?set frozen batch ID}"
: "${E01_ATTEMPT_ID:?set controller-dispatched P02 attempt}"
: "${E01_ACCEPTED_HEAD:?set E01_ACCEPTED_HEAD to the accepted P01 head}"
: "${E01_BASE_SHA:?set E01_BASE_SHA to the last dispatched P02 working base}"
: "${E01_HEAD_SHA:?set E01_HEAD_SHA to the P02 receipt head}"
: "${E01_P02_RECEIPT:?set E01_P02_RECEIPT to the P02 receipt path}"
: "${E01_P02_HANDOFF:?set E01_P02_HANDOFF to the P02 handoff path}"
: "${E01_PREV_ACCEPTANCE:?set canonical P01 acceptance path}"
: "${E01_PREV_ACCEPTANCE_SHA256:?set controller-frozen P01 acceptance hash}"
git cat-file -e "${E01_BASE_SHA}^{commit}"
git cat-file -e "${E01_ACCEPTED_HEAD}^{commit}"
git cat-file -e "${E01_HEAD_SHA}^{commit}"
git merge-base --is-ancestor "$E01_ACCEPTED_HEAD" "$E01_BASE_SHA"
git merge-base --is-ancestor "$E01_BASE_SHA" "$E01_HEAD_SHA"
test -f "$E01_P02_RECEIPT"
test -f "$E01_P02_HANDOFF"
E01_STAGE_ID=P02
E01_STAGE_PLAN=plan/E01_02_CONTROL_CONTRACTS_SCHEMAS.md
E01_VALIDATION_DIR=".runtime/e01/$E01_BATCH_ID/control/controller/validation/P02/$E01_ATTEMPT_ID"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control begin-controller-validation \
  --batch-id "$E01_BATCH_ID" --stage P02 --attempt-id "$E01_ATTEMPT_ID" \
  --receipt "$E01_P02_RECEIPT" --handoff "$E01_P02_HANDOFF" \
  --expected-head "$E01_HEAD_SHA" --plan "$E01_STAGE_PLAN" \
  --expect-command p02_receipt_strict \
  --expect-command p02_handoff_rehash \
  --expect-command p02_git_scope \
  --expect-command p02_contract_registry \
  --expect-command p02_stage_journal \
  --expect-command p02_predecessor_chain \
  --expect-command p02_test_suite \
  --expect-command p02_controller_protocol_fixture \
  --out "$E01_VALIDATION_DIR/validation_intent.json"
# 以下八条分别作为同名 command ID 的 record-controller-verifier 实际 argv：
# p02_receipt_strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "$E01_P02_RECEIPT" --strict
# p02_handoff_rehash
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "$E01_P02_RECEIPT" --rehash-all
# p02_git_scope
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-git-scope --stage P02 --accepted-head "$E01_ACCEPTED_HEAD" --head "$E01_HEAD_SHA"
# p02_contract_registry
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-contracts --require-all-registered --reject-unassigned
# p02_stage_journal
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-stage-journal --attempt-identity ".runtime/e01/$E01_BATCH_ID/control/stages/P02/$E01_ATTEMPT_ID/attempt_identity.json" --strict --rehash-all
# p02_predecessor_chain
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt-chain --tip-acceptance "$E01_PREV_ACCEPTANCE" --tip-acceptance-sha256 "$E01_PREV_ACCEPTANCE_SHA256" --from P01 --through P01 --rehash-all
# p02_test_suite
uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_status_contract.py evaluation/e01/tests/test_metric_registry.py evaluation/e01/tests/test_expected_predicate_matrix.py evaluation/e01/tests/test_operand_ledgers.py evaluation/e01/tests/test_reviewer_generations.py evaluation/e01/tests/test_receipt_schema.py evaluation/e01/tests/test_handoff_hashes.py evaluation/e01/tests/test_receipt_writers.py evaluation/e01/tests/test_receipt_chain.py evaluation/e01/tests/test_accounting.py evaluation/e01/tests/test_stage_journal.py evaluation/e01/tests/test_controller_outcomes.py
# p02_controller_protocol_fixture
uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_controller_validation.py
```

上面八条裸命令只定义 wrapper 的实际 argv；主控必须逐条通过 11.2 的 `record-controller-verifier` 执行并保存脱敏结果，不能在 shell 直接成功后跳过 evidence。八条均 exit 0 后 seal index，再由 acceptance writer 消费 intent+sealed index。

## 14. 验收条件、提交与停止

- registry 正好 81 行；每个 handler 都有具体测量说明、明确 universe、单一 build/execution owner、allowed dimensions、逐臂 whitelist与ordered expected predicates、唯一 method/scope、immutable tool object/strategy和独立stage action；P04+AGENT_PROXY build集合恰五项；
- expected unsupported、tracking evidence missing、no case、N<2/no denominator、source-reference zero-case、automated-judge provenance failure均逐ID/arm机器判定；
- operand state 与 handler item result 分层且唯一；universe owner/consumer/terminal producer、alias/view、arm-neutral seam key已冻结；
- reviewer spawn拒绝/歧义/恢复generation有封闭状态机；
- metric row key 能合法表达逐臂状态；状态、item、quality outcome、claim、method、coverage 已分离；
- P02 共同 canonical JSON publisher 已冻结 `canonical_bytes`、`O_BINARY`、file `fsync`、post-write byte verification 与 Windows directory-sync skip，P03--P16 writer 只继承该实现；
- P01 bootstrap receipt/handoff/dispatch/journal/controller-validation evidence 可由共同 schema 和 verifier 原样验证；双HEAD、preflight-before-attempt、producer-only terminal inputs、P02 early blocked closure、receipt-chain 与 durable acceptance CLI 已验收；
- 所有命令与测试通过；
- P01 input hashes 和 product tree 不变；
- 没有读取 target、调用 API 或创建 P03 产物。

建议提交主题：

```text
eval(e01): define control schemas and metric registry
```

按第 11 节 canonical writer 先写 P02 handoff、再写 P02 receipt，`prior_accepted_receipts` 只含已验收 P01，`next_stage_suggested=P03`，然后停止。
