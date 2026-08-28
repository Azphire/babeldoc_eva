# P12 执行计划：接缝捕获、LTCR、术语证据与单元中断实跑

## 1. 角色、入口与停止点

本计划只供P12专用写入Agent `e01_p12_executor`执行。主控验收P11后才可创建并派发本Agent。本阶段只运行P04/P06已实现、P07/P10已冻结的continuity/terminology evaluators与packet serializers；生成deterministic/diagnostic ledger及交给P14的匿名候选packet，写receipt后停止，不得执行P13。

禁止修改任何代码、test、依赖、aligner、模型权重、schema、contract、阈值、分母、source/target lock、tracking 或产品文件；禁止调用 API、自动 MQM evaluator或真实 reviewer Agent；禁止向执行 Agent、主控、ledger或log解盲。唯一允许触碰 automated-MQM sealed map的是第7.1节已冻结的隔离 serializer，它只能写匿名manifest且不得暴露映射。冻结工具有问题时，executor写`executor_outcome=ABORTED_PROTOCOL`的关闭receipt并停止，主控据此令当前batch=`PAUSED_PROTOCOL`并向用户报告；同一 batch 不得回写或覆盖 P04、P05、P06 的既有 acceptance。只有用户明确授权全新 batch 后，主控才能在新 batch 派发 owner stage 修复。

## 2. 环境、前置 receipt 与重哈希

### 2.1 主控必须提供的验收证据

主控派发时必须提供下列精确变量。执行 Agent 不得按目录时间、最大 attempt 编号或“最新 receipt”自行猜测 P11：

```text
E01_REPO_ROOT
E01_BATCH_ID
E01_STAGE_ID                    # 固定为 P12
E01_STAGE_PLAN                  # 固定为 plan/E01_12_CONTINUITY_TERMINOLOGY_RUN.md
E01_ATTEMPT_ID
E01_ATTEMPT_MODE
E01_DISPATCH_GENERATION
E01_EXECUTOR_AGENT_ID           # 协作接口返回的真实 P12 executor agent ID
START_DISPATCH                  # 收到agent ID绑定followup后固定为true
E01_CONTROLLER_DISPOSITION
E01_CONTROLLER_DISPOSITION_SHA256
E01_ACCEPTED_HEAD               # P11 acceptance 封存的逻辑前驱 HEAD；同一P12各attempt/generation不变
E01_BASE_SHA                    # 本次派发瞬间 current HEAD；允许为accepted HEAD的后代
E01_PREV_ACCEPTANCE
E01_PREV_ACCEPTANCE_SHA256
E01_PREV_RECEIPT
E01_PREV_RECEIPT_SHA256
E01_PREV_HANDOFF
E01_PREV_HANDOFF_SHA256
E01_PREV_ATTEMPT_ID
```

执行者运行：

```bash
set -euo pipefail
: "${E01_REPO_ROOT:?missing E01_REPO_ROOT}"
: "${E01_BATCH_ID:?missing E01_BATCH_ID}"
: "${E01_STAGE_ID:?controller must pass literal P12}"
: "${E01_STAGE_PLAN:?controller must pass the exact P12 plan path}"
: "${E01_ATTEMPT_ID:?missing E01_ATTEMPT_ID}"
: "${E01_ATTEMPT_MODE:?missing E01_ATTEMPT_MODE}"
: "${E01_DISPATCH_GENERATION:?missing E01_DISPATCH_GENERATION}"
: "${E01_EXECUTOR_AGENT_ID:?missing actual spawned executor agent id}"
: "${START_DISPATCH:?must be bound by controller followup}"
: "${E01_CONTROLLER_DISPOSITION:?missing E01_CONTROLLER_DISPOSITION}"
: "${E01_CONTROLLER_DISPOSITION_SHA256:?missing E01_CONTROLLER_DISPOSITION_SHA256}"
: "${E01_ACCEPTED_HEAD:?controller must pass the accepted P11 HEAD}"
: "${E01_BASE_SHA:?controller must pass the dispatched working base}"
: "${E01_PREV_ACCEPTANCE:?missing E01_PREV_ACCEPTANCE}"
: "${E01_PREV_ACCEPTANCE_SHA256:?missing E01_PREV_ACCEPTANCE_SHA256}"
: "${E01_PREV_RECEIPT:?missing E01_PREV_RECEIPT}"
: "${E01_PREV_RECEIPT_SHA256:?missing E01_PREV_RECEIPT_SHA256}"
: "${E01_PREV_HANDOFF:?missing E01_PREV_HANDOFF}"
: "${E01_PREV_HANDOFF_SHA256:?missing E01_PREV_HANDOFF_SHA256}"
: "${E01_PREV_ATTEMPT_ID:?missing E01_PREV_ATTEMPT_ID}"
case "$E01_BATCH_ID" in e01-?*) ;; *) exit 64;; esac
case "$E01_BATCH_ID" in *[!A-Za-z0-9._-]*|*..*) exit 64;; esac
case "$E01_ATTEMPT_ID" in attempt-[0-9][0-9][0-9]) ;; *) exit 64;; esac
case "$E01_PREV_ATTEMPT_ID" in attempt-[0-9][0-9][0-9]) ;; *) exit 64;; esac
case "$E01_DISPATCH_GENERATION" in [0-9][0-9][0-9][0-9][0-9][0-9]) ;; *) exit 64;; esac
test "$E01_STAGE_ID" = P12
test "$E01_STAGE_PLAN" = plan/E01_12_CONTINUITY_TERMINOLOGY_RUN.md
test "$START_DISPATCH" = true
test "$E01_EXECUTOR_AGENT_ID" != PENDING_BIND
cd "$E01_REPO_ROOT"
test "$(git rev-parse --show-toplevel)" = "$E01_REPO_ROOT"
git cat-file -e "${E01_ACCEPTED_HEAD}^{commit}"
git cat-file -e "${E01_BASE_SHA}^{commit}"
test "$(git rev-parse HEAD)" = "$E01_BASE_SHA"
git merge-base --is-ancestor "$E01_ACCEPTED_HEAD" "$E01_BASE_SHA"

# 显式前驱preflight先于attempt创建；失败时直接停止且不写attempt/receipt。
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-accepted-predecessor \
  --acceptance "$E01_PREV_ACCEPTANCE" \
  --acceptance-sha256 "$E01_PREV_ACCEPTANCE_SHA256" \
  --receipt "$E01_PREV_RECEIPT" \
  --receipt-sha256 "$E01_PREV_RECEIPT_SHA256" \
  --handoff "$E01_PREV_HANDOFF" \
  --handoff-sha256 "$E01_PREV_HANDOFF_SHA256" \
  --attempt-id "$E01_PREV_ATTEMPT_ID" \
  --expected-stage P11 --batch-id "$E01_BATCH_ID" \
  --accepted-head "$E01_ACCEPTED_HEAD" --strict
test "$(uv run --frozen --no-sync --project evaluation/e01 e01-eval control accepted-head --acceptance "$E01_PREV_ACCEPTANCE")" = "$E01_ACCEPTED_HEAD"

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
test "$(git rev-parse --show-toplevel)" = "$E01_REPO_ROOT"
test "$(jq -er '.batch_id' evaluation/e01/frozen/audit/batch_identity.lock.json)" = "$E01_BATCH_ID"
E01_P11_RECEIPT="$E01_PREV_RECEIPT"
E01_P11_HANDOFF="$E01_PREV_HANDOFF"
E01_P12_RECEIPT="$E01_STAGE_DIR/receipt.json"
E01_P12_HANDOFF="$E01_STAGE_DIR/handoff_manifest.json"
E01_ARTIFACT_INDEX="$E01_STAGE_DIR/artifact_index.json"
E01_RECEIPT_INPUT="$E01_STAGE_DIR/receipt_write_input.json"
E01_PRIOR_RECEIPT_INDEX="$E01_STAGE_DIR/prior_accepted_receipts.json"

test "$(jq -er '.accepted_head_sha | select(test("^[0-9a-f]{40}$"))' "$E01_PREV_ACCEPTANCE")" = "$E01_ACCEPTED_HEAD"
test "$(jq -er '.head_sha' "$E01_P11_RECEIPT")" = "$E01_ACCEPTED_HEAD"
test "$(git rev-parse HEAD)" = "$E01_BASE_SHA"
E01_P04_RECEIPT="$(jq -er '.prior_accepted_receipts[] | select(.stage_id == "P04") | .receipt_path' "$E01_P11_RECEIPT")"
E01_P05_RECEIPT="$(jq -er '.prior_accepted_receipts[] | select(.stage_id == "P05") | .receipt_path' "$E01_P11_RECEIPT")"
E01_P06_RECEIPT="$(jq -er '.prior_accepted_receipts[] | select(.stage_id == "P06") | .receipt_path' "$E01_P11_RECEIPT")"
E01_P07_RECEIPT="$(jq -er '.prior_accepted_receipts[] | select(.stage_id == "P07") | .receipt_path' "$E01_P11_RECEIPT")"
E01_P10_RECEIPT="$(jq -er '.prior_accepted_receipts[] | select(.stage_id == "P10") | .receipt_path' "$E01_P11_RECEIPT")"
test -f "$E01_P04_RECEIPT"
test -f "$E01_P05_RECEIPT"
test -f "$E01_P06_RECEIPT"
test -f "$E01_P07_RECEIPT"
test -f "$E01_P10_RECEIPT"
```

双 HEAD 与恢复门禁逐字沿用P02：`NEW`仅`attempt-001/000001`且`ACCEPTED_HEAD=BASE_SHA=current HEAD`；`NEW_AFTER_DISPOSITION`仅连续新attempt的`000001`，`BASE_SHA=current HEAD=closed receipt.head_sha`而`ACCEPTED_HEAD`保持P11锚点；`RESUME_OPEN`只续写无receipt的同一attempt，generation连续且journal证明current HEAD为origin descendant。`NEW|RESUME_OPEN`的disposition两值必须为`NONE`。scope/diff永远从`E01_ACCEPTED_HEAD`计算。

`init-stage-attempt`已写`DISPATCH_BOUND`。随后按P02严格schema依次记录`PREDECESSOR_VERIFIED`、各measure组的`MILESTONE_STARTED/MILESTONE_COMPLETED`、tracked commit后的`HEAD_ADVANCED`；恢复未绑定commit先写`RECOVERED_HEAD_ADVANCE`。receipt前最后事件必须是绑定artifact index、receipt input、prior index路径/hash的`TERMINAL_PREPARED`，receipt后拒绝任何续写。

### 2.2 精确输入和合同

```text
evaluation/e01/contracts/status_contract.v1.json
evaluation/e01/contracts/metric_registry.v1.json
evaluation/e01/contracts/aggregation_contract.v1.json
evaluation/e01/contracts/continuity_term_contract.v1.json
evaluation/e01/contracts/pdf_intake.v1.json
evaluation/e01/contracts/proxy_review_contract.v1.json
evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json
evaluation/e01/provenance/alignment_dependencies.lock.json
evaluation/e01/schemas/seam_point.schema.json
evaluation/e01/schemas/term_occurrence.schema.json
evaluation/e01/schemas/alignment_candidate.schema.json
evaluation/e01/schemas/alignment_result.schema.json
evaluation/e01/schemas/custom_gpt4o_seam_mqm_request_item.v1.schema.json
evaluation/e01/schemas/mqm_auto_anonymous_manifest.v1.schema.json
evaluation/e01/schemas/review_packet.schema.json
evaluation/e01/frozen/source/evaluation_freeze.lock.json
evaluation/e01/frozen/source/term_decisions.normalized.jsonl
evaluation/e01/frozen/source/term_decision_universe.lock.json
evaluation/e01/frozen/source/term_occurrence_universe.lock.jsonl
evaluation/e01/frozen/source/positive_seam_universe.lock.jsonl
evaluation/e01/frozen/source/page_boundary_universe.lock.json
evaluation/e01/frozen/source/scoped_column_truth_universe.lock.json
evaluation/e01/frozen/source/column_transition_universe.lock.json
evaluation/e01/frozen/source/glossary_universe.lock.json
evaluation/e01/frozen/target/artifact_index.lock.json
evaluation/e01/frozen/target/item_universes.lock.json
evaluation/e01/frozen/target/automated_mqm_anonymous_universe.lock.json
.runtime/e01/$E01_BATCH_ID/intake/tracking/**
.runtime/e01/$E01_BATCH_ID/intake/mapping_candidates/**
.runtime/e01/$E01_BATCH_ID/packets/base/**
.runtime/e01/$E01_BATCH_ID/blind/sealed_automated_mqm_map.json
evaluation/e01/reports/$E01_BATCH_ID/ledgers/P11_operand_states.jsonl
evaluation/e01/reports/$E01_BATCH_ID/ledgers/P11_items.jsonl
```

### 2.3 开始前命令

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "$E01_P11_RECEIPT" --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "$E01_P11_RECEIPT" --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt-chain \
  --tip-acceptance "$E01_PREV_ACCEPTANCE" \
  --tip-acceptance-sha256 "$E01_PREV_ACCEPTANCE_SHA256" \
  --from P01 --through P11 --rehash-all \
  --out "$E01_PRIOR_RECEIPT_INDEX"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "$E01_P04_RECEIPT" --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "$E01_P04_RECEIPT" --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "$E01_P05_RECEIPT" --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "$E01_P05_RECEIPT" --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "$E01_P06_RECEIPT" --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "$E01_P06_RECEIPT" --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "$E01_P07_RECEIPT" --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "$E01_P07_RECEIPT" --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "$E01_P10_RECEIPT" --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "$E01_P10_RECEIPT" --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval contracts verify-evaluator-bundle --bundle evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json --rehash-all --expected-handlers 81
uv run --frozen --no-sync --project evaluation/e01 e01-eval source-freeze verify --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" --deny-target-access --rehash-all --strict
PYTHONDONTWRITEBYTECODE=1 python -B evaluation/e01/bootstrap/verify_p01.py --repo-root "$E01_REPO_ROOT" --strict --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval intake verify --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" --require-all-universes --strict
```

任何输入 hash或 universe漂移即停止；P12不得重跑 P07/P10 freeze。

## 3. 固定全集

```text
positive seam source points       = 25（9 page + 16 scoped column）
positive seam arm-items           = 25 × 2 = 50
all page-boundary arm-items       = 73 × 2 = 146
full column-transition arm-items  = C_full × 2
scoped human column arm-items     = 24 × 2 = 48（16 positive + 8 negative，每臂）
term decisions                    = 107
eligible source occurrences       = N_occ
term-occurrence arm-items         = N_occ × 2
glossary-bearing documents        = 8
no-glossary documents             = 4
```

`C_full` 和 `N_occ` 只从 P07/P10 lock 读取。source zero occurrence、nested shadowed、out-of-scope与extraction-failed decision states保留在 source accounting，但不伪造成 eligible occurrence。

P12只终结以下10个 metric IDs：

```text
seam.source_point_resolution_coverage
seam.upstream_capture_confusion
seam.output_completeness_failure_rate
ltcr.cross_page_deterministic
ltcr.document_wide_secondary
glossary.import_row_delivery
glossary.import_occurrence_delivery
glossary.prompt_delivery
glossary.raw_strict_compliance
glossary.final_pdf_strict_compliance
```

alignment proxy、variant compliance与mid-unit rate只生成P14候选，不得在P12终结。

P12必须维护P02的两层ledger，禁止再把同一缺失事实复制到每个handler：

```text
operand_state.v1        key=operand_universe_id × operand_arm_id × canonical_item_id
handler_item_result.v1  key=metric_id × operand_universe_id × operand_key × subtype_id
```

P12只为universe registry指定给P12 terminal-producer的`arm_seam_operands_v1`与`arm_term_occurrence_mappings_v1`写唯一operand state；`positive_source_seams_v1`、`page_boundary_truth_v1`、`column_candidate_truth_v1`、`source_term_occurrences_v1`由P07 terminal生产，`tracking_events_v1`由P10 terminal生产，P12只读引用其canonical path/hash。`P12_operand_states.jsonl`因此只能包含前述两个P12-owned universe。operand状态只可为`AVAILABLE|ARM_UNAVAILABLE|PAGE_MISSING|EXPECTED_TARGET_ITEM_MISSING|SOURCE_POINT_UNRESOLVED|MAPPING_UNRESOLVED|MULTIPLE_PLAUSIBLE|EXTRACTION_FAILED|NOT_ASSESSABLE`。每个metric再写独立handler item，outcome只可为`SCORED|SCORED_FROM_OPERAND_STATE|NO_DEFECT|NOT_SCORED_OPERAND_STATE|OMITTED_BY_CONTRACT|REVIEW_FAILED|RUNTIME_FAILED`；非`AVAILABLE` operand默认是`NOT_SCORED_OPERAND_STATE`并引用`operand_state_path/sha256`，只有P04封闭的seam completeness confirmed-missing分支可以写`SCORED_FROM_OPERAND_STATE`，不得把`PAGE_MISSING`等复制进handler item。

## 4. 接缝解析、捕获与输出完整性

### 4.1 Source point resolution

`seam.source_point_resolution_coverage` 以P07 terminal-produced `positive_source_seams_v1`的25个source point为固定 source分母，P12只写对应handler items与terminal metric row，报告 resolved/unresolved 与 provenance。它只写唯一 `arm_id=upstream_capability, subtype_id=all, stratum_type=overall, stratum_value=all` terminal row，数值为 `resolved/25`，method/scope 为 `DETERMINISTIC/DIAGNOSTIC`。不得读取 target mapping、不得分别写 historical/new，也不得把25条source decision复制成50条判断。每臂 target 映射的成功、missing 和 unresolved 由 `seam.output_completeness_failure_rate` 及对应 item ledger 处理。

### 4.2 Upstream capture confusion：两臂都完整记账

本handler的primary operand分别引用P07 `page_boundary_truth_v1`与`column_candidate_truth_v1`，supporting operand引用P10 `tracking_events_v1`；P12不得重写这三个universe。若某 arm 有可解析的原生 tracking refs：

- page truth：该 arm 的 73 个 page-boundary item全部进入 TP/FP/TN/FN/unmappable；
- scoped human subset：该 arm 的 24 个候选单独报告 16/8 truth 的 confusion，不外推为全语料 specificity。

因此 capture-confusion 的总守恒必须是 `146` page arm-items与 `48` scoped-subset arm-items。`2×C_full` 是完整 column-transition census，只用于第8节 mid-unit candidate accounting；它没有逐项人工 capture truth，不得伪造成 TP/FP/TN/FN。不能只对 positives或只对一个 arm做 capture accounting。历史 arm缺 tracking时整臂固定为 `NOT_EVALUABLE/HISTORICAL_EVIDENCE_NOT_CAPTURED`，但73/24个handler item仍须各自引用冻结truth/tracking operand；PDF表面连续不能反推出内部capture。

`seam.upstream_capture_confusion`必须严格生成 P02 注册的三个 subtype terminal rows，不能使用`subtype_id=all`：

| `subtype_id` | 固定全集与主值 |
| --- | --- |
| `page_boundary` | 每臂73项（9正、64负）；`value=TP_page/(TP_page+FN_page)` |
| `column_candidate` | 每臂24项 candidate-conditioned（16正、8负）；`value=TP_column/(TP_column+FN_column)` |
| `pooled` | 每臂把前两行原子计数相加，共97项（25正、72负）；`value=(TP_page+TP_column)/(TP_page+FN_page+TP_column+FN_column)` |

三行都必须保存各自的TP/FP/TN/FN/unmappable、precision、specificity和mapping coverage；`column_candidate`及 pooled 中的栏字段名必须含`candidate_conditioned`。pooled必须由两套冻结 item的原子计数求和，不能平均前两行百分比。任一正例分母为0时唯一合法终态为`NOT_APPLICABLE/NO_DENOMINATOR`。不得为precision/recall临时创建metric ID，也不得创建这三个值之外的capture subtype。

### 4.3 Positive seam output completeness

`seam.output_completeness_failure_rate` 的批次operand全集固定为50，每臂各绑定自己的25个`arm_seam_operands_v1` slot，不得创建未登记的cross-arm terminal row。先由P12写唯一operand state：

- target PDF 可用且冻结member在唯一限定window内被证明缺失：`operand_status=EXPECTED_TARGET_ITEM_MISSING,reason_code=EXPECTED_UNIT_ABSENT`；expected page被证明不存在：`operand_status=PAGE_MISSING,reason_code=EXPECTED_PAGE_ABSENT`；两者都是confirmed completeness failure，细分的`member_missing`只能进入evidence subtype；
- 整份document-arm target PDF缺失、损坏或身份冲突：`operand_status=ARM_UNAVAILABLE`；不能把同document的slot伪造为confirmed member failure；
- 完整且唯一映射→`AVAILABLE`；source point unresolved→`SOURCE_POINT_UNRESOLVED`；target mapping unresolved→`MAPPING_UNRESOLVED`；extractor无法形成operand→`EXTRACTION_FAILED`。evaluator自身崩溃不改operand，而使对应handler item=`RUNTIME_FAILED`、metric=`FAILED/EVALUATOR_RUNTIME_ERROR`。

每个slot的handler item：operand=`AVAILABLE`时写`SCORED,failure_i=0`；operand=`EXPECTED_TARGET_ITEM_MISSING|PAGE_MISSING`时按P04封闭公式写`SCORED_FROM_OPERAND_STATE,failure_i=1,quality_outcome=FAIL`；`SOURCE_POINT_UNRESOLVED|MAPPING_UNRESOLVED|MULTIPLE_PLAUSIBLE|EXTRACTION_FAILED|NOT_ASSESSABLE|ARM_UNAVAILABLE`才写`NOT_SCORED_OPERAND_STATE`并引用唯一row。令`S(a,s)`为arm `a` 在stratum `s`的冻结eligible slots；`S(a,overall)=25`，document/direction的`S`只能是各自实际归属slot数，绝不能重复用25。对每个合法stratum，`failed=EXPECTED_TARGET_ITEM_MISSING+PAGE_MISSING`、`unknown=SOURCE_POINT_UNRESOLVED+MAPPING_UNRESOLVED+MULTIPLE_PLAUSIBLE+EXTRACTION_FAILED+NOT_ASSESSABLE+ARM_UNAVAILABLE`，主值和界限固定为：

```text
eligible = |S(a,s)|
lower_bound = failed / eligible
upper_bound = (failed + unknown) / eligible
coverage = (eligible - unknown) / eligible
```

`eligible=0`命中`NOT_APPLICABLE/NO_CASE`；若某document-arm只有`ARM_UNAVAILABLE`且没有任何可评分target，该document row为`NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE`。direction/overall从所属slot的原子计数求和；每臂overall必须恰好25，两臂总和恰好50，unknown不得暗算成pass。

可用target内被证明的member/page缺失是质量结果：operand分别写`EXPECTED_TARGET_ITEM_MISSING`/`PAGE_MISSING`，handler item写`SCORED_FROM_OPERAND_STATE,failure_i=1,quality_outcome=FAIL`；聚合按固定eligible分母计confirmed failure，metric execution仍可`SUCCESS/NONE`并报告coverage。`ARM_UNAVAILABLE`是operand不可用而非可证member failure；只有handler evaluator异常才为`FAILED/EVALUATOR_RUNTIME_ERROR`。

## 5. 固定三路 alignment 与 LTCR

P04 的内部候选记录使用`evaluation/e01/schemas/alignment_candidate.schema.json`；P12 canonical result只能使用P04冻结的`evaluation/e01/schemas/alignment_result.schema.json`，不得拿 candidate schema校验terminal result。每个result写入唯一 canonical文件`.runtime/e01/$E01_BATCH_ID/candidates/alignment/alignment_results.jsonl`，同目录`.runtime/e01/$E01_BATCH_ID/candidates/alignment/manifest.lock.json`保存row count、固定universe hash、result SHA、`alignment_result.schema.json` SHA和P04 contract SHA；两者hash都必须进入 P12 handoff。P12 item ledger只引用 candidate/result ID、对应schema hash和evidence hash，不复制第三套schema。

result row必须`additionalProperties=false`且字段精确为：

```text
schema_version,batch_id,source_item_id,source_item_type,arm_id,document_id,direction
source_anchors[]
operand_universe_id,operand_key,operand_state_path,operand_state_sha256
tracking,candidate_windows[],selected_candidate_id,mapping_outcome,omission_state
evidence_refs[],contract_hash,row_sha256
```

每条term alignment result的`operand_universe_id`必须逐字为`arm_term_occurrence_mappings_v1`，`operand_key/path/sha256`必须引用P12对该`source occurrence × arm`写的唯一canonical row。source occurrence本身只通过supporting `source_term_occurrences_v1` path/hash进入evidence refs，不得另造`term_occurrences_v1`。seam alignment result则引用`arm_seam_operands_v1`；两类result都不得把tracking row复制为新operand。

每个`source_anchors[]`元素恰含`member_ref,source_sentence_id,source_char_span,source_text_nfkc_sha256,source_context_sha256`；其中`source_char_span`恰含`paragraph_raw_start_0b,paragraph_raw_end_0b_exclusive,sentence_nfkc_start_0b,sentence_nfkc_end_0b_exclusive`，禁止用泛化`start/end`或用一个sentence/context hash代表多个seam members。term row恰有一个anchor；seam row按frozen member顺序逐一列全。tracking、candidate window及其他枚举/子字段逐字由该schema验证，数组按P04稳定key排序且元素唯一。

### 5.1 Aligner不可替换

对每个 `term occurrence × arm` 使用 P04固定依赖 `SimAlign + xlm-roberta-base`，分别运行：

```text
simalign==0.4
simalign source archive sha256=7010699c15987a102860df136ca6b2fd761401b06e8df6138e2033f560bb4039
transformers==4.44.2
tokenizers==0.19.1
sentencepiece==0.2.0
torch==2.4.1
model=FacebookAI/xlm-roberta-base
model revision=e73636d4f797dec63c3081bb6ed5c7b0bb3f2089
inter
mwmf
itermax
```

实际wheel/model-file hash必须同时匹配 `alignment_dependencies.lock.json`；运行时 `local_files_only=true`。包版本、模型 revision、normalization和参数必须与 `continuity_term_contract.v1.json` 一致。不能解析floating model revision，不能删掉某一路、换成单一路高置信阈值、共同子串或规定译法搜索。

预分词保留raw char offsets，并按优先级使用：Han/Hiragana/Katakana/Hangul单code point；Unicode letter run（可含内部apostrophe/hyphen）；Unicode number run（可含内部decimal/group separator）；其他每个非separator、非control code point单独成token。source/target规则相同；不用jieba、stemming或LLM segmentation。任一method的subword pair相连即折叠为对应lexical-token pair，重复pair去重。

只有同时满足以下条件才是 `AUTOMATIC_UNIQUE`：

1. `inter`、`mwmf`、`itermax` 各自给出非空 target lexical-token set；
2. 三个 set完全相同，且target token indexes形成一个连续span；
3. 三种方法中该span每个target token都只连接当前occurrence的source tokens；
4. 同一source sentence中的其他occurrence不占用该target span；
5. 在同一source sentence内，以occurrence和candidate target spans建立二部图，边权为`inter/mwmf/itermax`三种方法对该occurrence/span支持的lexical edge去重总数；只接受总权重最大的full one-to-one assignment，若不存在full assignment或最优assignment不唯一则进入proxy，禁止以lexical/index顺序打破tie；
6. target lexical span到PDF char span/region唯一；重复text layer、相同文本多区域或多页命中一律进入proxy；
7. occurrence context hash与P10 mapping candidate一致。

其余情况进入 P14 alignment packet，不能由执行者自行挑一个 aligner结果。

### 5.2 `2×N_occ` occurrence 的互斥 accounting

每个occurrence arm-item先在`arm_term_occurrence_mappings_v1`恰好写一个operand state，并引用P07 `source_term_occurrences_v1`作supporting source truth；九桶互斥且总和必须等于`2×N_occ`：

```text
AVAILABLE
EXPECTED_TARGET_ITEM_MISSING
ARM_UNAVAILABLE
PAGE_MISSING
SOURCE_POINT_UNRESOLVED
MAPPING_UNRESOLVED
MULTIPLE_PLAUSIBLE
EXTRACTION_FAILED
NOT_ASSESSABLE
```

同一alignment result的`mapping_outcome`另且只能取`AUTOMATIC_UNIQUE|NEEDS_PROXY_ALIGNMENT|MAPPING_UNRESOLVED|EVIDENCE_NOT_AVAILABLE`，它不能代替operand state。一致性固定为：`AUTOMATIC_UNIQUE`必须有non-null selected candidate且operand=`AVAILABLE`，对应LTCR handler item=`SCORED`；`NEEDS_PROXY_ALIGNMENT`不得选择candidate，两个以上同级合法候选的operand=`MULTIPLE_PLAUSIBLE`，仅T3候选但证据不足为`NOT_ASSESSABLE`；没有可升级候选/必要ref时operand=`MAPPING_UNRESOLVED`。source anchor未解析为`SOURCE_POINT_UNRESOLVED`；source extractor有审计证据的单项失败为`EXTRACTION_FAILED`。aligner/evaluator合同执行崩溃不改已有operand row，受影响handler item写`RUNTIME_FAILED`。

`PAGE_MISSING`用于target artifact可用但occurrence所属expected page不存在；`EXPECTED_TARGET_ITEM_MISSING`只用于该page存在且occurrence所需expected target unit被证明缺失；整个document-arm target不可用必须是`ARM_UNAVAILABLE`。所有非AVAILABLE occurrence的LTCR/glossary handler item均为`NOT_SCORED_OPERAND_STATE`并引用该row。aligner无唯一结果、疑似omitted或paraphrased时按上段进入proxy/mapping状态并携带candidate reason，P12不提前写`OMITTED`；canonical P12 result的`omission_state`最多为`OMISSION_CANDIDATE`，只有P14自己的immutable裁定ledger可写`PROXY_CONFIRMED_OMITTED`。

### 5.3 LTCR

deterministic primary 只使用 `AUTOMATIC_UNIQUE` 中同一 `document_id × term_id` 且 source page不同的可靠 occurrence无序对；document-wide secondary可包含同页pair，但必须使用独立 registry metric，不能混入跨页主分母。每个term的`k<2`只表示该term没有pair，不得伪造0。

两个 terminal handler都使用 **pair micro**：`ltcr.cross_page_deterministic` 在每个合法stratum内以全部跨source-page可靠pair的`equal_pairs/reliable_pairs`为主值；`ltcr.document_wide_secondary` 以全部同文档可靠pair的`equal_pairs/reliable_pairs`为主值。term macro、lower/upper bound与occurrence/term coverage是强制 secondary fields，不得替代terminal value。document row保存本document原子pair counts；direction/overall从document的原子counts求和，禁止平均百分比。

在先排除`ARM_UNAVAILABLE`、mapping/evidence不可评和evaluator failure等typed分支后，若某合法stratum的`reliable_pairs=0`，唯一零分母终态是`NOT_APPLICABLE/NO_DENOMINATOR`，value/numerator/denominator均为null；不得写0或使用其他零分母reason。

含 `NEEDS_PROXY_ALIGNMENT` 等 unknown occurrence的 pair进入 lower/upper bound 与待 P14 ledger；P12不得把 unknown当 unequal或从分母删除。P14完成 alignment后再生成 Agent-proxy LTCR终态。

## 6. 人工 glossary 四层证据

证据顺序固定为 import → prompt delivery → raw response → final PDF region。后层存在不能倒推出前层。

strict normalization 固定为 Unicode NFKC、删除 soft hyphen、合并布局换行与连续空白；英文比较额外 casefold，同时保留词汇内容、词序与标点。禁止 stemming、语义相似、共同子串或任一 prescribed-target fuzzy search。超出 strict 的词形、别名或排版变体只能进入 P14 variant packet。

### 6.1 新臂的 107 row import accounting

每个人工 glossary row恰好属于：

```text
LOADED
REJECTED_BY_LOADER
NOT_ATTEMPTED_BEFORE_PROCESS_TERMINATION
REQUIRED_EVIDENCE_MISSING
EVALUATOR_RUNTIME_FAILED
```

五桶互斥，总和等于 107。不能只报 `loaded + rejected`；如果进程在 loader之前终止，必须是 not-attempted，而不是 rejected；若预期 loader evidence应存在却丢失，必须是 evidence missing。

occurrence-level import、prompt delivery、raw strict以 `N_occ` new-arm occurrences为固定分母；PDF strict则在historical/new两臂各自使用同一`N_occ` source occurrence分母。各层分别使用互斥状态：

```text
SATISFIED
NOT_SATISFIED
NOT_ATTEMPTED
EVIDENCE_MISSING
MAPPING_UNRESOLVED
EXPECTED_TARGET_ITEM_MISSING
PAGE_MISSING
ARM_UNAVAILABLE
EVALUATOR_RUNTIME_FAILED
```

prompt只读实际 tracking request；raw strict只读实际LLM output；PDF strict只查已锁定 occurrence region。禁止由 loader成功推断 prompt送达，禁止全 PDF反搜规定译法，禁止先看 prescribed target再改变 alignment。

这些loader/evidence labels只写专用accounting field，不能当成P02 handler `item_outcome`。`LOADED/SATISFIED/NOT_SATISFIED/REJECTED_BY_LOADER`在所引用operand为`AVAILABLE`时映射为handler `SCORED`；`NOT_SATISFIED`与loader rejection另写`quality_outcome=FAIL`。`MAPPING_UNRESOLVED|EXPECTED_TARGET_ITEM_MISSING|PAGE_MISSING|ARM_UNAVAILABLE|NOT_ASSESSABLE`只能出现在相应universe的operand row，handler统一写`NOT_SCORED_OPERAND_STATE`；`EVALUATOR_RUNTIME_FAILED`只映射handler `RUNTIME_FAILED`。因document-arm在该层前终止的`NOT_ATTEMPTED*`引用target-document `ARM_UNAVAILABLE`，不得复制为handler outcome。

缺 sidecar/trace 不能统一归为一个状态，必须按下列互斥顺序决策并保存 capability/attempt evidence：

1. document-arm target整体不可用或运行在该层前终止：operand=`ARM_UNAVAILABLE`、handler=`NOT_SCORED_OPERAND_STATE`、metric=`NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE`；
2. historical arm的旧运行本来可能支持该证据、但当时没有采集且无法追溯：引用P10已冻结的`tracking_events_v1/NOT_ASSESSABLE`，P12 mapping operand按合同predicate写`NOT_ASSESSABLE`，handler=`NOT_SCORED_OPERAND_STATE`、metric=`NOT_EVALUABLE/HISTORICAL_EVIDENCE_NOT_CAPTURED`；
3. 对`seam.upstream_capture_confusion`且仅对该handler，P08/P10双证据probe证明tracking capability不存在时，必须引用P10 terminal-produced `tracking_events_v1/NOT_ASSESSABLE`而不是由P12重写；handler=`NOT_SCORED_OPERAND_STATE`、metric=`UNSUPPORTED/CAPABILITY_ABSENT`。若capability存在，historical sidecar缺失用第2项，new required tracking缺失用第4项。不得凭“文件没找到”推断capability absent；
4. `glossary.prompt_delivery`与`glossary.raw_strict_compliance`使用P02冻结TGT profile，不允许`UNSUPPORTED`。无论是代码probe证明纯上游不暴露该trace，还是new成功运行却缺失/损坏/schema不合，都引用P10 `tracking_events_v1/NOT_ASSESSABLE`，并为相应P12 `arm_term_occurrence_mappings_v1`写合同决定的`NOT_ASSESSABLE`；handler=`NOT_SCORED_OPERAND_STATE`，按`required_new_evidence_missing` predicate写metric=`FAILED/REQUIRED_EVIDENCE_MISSING`。不得借用SEAM_CAPTURE profile，也不得反向修改P10 tracking state；
5. evaluator/adapter自身异常：既有operand不改，handler=`RUNTIME_FAILED`、metric=`FAILED/EVALUATOR_RUNTIME_ERROR`。

上述分支优先于 glossary 数值聚合；不得把 historical absence 写成 capability absent，也不得把 successful new run 的 required evidence 缺失降级为 unknown coverage。

4份无glossary文档没有虚构row/occurrence attempt；它们命中`eligible_count_zero`，在new-only glossary metric的document stratum写`NOT_APPLICABLE/NO_CASE`。这与8份glossary文档内真实row因进程提前终止而产生的`NOT_ATTEMPTED*` accounting严格区分。

在 document-arm 可用且未触发`FAILED/UNSUPPORTED/NOT_EVALUABLE`分支时，P12 五个 glossary terminal handler 的主值不能自由选择：

记 `G_rows(d)` 为P07在文档`d`冻结的人工glossary row数，八份term-bearing文档之和必须为107；记`G_occ(d)`为同文档冻结eligible occurrence数，全部文档之和为`N_occ`。document stratum使用本document的`G_rows(d)`或`G_occ(d)`；direction stratum把该方向下document的原子numerator和eligible count求和；overall再对两方向原子counts求和。因此只有overall的row denominator固定为107，只有occurrence类overall denominator固定为`N_occ`。禁止在每个document或direction row重复使用107/`N_occ`，也禁止平均document百分比。

| handler | 固定 terminal 计算 |
| --- | --- |
| `glossary.import_row_delivery` | new arm：document denominator=`G_rows(d)`，direction/overall按原子counts求和且overall恰为107；明确parser reject、not attempted、evidence missing都不是accepted；另报`scored_rows,unknown_rows,coverage=scored/eligible`，禁止改成`accepted/scored_rows`。 |
| `glossary.import_occurrence_delivery` | new arm：所属exact row被接受为1、明确拒绝/缺行为0、证据不可读为unknown；document denominator=`G_occ(d)`，direction/overall求和且overall为`N_occ`。 |
| `glossary.prompt_delivery` | new arm：实际occurrence request中解码后的source/target code-point序列与人工row完全相等为1、明确不含为0、payload未暴露或映射不唯一为unknown；各stratum denominator按`G_occ(d)`原子求和，overall为`N_occ`。 |
| `glossary.raw_strict_compliance` | new arm：独立raw alignment span strict-equal为1、可判不等/omitted为0、raw未暴露或映射不唯一为unknown；各stratum denominator按`G_occ(d)`原子求和，overall为`N_occ`。 |
| `glossary.final_pdf_strict_compliance` | historical/new分别计算：独立限定PDF span strict-equal为1、可判不等/omitted为0、target/PDF/mapping不可用为missing/unknown；各臂各stratum denominator按`G_occ(d)`原子求和，overall为`N_occ`。 |

五个 P12 glossary handler 的共同主公式为`numerator=accepted_or_compliant_count`、`denominator=all_frozen_eligible_rows_or_occurrences`、`value=numerator/denominator`，不是 scored-only fraction。unknown/不可观察项不加numerator，也不从固定denominator删除；另报`scored_count,unknown_count,coverage=scored/eligible,observable_only_fraction=accepted_or_compliant/scored`，最后一项仅作secondary。整个目标arm unavailable时相关row为`NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE`且 value/numerator/denominator均null；new required evidence缺失触发前述`FAILED/REQUIRED_EVIDENCE_MISSING`，不能以unknown零贡献掩盖协议失败。raw与PDF证据及分数绝不互填。direction/overall从document原子counts求和，禁止平均文档百分比。

### 6.2 历史臂

P02 registry只允许 `glossary.import_row_delivery`、`import_occurrence_delivery`、`prompt_delivery`、`raw_strict_compliance` 和 P14的 `raw_variant_compliance` 使用 `arm_id=new`。因此历史 arm不生成这些逻辑键；这不是漏行，也不能伪造 107 次 delivery尝试。

历史 arm只对 registry明确允许两臂的 `glossary.final_pdf_strict_compliance` 生成 P12 terminal row；该行只能解释为目标区域对规定译法的绝对诊断，`final_pdf_variant` 留 P14。当前81-handler registry没有单独登记 `passive_prescribed_target_match`，所以本批明确禁止创建该ID，也禁止借用 import/prompt/raw ID；不能称 delivery intervention effect。

## 7. P14 候选 packet：必须晚于 deterministic alignment

顺序不可交换：

1. 完成三路 alignment；
2. 写入并重哈希 deterministic alignment ledger；
3. 为 `NEEDS_PROXY_ALIGNMENT` 生成匿名 alignment packet；packet不得含 prescribed target、glossary状态、arm、路径、模型或另一个候选答案；
4. 只有 alignment ledger hash锁定后，才能为 strict mismatch创建 term-variant/compliance packet；该 packet可含规定译法和已锁定 target span；
5. mid-unit semantic候选使用独立 packet family；
6. 每个 packet manifest明确 `consumer_stage=P14`、packet/schema/prompt hash和 source universe item ID。

P12只生成 packet，不创建 A/B/C、不代批、不写 proxy verdict。P14必须消费这些精确 packet hashes；P14不得自行重跑或改变 alignment。

### 7.1 P13 自动 MQM 的匿名 operand 冻结

P13 的自动 judge 不能读取真实`arm_id`、真实`document_id`、真实 seam item ID或 sealed map。P10 已冻结独立的`automated_mqm_anonymous` universe（25 seams×2 arms=50）及 bijective sealed map。P12 必须在 P12 deterministic item ledger 已写入并 hash-lock 后，由 P04冻结的`measure seams`命令调用 P05冻结的匿名 operand serializer，受控读取`.runtime/e01/$E01_BATCH_ID/blind/sealed_automated_mqm_map.json`，把 public 50 anonymous IDs与 P12 completeness/mapping state作一对一 join，生成：

```text
.runtime/e01/$E01_BATCH_ID/candidates/mqm_auto/anonymous_request_items.lock.jsonl
.runtime/e01/$E01_BATCH_ID/candidates/mqm_auto/manifest.lock.json
```

manifest 必须恰有50个 P10-origin `anonymous_packet_id`，且ID集合逐字等于`evaluation/e01/frozen/target/automated_mqm_anonymous_universe.lock.json`。每行严格命中P05 request-item schema的一个`oneOf`分支：

- request-eligible row恰含`schema_version,anonymous_packet_id,eligibility=ELIGIBLE,operand_state_commitment_sha256,source_language,target_language,complete_source_unit,source_left_context,source_right_context,target_window,source_character_offsets,target_character_offsets,deterministic_completeness_status,source_packet_sha256,target_packet_sha256`；
- 固定不可提交row恰含`schema_version,anonymous_packet_id,eligibility=NOT_SUBMITTED_FIXED_REASON,operand_state_commitment_sha256,not_submitted_reason,source_packet_sha256,target_packet_sha256`，不含任何text/offset字段；`not_submitted_reason`只能取`SOURCE_POINT_UNRESOLVED|ARM_UNAVAILABLE|PAGE_MISSING|EXPECTED_TARGET_ITEM_MISSING|MAPPING_UNRESOLVED|MULTIPLE_PLAUSIBLE|EXTRACTION_FAILED|NOT_ASSESSABLE`。它只是匿名packet对canonical operand state的承诺/路由字段，不是handler item outcome。member/window缺失映射为`EXPECTED_TARGET_ITEM_MISSING`，`member_missing`只能留作evidence subtype；同级tie保留`MULTIPLE_PLAUSIBLE`，证据不可用保留`NOT_ASSESSABLE`，P12 extractor失败保留`EXTRACTION_FAILED`，均不得改写P12 canonical operand row。

noneligible row不得伪造空target request。所有公开记录禁止包含 direction、真实 arm、真实 document/item ID、路径、历史/新标签、glossary状态、模型来源或另一臂答案。serializer不得输出映射、不得把真实 key写入manifest/log/argv；P12执行者与主控只验 sealed-map hash/commitment。P13只消费这个匿名 request-items/manifest和public universe，不再读取 P12 real-ID ledger来构造请求。

同目录`manifest.lock.json`必须通过`evaluation/e01/schemas/mqm_auto_anonymous_manifest.v1.schema.json`且`additionalProperties=false`，字段恰为：

```text
schema_version,batch_id,producer_command_id
items_path,items_sha256,row_count
public_anonymous_universe_path,public_anonymous_universe_sha256,public_universe_commitment_sha256
continuity_term_contract_sha256,request_item_schema_sha256,manifest_schema_sha256
eligible_count,fixed_non_submission_count
ordered_anonymous_packet_ids_sha256,eligibility_partition_sha256,one_to_one_accounting_sha256
manifest_body_sha256
```

常量为`schema_version=mqm_auto_anonymous_manifest.v1`、`producer_command_id=measure.seams.v1`、`row_count=50`，且两类count之和为50。items/public-universe path必须是本节两个canonical path。三个集合hash分别对按anonymous ID UTF-8 byte lexical排序后的RFC8785 JCS数组计算：ID数组；`{anonymous_packet_id,eligibility,operand_state_commitment_sha256,not_submitted_reason_or_null,source_packet_sha256,target_packet_sha256}`数组；exact join的`{anonymous_packet_id,public_packet_commitment,request_row_sha256}`数组。`manifest_body_sha256`对删除自身字段后的整个manifest RFC8785 JCS bytes计算；完整文件SHA只由artifact index保存，禁止自引用。manifest不得含真实身份或sealed map bytes。

该操作不是模型评价、不发 API、不产生 P13 verdict。50项中不可提交原因也必须以 anonymous ID保留；manifest 缺项、重复、泄漏或与 P10 anonymous ID集合不等时 P12 为 protocol failure，不能开启 P13。

## 8. Mid-unit page/column candidates

对两臂的146 page-boundary与`2×C_full` column-boundary全集，P12复用对应canonical operand state，并为P14生成deterministic-assessable/needs-proxy候选视图。可用target/page内被证明缺失的boundary member是operand `EXPECTED_TARGET_ITEM_MISSING`；target artifact可用但expected page缺失为`PAGE_MISSING`；整份document-arm target不可用为`ARM_UNAVAILABLE`；evaluator失败是P12候选handler/runtime证据，不得写进operand state。rate最终分母为determinable eligible boundaries，同时报告determinable/all frozen coverage。P12只写deterministic evidence和P14 packet，不提前写Agent结论。

## 9. Metric terminal row 与 stratum 合法性

每个 P12 metric terminal row必须使用 P02精确字段：

```text
metric_id
arm_id
subtype_id
stratum_type
stratum_value
contract_hash
```

其中逻辑唯一键是 `metric_id × arm_id × subtype_id × stratum_type × stratum_value`；`contract_hash` 不属于键，但为必填 provenance，且必须等于本 batch 唯一冻结的 P06 contract bundle hash。旧 hash row必须被 verifier拒绝。

`arm_id` 只能是 `historical`、`new`、`cross_arm` 或 `upstream_capability`；`subtype_id` 使用 registry枚举或 `all`。本阶段只使用 registry为P12声明的`document`、`direction`、`overall`三类`stratum_type`；direction值只能是`en_to_zh`或`zh_to_en`，overall的`stratum_value=all`。

逐handler合法键如下；这张表优先于任何概括句，少行、多行或跨臂复制都为protocol failure：

| handler | allowed arms | subtype | strata |
| --- | --- | --- | --- |
| `seam.source_point_resolution_coverage` | `upstream_capability`且仅此一臂 | `all` | `overall=all`且仅此一行 |
| `seam.upstream_capture_confusion` | `historical,new` | `page_boundary,column_candidate,pooled` | `document,direction,overall` |
| `seam.output_completeness_failure_rate` | `historical,new` | `all` | `document,direction,overall` |
| `ltcr.cross_page_deterministic` | `historical,new` | `all` | `document,direction,overall` |
| `ltcr.document_wide_secondary` | `historical,new` | `all` | `document,direction,overall` |
| `glossary.import_row_delivery` | `new` | `all` | `document,direction,overall` |
| `glossary.import_occurrence_delivery` | `new` | `all` | `document,direction,overall` |
| `glossary.prompt_delivery` | `new` | `all` | `document,direction,overall` |
| `glossary.raw_strict_compliance` | `new` | `all` | `document,direction,overall` |
| `glossary.final_pdf_strict_compliance` | `historical,new` | `all` | `document,direction,overall` |

补充规则：

- source-point resolution只消费source operand，不读取target mapping，不得生成historical/new复制行；
- capture、completeness和两个deterministic LTCR不得使用`upstream_capability`或`cross_arm`；
- `seam.upstream_capture_confusion`严格使用三个注册subtype；其余P12 terminal均为`subtype_id=all`。cross-page与document-wide使用两个既有metric ID，不创建subtype；
- `raw_variant_compliance`、`final_pdf_variant_compliance`、Agent-proxy LTCR/alignment及两个 mid-unit rate的 execution stage是 P14；P12只生成候选item与packet，不能提前写这些 terminal metric rows；
- 每个合法 arm至少有 overall row，并严格按 registry产生 document、direction、overall 三类 strata；P12 不登记其他 stratum；
- 无证据或无case也必须写合法 terminal row，不能静默缺行；
- 整份document-arm target因P09 data failure不可用时，canonical operand=`ARM_UNAVAILABLE`、各handler item=`NOT_SCORED_OPERAND_STATE,quality_outcome=NOT_JUDGED`；以target文本为operand的seam/LTCR/glossary document row均为`NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE`。只有target artifact可用且expected member/page被证明缺失时，canonical operand分别为`EXPECTED_TARGET_ITEM_MISSING`/`PAGE_MISSING`，completeness handler item写`SCORED_FROM_OPERAND_STATE,failure_i=1,quality_outcome=FAIL`，方可计入confirmed failure；
- 严格不一致、术语不遵从、接缝不完整等可测质量损失写 `quality_outcome=FAIL`，metric execution仍可 `SUCCESS`；
- registry未允许某组合时 `BLOCKED_PLAN_AMBIGUITY`，不得修改 P02。

## 10. 工具与 fork 策略

- seam/tracking/occurrence/LTCR/glossary/mid-unit及P05 anonymous MQM operand serializer的immutable object registry值均保持`tool_strategy=NEW_IMPLEMENTATION`；这是P04/P05创建并经P06 bundle验收的实现来源。本阶段每个对象只追加`stage_id=P12,stage_action=EXECUTE_FROZEN_IMPLEMENTATION,evidence_refs[]`，不得把“此阶段复用”误写成新的`REUSE_UNCHANGED` strategy；
- SimAlign/XLM-R对象保持`tool_strategy=PINNED_DEPENDENCY`，P12的stage action逐字为`CALL_UNCHANGED`，不fork，严格三路consensus；
- P10 mapping/blind artifacts只读消费，stage action=`CONSUME_READ_ONLY`；
- P06 packet sanitizer/schema verifier执行冻结实现，其object strategy不得被P12覆写；
- P05 anonymous serializer只把P10 anonymous IDs与已锁P12 operand evidence作受控join，不运行judge、不fork；其object strategy仍为`NEW_IMPLEMENTATION`，P12 action仍为`EXECUTE_FROZEN_IMPLEMENTATION`；
- BabelDOC tracking producer对象保持`READ_ONLY_REFERENCE`，P12 action=`CONSUME_READ_ONLY`；adapter只读，不补trace；
- `tools/eval_report.py`、功能项目 LTCR/HITL工具：`DO_NOT_FORK`；
- 不调用翻译、自动 MQM、reviewer或任何外部 API；不解盲。

## 11. 执行命令

以下命令必须已在 P04/P06 handoff 的 command manifest中冻结：

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval measure seams --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" --frozen-only
uv run --frozen --no-sync --project evaluation/e01 e01-eval measure term-alignment --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" --frozen-only
uv run --frozen --no-sync --project evaluation/e01 e01-eval measure ltcr --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" --subset deterministic --frozen-only
uv run --frozen --no-sync --project evaluation/e01 e01-eval measure glossary --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" --strict-only --frozen-only
uv run --frozen --no-sync --project evaluation/e01 e01-eval measure mid-unit --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" --candidates-only --frozen-only
uv run --frozen --no-sync --project evaluation/e01 e01-eval metrics verify-group --batch-id "$E01_BATCH_ID" --group continuity_terminology --require-candidate-ledgers
```

任何命令缺失或hash不符即停止；P12不补实现。

## 12. 输出与 accounting

```text
evaluation/e01/reports/$E01_BATCH_ID/ledgers/P12_operand_states.jsonl
evaluation/e01/reports/$E01_BATCH_ID/ledgers/P12_items.jsonl  # schema=handler_item_result.v1
evaluation/e01/reports/$E01_BATCH_ID/ledgers/P12_metrics.jsonl
evaluation/e01/reports/$E01_BATCH_ID/seam_capture_and_completeness.json
evaluation/e01/reports/$E01_BATCH_ID/ltcr_deterministic.json
evaluation/e01/reports/$E01_BATCH_ID/glossary_strict_evidence.json
.runtime/e01/$E01_BATCH_ID/candidates/alignment/**
.runtime/e01/$E01_BATCH_ID/candidates/alignment/alignment_results.jsonl
.runtime/e01/$E01_BATCH_ID/candidates/alignment/manifest.lock.json
.runtime/e01/$E01_BATCH_ID/candidates/term_variant/**
.runtime/e01/$E01_BATCH_ID/candidates/mid_unit/**
.runtime/e01/$E01_BATCH_ID/candidates/P14_packet_manifest.json
.runtime/e01/$E01_BATCH_ID/candidates/mqm_auto/anonymous_request_items.lock.jsonl
.runtime/e01/$E01_BATCH_ID/candidates/mqm_auto/manifest.lock.json
$E01_P12_RECEIPT
$E01_P12_HANDOFF
$E01_ARTIFACT_INDEX
$E01_RECEIPT_INPUT
$E01_PRIOR_RECEIPT_INDEX
```

必须证明：

```text
25 source seams = resolved + unresolved
50 arm-seam operand states = available + mutually-exclusive failure/unknown buckets
146 page-boundary arm-items = per-arm TP/FP/TN/FN/unmappable/evidence-missing
2×C_full column arm-items = deterministic + needs-proxy + not-assessable + expected-target-item-missing + page-missing + arm-unavailable + runtime-failed
48 scoped column arm-items = per-arm scoped confusion buckets
2×N_occ `arm_term_occurrence_mappings_v1` = nine canonical operand-state buckets，且mapping-outcome consistency全部通过
107 new-arm glossary rows = loaded + rejected + not-attempted + evidence-missing + runtime-failed
N_occ new-arm import-occurrence/prompt/raw-strict handler items per layer = scored + not-scored-operand-state + runtime-failed，并各自引用唯一operand
2×N_occ final-PDF-strict handler items = scored + not-scored-operand-state + runtime-failed across historical/new
all frozen page/column boundaries×2 = deterministic + needs-proxy + not-assessable + expected-target-item-missing + page-missing + arm-unavailable + runtime-failed
P14 packet IDs = exactly all needs-proxy candidate IDs, with no extras
P13 anonymous operand IDs = exactly P10's 50 anonymous seam packet IDs, with no real-ID/arm leaks
```

每个 registry中 `execution_stage=P12` 的 handler及所需 arm/subtype/stratum恰有 terminal row；P14-owned metrics只有候选 ledger/packet且不能提前终结。不允许 `SKIPPED`、未登记 metric ID 或互相重叠的主 accounting bucket。

## 13. 验收、receipt 与停止

执行者运行：

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval metrics verify-group --batch-id "$E01_BATCH_ID" --group continuity_terminology --require-candidate-ledgers
uv run --frozen --no-sync --project evaluation/e01 e01-eval ledger check-accounting --batch-id "$E01_BATCH_ID" --stage P12
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy verify-packet-base --batch-id "$E01_BATCH_ID" --deny-prescribed-target-in-alignment --deny-arm-leaks
uv run --frozen --no-sync --project evaluation/e01 e01-eval contracts verify-evaluator-bundle --bundle evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json --rehash-all --expected-handlers 81
uv run --frozen --no-sync --project evaluation/e01 e01-eval source-freeze verify --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" --deny-target-access --rehash-all --strict
PYTHONDONTWRITEBYTECODE=1 python -B evaluation/e01/bootstrap/verify_p01.py --repo-root "$E01_REPO_ROOT" --strict --rehash-all
```

先以`eval(e01): run continuity and terminology measurements`提交允许的去敏tracked ledgers/report，随即用P02 journal producer写`HEAD_ADVANCED`；此后不得再改变tracked HEAD。report或immutable runtime manifest必须保存所有handler/stratum status、两层ledger、各互斥桶计数、alignment ledger hash、P14/P13 packet manifest hash、evidence gaps和contract hashes。

READY与blocked/aborted共用下列完整producer闭环；identity前preflight失败不进入本块。

```bash
: "${E01_EXECUTOR_OUTCOME:?}"; : "${E01_TERMINAL_SEQUENCE:?next six-digit journal sequence}"
E01_ATTEMPT_IDENTITY="$E01_STAGE_DIR/attempt_identity.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt-chain --tip-acceptance "$E01_PREV_ACCEPTANCE" --tip-acceptance-sha256 "$E01_PREV_ACCEPTANCE_SHA256" --from P01 --through P11 --rehash-all --out "$E01_PRIOR_RECEIPT_INDEX"
E01_ARTIFACT_SPECS=(--artifact-spec "p12_contract_bundle|evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json|null|INTERNAL|application/json")
E01_INPUT_IDS=(--input-artifact-id p12_contract_bundle); E01_OUTPUT_IDS=(); E01_TEST_ARGS=()
case "$E01_EXECUTOR_OUTCOME" in
  READY_FOR_VALIDATION)
    uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-executor-test --attempt-identity "$E01_ATTEMPT_IDENTITY" --command-id p12_metric_group --argv-redacted-json "$(jq -cn --arg b "$E01_BATCH_ID" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","metrics","verify-group","--batch-id",$b,"--group","continuity_terminology","--require-candidate-ledgers"]')" --out "$E01_STAGE_DIR/tests/p12_metric_group.json" -- uv run --frozen --no-sync --project evaluation/e01 e01-eval metrics verify-group --batch-id "$E01_BATCH_ID" --group continuity_terminology --require-candidate-ledgers
    uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-executor-test --attempt-identity "$E01_ATTEMPT_IDENTITY" --command-id p12_accounting --argv-redacted-json "$(jq -cn --arg b "$E01_BATCH_ID" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","ledger","check-accounting","--batch-id",$b,"--stage","P12"]')" --out "$E01_STAGE_DIR/tests/p12_accounting.json" -- uv run --frozen --no-sync --project evaluation/e01 e01-eval ledger check-accounting --batch-id "$E01_BATCH_ID" --stage P12
    E01_TEST_ARGS=(--test-result "$E01_STAGE_DIR/tests/p12_metric_group.json" --test-result "$E01_STAGE_DIR/tests/p12_accounting.json")
    E01_ARTIFACT_SPECS+=(--artifact-spec "p12_operand_states|evaluation/e01/reports/$E01_BATCH_ID/ledgers/P12_operand_states.jsonl|null|INTERNAL|application/x-ndjson" --artifact-spec "p12_items|evaluation/e01/reports/$E01_BATCH_ID/ledgers/P12_items.jsonl|null|INTERNAL|application/x-ndjson" --artifact-spec "p12_metrics|evaluation/e01/reports/$E01_BATCH_ID/ledgers/P12_metrics.jsonl|null|INTERNAL|application/x-ndjson" --artifact-spec "p12_seams|evaluation/e01/reports/$E01_BATCH_ID/seam_capture_and_completeness.json|null|INTERNAL|application/json" --artifact-spec "p12_ltcr|evaluation/e01/reports/$E01_BATCH_ID/ltcr_deterministic.json|null|INTERNAL|application/json" --artifact-spec "p12_glossary|evaluation/e01/reports/$E01_BATCH_ID/glossary_strict_evidence.json|null|INTERNAL|application/json" --artifact-spec "p12_mqm_manifest|.runtime/e01/$E01_BATCH_ID/candidates/mqm_auto/manifest.lock.json|null|INTERNAL|application/json")
    E01_OUTPUT_IDS=(--output-artifact-id p12_operand_states --output-artifact-id p12_items --output-artifact-id p12_metrics --output-artifact-id p12_seams --output-artifact-id p12_ltcr --output-artifact-id p12_glossary --output-artifact-id p12_mqm_manifest); E01_RECEIPT_BRANCH=(--next-stage P13) ;;
  BLOCKED_EXTERNAL|BLOCKED_AUTHORITY|BLOCKED_PERMISSION|BLOCKED_PLAN_AMBIGUITY|ABORTED_PROTOCOL)
    : "${E01_BLOCK_CODE:?}"; : "${E01_BLOCK_EVIDENCE_REF:?}"
    uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-executor-test --attempt-identity "$E01_ATTEMPT_IDENTITY" --command-id p12_block_evidence --argv-redacted-json "$(jq -cn --arg p "$E01_BLOCK_EVIDENCE_REF" '["test","-f",$p]')" --out "$E01_STAGE_DIR/tests/p12_block_evidence.json" -- test -f "$E01_BLOCK_EVIDENCE_REF"
    E01_TEST_ARGS=(--test-result "$E01_STAGE_DIR/tests/p12_block_evidence.json"); E01_ARTIFACT_SPECS+=(--artifact-spec "p12_block_evidence|$E01_BLOCK_EVIDENCE_REF|null|INTERNAL|application/json"); E01_OUTPUT_IDS=(--output-artifact-id p12_block_evidence); E01_RECEIPT_BRANCH=(--next-stage NONE --block-code "$E01_BLOCK_CODE" --block-evidence-ref "$E01_BLOCK_EVIDENCE_REF") ;;
  *) exit 64 ;;
esac
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-artifact-index --attempt-identity "$E01_ATTEMPT_IDENTITY" "${E01_ARTIFACT_SPECS[@]}" --out "$E01_ARTIFACT_INDEX"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-receipt-input --attempt-identity "$E01_ATTEMPT_IDENTITY" --executor-agent-id "$E01_EXECUTOR_AGENT_ID" --executor-outcome "$E01_EXECUTOR_OUTCOME" "${E01_TEST_ARGS[@]}" --invariant plan_hashes_unchanged=true --invariant branch_unchanged=true --invariant worktree_unchanged=true --invariant protected_hashes_unchanged=true --invariant stage_scope_respected=true --invariant next_stage_started=false "${E01_INPUT_IDS[@]}" "${E01_OUTPUT_IDS[@]}" "${E01_RECEIPT_BRANCH[@]}" --out "$E01_RECEIPT_INPUT"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-journal-payload --attempt-identity "$E01_ATTEMPT_IDENTITY" --event-type TERMINAL_PREPARED --evidence-ref "artifact_index=$E01_ARTIFACT_INDEX" --evidence-ref "receipt_input=$E01_RECEIPT_INPUT" --evidence-ref "prior_index=$E01_PRIOR_RECEIPT_INDEX" --out "$E01_STAGE_DIR/journal/payloads/terminal_prepared.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control append-stage-journal --attempt-identity "$E01_ATTEMPT_IDENTITY" --sequence "$E01_TERMINAL_SEQUENCE" --event-type TERMINAL_PREPARED --payload "$E01_STAGE_DIR/journal/payloads/terminal_prepared.json" --out "$E01_STAGE_DIR/journal/events/$E01_TERMINAL_SEQUENCE.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-handoff --stage P12 --batch-id "$E01_BATCH_ID" --attempt-id "$E01_ATTEMPT_ID" --artifact-index "$E01_ARTIFACT_INDEX" --out "$E01_P12_HANDOFF"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-receipt --stage P12 --batch-id "$E01_BATCH_ID" --attempt-id "$E01_ATTEMPT_ID" --plan "$E01_STAGE_PLAN" --accepted-head "$E01_ACCEPTED_HEAD" --receipt-input "$E01_RECEIPT_INPUT" --handoff "$E01_P12_HANDOFF" --prior-receipt-index "$E01_PRIOR_RECEIPT_INDEX" --out "$E01_P12_RECEIPT"
test "$(jq -e '.next_stage_suggested == null' "$E01_RECEIPT_INPUT")" = true || test "$E01_EXECUTOR_OUTCOME" = READY_FOR_VALIDATION
```

blocked/aborted receipt关闭当前attempt；恢复需主控disposition后`NEW_AFTER_DISPOSITION`，只有无receipt的turn中断用`RESUME_OPEN`。不得虚构terminal metric/packet或controller acceptance。

receipt 精确写入 `$E01_P12_RECEIPT`，handoff 精确写入 `$E01_P12_HANDOFF`。主控随后运行：

```bash
E01_P12_HEAD_SHA="$(jq -er '.head_sha | select(test("^[0-9a-f]{40}$"))' "$E01_P12_RECEIPT")"
E01_RECEIPT="$E01_P12_RECEIPT"
E01_HANDOFF="$E01_P12_HANDOFF"
E01_HEAD_SHA="$E01_P12_HEAD_SHA"
E01_VALIDATION_DIR=".runtime/e01/$E01_BATCH_ID/control/controller/validation/P12/$E01_ATTEMPT_ID"
: "${E01_ACCEPTANCE_OUTCOME:?controller must derive P12 acceptance outcome from sealed metric artifacts}"
case "$E01_ACCEPTANCE_OUTCOME" in STAGE_ACCEPTED|STAGE_ACCEPTED_WITH_DATA_FAILURES) ;; *) exit 64;; esac

uv run --frozen --no-sync --project evaluation/e01 e01-eval control begin-controller-validation \
  --batch-id "$E01_BATCH_ID" --stage P12 --attempt-id "$E01_ATTEMPT_ID" \
  --receipt "$E01_RECEIPT" --handoff "$E01_HANDOFF" \
  --expected-head "$E01_HEAD_SHA" --plan "$E01_STAGE_PLAN" \
  --expect-command p12.verify_stage_journal \
  --expect-command p12.verify_receipt \
  --expect-command p12.verify_handoff \
  --expect-command p12.verify_git_scope \
  --expect-command p12.verify_metric_group \
  --expect-command p12.verify_accounting \
  --expect-command p12.verify_packet_base \
  --expect-command p12.verify_contract_bundle \
  --expect-command p12.verify_source_freeze \
  --expect-command p12.verify_p01 \
  --out "$E01_VALIDATION_DIR/validation_intent.json"

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p12.verify_stage_journal \
  --argv-redacted-json "$(jq -cn --arg p "$E01_STAGE_DIR/attempt_identity.json" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-stage-journal","--attempt-identity",$p,"--strict","--rehash-all"]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p12.verify_stage_journal.json" \
  -- uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-stage-journal --attempt-identity "$E01_STAGE_DIR/attempt_identity.json" --strict --rehash-all

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p12.verify_receipt \
  --argv-redacted-json "$(jq -cn --arg p "$E01_RECEIPT" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-receipt","--receipt",$p,"--strict"]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p12.verify_receipt.json" \
  -- uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "$E01_RECEIPT" --strict

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p12.verify_handoff \
  --argv-redacted-json "$(jq -cn --arg p "$E01_RECEIPT" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-handoff","--receipt",$p,"--rehash-all"]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p12.verify_handoff.json" \
  -- uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "$E01_RECEIPT" --rehash-all

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p12.verify_git_scope \
  --argv-redacted-json "$(jq -cn --arg b "$E01_ACCEPTED_HEAD" --arg h "$E01_P12_HEAD_SHA" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-git-scope","--stage","P12","--base",$b,"--head",$h]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p12.verify_git_scope.json" \
  -- uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-git-scope --stage P12 --base "$E01_ACCEPTED_HEAD" --head "$E01_P12_HEAD_SHA"

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p12.verify_metric_group \
  --argv-redacted-json "$(jq -cn --arg b "$E01_BATCH_ID" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","metrics","verify-group","--batch-id",$b,"--group","continuity_terminology","--require-candidate-ledgers"]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p12.verify_metric_group.json" \
  -- uv run --frozen --no-sync --project evaluation/e01 e01-eval metrics verify-group --batch-id "$E01_BATCH_ID" --group continuity_terminology --require-candidate-ledgers

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p12.verify_accounting \
  --argv-redacted-json "$(jq -cn --arg b "$E01_BATCH_ID" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","ledger","check-accounting","--batch-id",$b,"--stage","P12"]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p12.verify_accounting.json" \
  -- uv run --frozen --no-sync --project evaluation/e01 e01-eval ledger check-accounting --batch-id "$E01_BATCH_ID" --stage P12

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p12.verify_packet_base \
  --argv-redacted-json "$(jq -cn --arg b "$E01_BATCH_ID" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","proxy","verify-packet-base","--batch-id",$b,"--deny-prescribed-target-in-alignment","--deny-arm-leaks"]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p12.verify_packet_base.json" \
  -- uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy verify-packet-base --batch-id "$E01_BATCH_ID" --deny-prescribed-target-in-alignment --deny-arm-leaks

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p12.verify_contract_bundle \
  --argv-redacted-json '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","contracts","verify-evaluator-bundle","--bundle","evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json","--rehash-all","--expected-handlers","81"]' \
  --out "$E01_VALIDATION_DIR/verifier_results/p12.verify_contract_bundle.json" \
  -- uv run --frozen --no-sync --project evaluation/e01 e01-eval contracts verify-evaluator-bundle --bundle evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json --rehash-all --expected-handlers 81

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p12.verify_source_freeze \
  --argv-redacted-json "$(jq -cn --arg r "$E01_REPO_ROOT" --arg b "$E01_BATCH_ID" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","source-freeze","verify","--repo-root",$r,"--batch-id",$b,"--deny-target-access","--rehash-all","--strict"]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p12.verify_source_freeze.json" \
  -- uv run --frozen --no-sync --project evaluation/e01 e01-eval source-freeze verify --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" --deny-target-access --rehash-all --strict

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p12.verify_p01 \
  --argv-redacted-json "$(jq -cn --arg r "$E01_REPO_ROOT" '["env","PYTHONDONTWRITEBYTECODE=1","python","-B","evaluation/e01/bootstrap/verify_p01.py","--repo-root",$r,"--strict","--rehash-all"]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p12.verify_p01.json" \
  -- env PYTHONDONTWRITEBYTECODE=1 python -B evaluation/e01/bootstrap/verify_p01.py --repo-root "$E01_REPO_ROOT" --strict --rehash-all

uv run --frozen --no-sync --project evaluation/e01 e01-eval control seal-controller-verifier-index \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" \
  --results-dir "$E01_VALIDATION_DIR/verifier_results" \
  --out "$E01_VALIDATION_DIR/verifier_index.lock.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-controller-acceptance \
  --validation-intent "$E01_VALIDATION_DIR/validation_intent.json" \
  --verifier-index "$E01_VALIDATION_DIR/verifier_index.lock.json" \
  --acceptance-outcome "$E01_ACCEPTANCE_OUTCOME" \
  --out ".runtime/e01/$E01_BATCH_ID/control/controller/accepted/P12.json"
```

`STAGE_ACCEPTED` 只用于全部 P12-owned rows 与匿名 operand/packet artifacts terminal 且无 data failure；若仅有合同允许的 arm/item data/evidence failure、但全集、ledger、packet 与盲化仍完整，则用 `STAGE_ACCEPTED_WITH_DATA_FAILURES`；protocol、runtime、authority 或匿名性失败不得写 acceptance。十个实际 verifier 命令必须 frozen、no-sync、只读，除 canonical `validation/P12/$E01_ATTEMPT_ID` 与 `accepted/P12.json` 外不得产生 controller 文件。acceptance 写成后主控才可开启 P13；不得运行自动 MQM或创建代理 reviewer。
