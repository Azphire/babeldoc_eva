# P11 执行计划：PDF 版面、硬守恒、文本层与确定性缺陷实跑

## 1. 角色、入口与唯一目标

本计划只供P11专用写入Agent `e01_p11_executor`执行。主控验收P10后才可创建并派发本Agent。本阶段只运行P03/P04/P06已构建、P07/P10已冻结operand的deterministic/diagnostic handlers；完成ledger、receipt和handoff后立即停止，不得进入P12。

本阶段禁止修改任何代码、test、依赖、contract、schema、threshold、source/target lock、blind map 或产品文件。冻结evaluator已按合同启动、但个别item/handler发生runtime failure时，必须完成全集记账，写`RUNTIME_FAILED`与terminal `FAILED/EVALUATOR_RUNTIME_ERROR` rows，然后仍以`READY_FOR_VALIDATION`交主控按`STAGE_ACCEPTED_WITH_DATA_FAILURES`验收。只有实现/hash/schema/命令与冻结合同漂移、或无法完成固定全集记账才是`ABORTED_PROTOCOL`关闭分支；不得现场修代码或换算法。

## 2. 环境、前置 receipt 与重哈希

### 2.1 主控必须提供的验收证据

本阶段不得只凭“P10 receipt 文件存在”启动。主控派发时必须提供下列精确变量；执行 Agent 不得自行搜索最近 attempt，也不得从 receipt 反推验收通过：

```text
E01_REPO_ROOT                   仓库绝对路径
E01_BATCH_ID                    本批次 ID
E01_STAGE_ID                    固定为 `P11`
E01_STAGE_PLAN                  固定为 `plan/E01_11_PDF_LAYOUT_COMPLETENESS_RUN.md`
E01_ATTEMPT_ID                  本阶段 attempt，例如 attempt-001
E01_ATTEMPT_MODE                `NEW|RESUME_OPEN|NEW_AFTER_DISPOSITION`
E01_DISPATCH_GENERATION         六位连续 generation，例如 `000001`
E01_EXECUTOR_AGENT_ID           协作接口返回的真实 P11 executor agent ID
START_DISPATCH                  固定为 `true`；收到真实 agent ID 的绑定 followup 后才可开始
E01_CONTROLLER_DISPOSITION      canonical disposition 路径或 `NONE`
E01_CONTROLLER_DISPOSITION_SHA256  disposition SHA-256 或 `NONE`
E01_ACCEPTED_HEAD               P10 acceptance 封存的逻辑前驱 HEAD；同一 P11 的所有 attempt/generation 不变
E01_BASE_SHA                    本次派发瞬间的 current HEAD；允许是 accepted HEAD 的后代
E01_PREV_ACCEPTANCE             P10 controller acceptance 记录的精确路径
E01_PREV_ACCEPTANCE_SHA256      上述 acceptance 文件的主控封存 SHA-256
E01_PREV_RECEIPT                已验收 P10 receipt 的精确路径
E01_PREV_RECEIPT_SHA256         上述 receipt 的主控封存 SHA-256
E01_PREV_HANDOFF                已验收 P10 handoff 的精确路径
E01_PREV_HANDOFF_SHA256         上述 handoff 的主控封存 SHA-256
E01_PREV_ATTEMPT_ID             已验收 P10 attempt ID
```

执行者运行：

```bash
set -euo pipefail
: "${E01_REPO_ROOT:?missing E01_REPO_ROOT}"
: "${E01_BATCH_ID:?missing E01_BATCH_ID}"
: "${E01_STAGE_ID:?controller must pass literal P11}"
: "${E01_STAGE_PLAN:?controller must pass the exact P11 plan path}"
: "${E01_ATTEMPT_ID:?missing E01_ATTEMPT_ID}"
: "${E01_ATTEMPT_MODE:?missing E01_ATTEMPT_MODE}"
: "${E01_DISPATCH_GENERATION:?missing E01_DISPATCH_GENERATION}"
: "${E01_EXECUTOR_AGENT_ID:?missing actual spawned executor agent id}"
: "${START_DISPATCH:?must be bound by controller followup}"
: "${E01_CONTROLLER_DISPOSITION:?missing E01_CONTROLLER_DISPOSITION}"
: "${E01_CONTROLLER_DISPOSITION_SHA256:?missing E01_CONTROLLER_DISPOSITION_SHA256}"
: "${E01_ACCEPTED_HEAD:?controller must pass the accepted P10 HEAD}"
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
test "$E01_STAGE_ID" = P11
test "$E01_STAGE_PLAN" = plan/E01_11_PDF_LAYOUT_COMPLETENESS_RUN.md
test "$START_DISPATCH" = true
test "$E01_EXECUTOR_AGENT_ID" != PENDING_BIND
cd "$E01_REPO_ROOT"
test "$(git rev-parse --show-toplevel)" = "$E01_REPO_ROOT"
git cat-file -e "${E01_ACCEPTED_HEAD}^{commit}"
git cat-file -e "${E01_BASE_SHA}^{commit}"
test "$(git rev-parse HEAD)" = "$E01_BASE_SHA"
git merge-base --is-ancestor "$E01_ACCEPTED_HEAD" "$E01_BASE_SHA"

# 直接前驱 preflight 必须在 attempt identity 之前；失败时直接停止，禁止创建 attempt/receipt。
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-accepted-predecessor \
  --acceptance "$E01_PREV_ACCEPTANCE" \
  --acceptance-sha256 "$E01_PREV_ACCEPTANCE_SHA256" \
  --receipt "$E01_PREV_RECEIPT" \
  --receipt-sha256 "$E01_PREV_RECEIPT_SHA256" \
  --handoff "$E01_PREV_HANDOFF" \
  --handoff-sha256 "$E01_PREV_HANDOFF_SHA256" \
  --attempt-id "$E01_PREV_ATTEMPT_ID" \
  --expected-stage P10 --batch-id "$E01_BATCH_ID" \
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
test "$(jq -er '.batch_id' evaluation/e01/frozen/audit/batch_identity.lock.json)" = "$E01_BATCH_ID"
E01_P10_RECEIPT="$E01_PREV_RECEIPT"
E01_P10_HANDOFF="$E01_PREV_HANDOFF"
E01_P11_RECEIPT="$E01_STAGE_DIR/receipt.json"
E01_P11_HANDOFF="$E01_STAGE_DIR/handoff_manifest.json"
E01_ARTIFACT_INDEX="$E01_STAGE_DIR/artifact_index.json"
E01_RECEIPT_INPUT="$E01_STAGE_DIR/receipt_write_input.json"
E01_PRIOR_RECEIPT_INDEX="$E01_STAGE_DIR/prior_accepted_receipts.json"

test "$(jq -er '.accepted_head_sha | select(test("^[0-9a-f]{40}$"))' "$E01_PREV_ACCEPTANCE")" = "$E01_ACCEPTED_HEAD"
test "$(jq -er '.head_sha' "$E01_P10_RECEIPT")" = "$E01_ACCEPTED_HEAD"
test "$(git rev-parse HEAD)" = "$E01_BASE_SHA"
E01_P03_RECEIPT="$(jq -er '.prior_accepted_receipts[] | select(.stage_id == "P03") | .receipt_path' "$E01_P10_RECEIPT")"
E01_P04_RECEIPT="$(jq -er '.prior_accepted_receipts[] | select(.stage_id == "P04") | .receipt_path' "$E01_P10_RECEIPT")"
E01_P06_RECEIPT="$(jq -er '.prior_accepted_receipts[] | select(.stage_id == "P06") | .receipt_path' "$E01_P10_RECEIPT")"
test -f "$E01_P03_RECEIPT"
test -f "$E01_P04_RECEIPT"
test -f "$E01_P06_RECEIPT"
```

双 HEAD 与恢复规则是硬门禁：`NEW` 必须为 `attempt-001/000001` 且 `ACCEPTED_HEAD=BASE_SHA=current HEAD`；`NEW_AFTER_DISPOSITION` 必须为新连续 attempt 的 `000001`，`BASE_SHA=current HEAD=closed receipt.head_sha`、`ACCEPTED_HEAD` 不变；`RESUME_OPEN` 只续写无 receipt 的同一 attempt，generation 连续，`BASE_SHA=current HEAD` 且 journal 证明它是 attempt origin 的 descendant。`NEW|RESUME_OPEN` 的 disposition 两值必须为 `NONE`。scope/diff 始终从 `E01_ACCEPTED_HEAD` 计算，绝不能从恢复时的 `E01_BASE_SHA` 截断。

`init-stage-attempt` 已写 `DISPATCH_BOUND`。preflight 成功后立即按 P02 `build-journal-payload` + `append-stage-journal` 写 `PREDECESSOR_VERIFIED`；每组 evaluator 开始/完成分别写 `MILESTONE_STARTED/MILESTONE_COMPLETED`；tracked commit 后写 `HEAD_ADVANCED`。若 `RESUME_OPEN` 发现上次 generation 已 commit 但未绑定，先以完整连续 commit 序列写 `RECOVERED_HEAD_ADVANCE`，再恢复业务。发布 receipt 前最后一个事件必须是绑定 artifact index、receipt input 与 prior index 路径/hash 的 `TERMINAL_PREPARED`；receipt 发布后本 attempt 不得再续写。

### 2.2 精确输入与合同

```text
evaluation/e01/contracts/status_contract.v1.json
evaluation/e01/contracts/metric_registry.v1.json
evaluation/e01/contracts/aggregation_contract.v1.json
evaluation/e01/contracts/pdf_metric_contract.v1.json
evaluation/e01/contracts/pdf_intake.v1.json
evaluation/e01/contracts/continuity_term_contract.v1.json
evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json
evaluation/e01/provenance/pdf_dependencies.lock.json
evaluation/e01/frozen/source/evaluation_freeze.lock.json
evaluation/e01/frozen/source/page_labels.normalized.jsonl
evaluation/e01/frozen/source/document_universe.lock.json
evaluation/e01/frozen/source/page_universe.lock.json
evaluation/e01/frozen/source/source_paragraph_universe.lock.jsonl
evaluation/e01/frozen/source/fixed_asset_universe.lock.jsonl
evaluation/e01/frozen/source/page_furniture_universe.lock.jsonl
evaluation/e01/frozen/source/primary_grid_universe.lock.jsonl
evaluation/e01/frozen/source/reading_order_universe.lock.jsonl
evaluation/e01/frozen/source/formula_placeholder_universe.lock.jsonl
evaluation/e01/frozen/source/search_query_universe.lock.jsonl
evaluation/e01/frozen/source/pure_image_page_universe.lock.json
evaluation/e01/frozen/target/artifact_index.lock.json
evaluation/e01/frozen/target/item_universes.lock.json
evaluation/e01/frozen/target/comparability.lock.json
.runtime/e01/$E01_BATCH_ID/intake/pdf_elements/**
.runtime/e01/$E01_BATCH_ID/intake/tracking/**
.runtime/e01/$E01_BATCH_ID/intake/mapping_candidates/**
```

### 2.3 开始前命令

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "$E01_P10_RECEIPT" --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "$E01_P10_RECEIPT" --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt-chain \
  --tip-acceptance "$E01_PREV_ACCEPTANCE" \
  --tip-acceptance-sha256 "$E01_PREV_ACCEPTANCE_SHA256" \
  --from P01 --through P10 --rehash-all \
  --out "$E01_PRIOR_RECEIPT_INDEX"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "$E01_P03_RECEIPT" --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "$E01_P03_RECEIPT" --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "$E01_P04_RECEIPT" --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "$E01_P04_RECEIPT" --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "$E01_P06_RECEIPT" --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "$E01_P06_RECEIPT" --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval contracts verify-evaluator-bundle --bundle evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json --rehash-all --expected-handlers 81
uv run --frozen --no-sync --project evaluation/e01 e01-eval source-freeze verify --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" --deny-target-access --rehash-all --strict
PYTHONDONTWRITEBYTECODE=1 python -B evaluation/e01/bootstrap/verify_p01.py --repo-root "$E01_REPO_ROOT" --strict --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval intake verify --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" --require-all-universes --strict
```

任何 hash、universe 或 artifact state 漂移都停止；不得重新抽取并覆盖 P10 lock。

## 3. 固定两臂与分母

两臂的 P02 `arm_id` 固定为 `historical` 与 `new`；描述性 label 分别为 `upstream_historical_run` 与 `upstream_gpt4o_human_glossary_once`。本阶段至少覆盖：

- 24 document arm-items；
- 170 page arm-items；
- P10 冻结的 `2×fixed assets`、`2×page furniture`、`2×primary grids`、`2×formula/placeholders`、`2×source paragraphs`；
- 每个 P11 handler 的 arm、direction、subtype 分层。

缺 output/page/mapping 的 row留在原全集；任何 denominator 只能读取 P10 lock，不能根据可成功抽取的 target 缩小。

P11只终结以下15个 metric IDs：

```text
layout.overlap
layout.alignment
layout.fixed_image_iou
layout.page_furniture_iou
layout.primary_grid_preservation
conservation.page_count
conservation.page_dimensions
conservation.fixed_asset_presence
conservation.fixed_asset_position
conservation.source_to_translation
conservation.formula_placeholder
conservation.reading_order
text_layer.searchable
text_layer.selectable
defects.final_deterministic_census
```

其余layout/conservation/defect指标即使本阶段产生候选证据，也不得由P11写terminal row。

## 4. 测评、公式与逐项结果

### 4.1 目标 PDF 内部几何

- `layout.overlap`：对 P03 taxonomy 的 eligible page elements，按冻结有向重叠公式计算页内侵入量；合法背景承载、重复隐藏层、零面积与 clip 规则全部取 P03 contract。质量较差体现为更高的数值，不是 evaluator failure。
- `layout.alignment`：对同一 eligible 元素集计算共享左/中/右、上/中/下轴的冻结距离；质量较差体现为更高的数值。`N<2` 使用冻结 predicate规定的 handler outcome，不能随意补 0。

每个 valid page 都产生完整 item row；再按 page→document→direction→arm 聚合。不能把多页当独立文档样本做统计声明。

### 4.2 固定元素与硬资产

- `layout.fixed_image_iou`：对已冻结、身份唯一的同一图片 placement 计算 bbox IoU；
- `layout.page_furniture_iou`：对冻结 header/footer/page number/logo/decorative identity 计算 bbox IoU；
- `conservation.fixed_asset_presence`：每个 source fixed asset 的 target 状态为 present/missing/ambiguous；
- `conservation.fixed_asset_position`：仅对 identity 唯一的 matched item，按 P03 contract 计算中心和边界位移并给出容差内 boolean。

必须先区分“可用 target 内的预期单元缺失”和“整份 target artifact 不可用”：

- target PDF 可打开、身份正确，但某个冻结 expected page不存在：P10 已是`target_pages_v1` terminal producer，P11只读引用其`PAGE_MISSING/EXPECTED_PAGE_ABSENT` row；P11仅为对应 P10-defined `page_extraction_operands_v1` item写自己的唯一 terminal state并把该target-page row作为supporting evidence，绝不重写`target_pages_v1`。page可用而冻结asset/formula/paragraph在限定region内被确定缺失时，对应page-extraction operand仍为`AVAILABLE`，P07 source operand仅作supporting row，presence/integrity handler写`SCORED,score=0,quality_outcome=FAIL`并保存缺失证据；P11不得另造arm-specific source operand或滥用`EXPECTED_TARGET_ITEM_MISSING`；
- 该 document-arm 的 target PDF 整体缺失、损坏或身份冲突：P10 已为相应 target-document/page universe写`ARM_UNAVAILABLE/ARM_ARTIFACT_UNAVAILABLE`；P11只可引用它们，并按P02 registry终结对应`page_extraction_operands_v1`项，对应 document metric row=`NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE`。不得把整份 artifact 不可用伪装成若干个确定的单元缺失，也不得重写P10-owned row。

对 `conservation.fixed_asset_presence`，两类缺失都是质量失败但账法不同：expected page缺失时，该handler的primary `page_extraction_operands_v1` row引用P10 `target_pages_v1/PAGE_MISSING`，并且只因P03冻结presence公式写`SCORED_FROM_OPERAND_STATE,score=0,quality_outcome=FAIL`；page存在但asset缺失时primary page-extraction operand仍`AVAILABLE`，presence handler写`SCORED,score=0,quality_outcome=FAIL`。两个IoU与`fixed_asset_position`在asset不存在时没有几何operand，写`OMITTED_BY_CONTRACT`并降低coverage，不生成`x_i=0`。identity歧义引用冻结operand state；evaluator崩溃才使handler item=`RUNTIME_FAILED`。所有metric同时报告matched/source coverage，不能只报matched子集均值。

### 4.3 页数、页面尺寸与文本层

- 页数：24 document arm-items；target PDF可用时handler比较target page count与source，不等即`SCORED,x_i=0,quality_outcome=FAIL`；整份target artifact不可用时引用target-document `ARM_UNAVAILABLE`并写`NOT_SCORED_OPERAND_STATE`，不能假定target page count=0；
- 页面尺寸：170 page arm-items；可用target PDF中同页存在时handler比较MediaBox/CropBox，每边误差不超过`0.01 pt`且rotation相同；同页被证明不存在时引用P10 `target_pages_v1/PAGE_MISSING`，并在P03封闭presence公式中写`SCORED_FROM_OPERAND_STATE,x_i=0,quality_outcome=FAIL`；整份target artifact不可用时引用target-document `ARM_UNAVAILABLE`且不产生`x_i`；
- searchable：先排除P07冻结pure-image source page；其余页必须至少有1个可见Unicode letter/number/CJK字符，且可见字符中U+FFFD、未映射CID和非法control比例不超过1%；冻结query命中coverage另报，不替代binary结果；
- selectable：页面content stream必须存在text-showing object，且上述可见字符中至少95%具有正面积、落在CropBox内的唯一glyph/char bbox；只有图片、不可定位乱码或重复隐藏文本层按此规则计质量结果。预期页缺失引用P10 `target_pages_v1/PAGE_MISSING`，并在P03封闭presence公式中写`SCORED_FROM_OPERAND_STATE,x_i=0,quality_outcome=FAIL`；整份target artifact不可用引用target-document `ARM_UNAVAILABLE`且对应document row不可评。两者都不是evaluator failure。

### 4.4 Source→translation 与 formula/placeholder coverage

`conservation.source_to_translation` 的分母永远是 P07/P10 冻结的 **全部 eligible source paragraph arm-items**，不是“tracking 中出现的 paragraph”。逐 item：

```text
mapped to native target output       -> SCORED, produced=true
native evidence或限定window证明单元缺失 -> source operand仍AVAILABLE；handler SCORED,x_i=0,quality FAIL
tracking absent/field unavailable    -> 按expected predicate写typed metric status，eligible_count不变
target artifact可用但预期页缺失     -> 引用P10 target page的PAGE_MISSING；封闭presence handler SCORED_FROM_OPERAND_STATE,x_i=0
整个target artifact不可用           -> 引用target document的ARM_UNAVAILABLE；handler NOT_SCORED_OPERAND_STATE
adapter/extractor crash              -> handler RUNTIME_FAILED
```

因此 tracking 缺失只能降低 evidence coverage或使 metric `NOT_EVALUABLE`，不能缩分母。

`conservation.formula_placeholder` 以P07冻结的完整source formula/placeholder universe及其arm view为分母。主值只由冻结限定region中的target PDF identity决定：唯一且恰出现一次为`SCORED,x_i=1`；page/限定region可用但identity被唯一证明缺失或重复均为`SCORED,x_i=0,quality_outcome=FAIL`；expected page缺失引用P10 `target_pages_v1/PAGE_MISSING`，对应P11 page-extraction row按P03封闭presence公式写`SCORED_FROM_OPERAND_STATE,x_i=0,quality_outcome=FAIL`；整份target artifact不可用引用target-document `ARM_UNAVAILABLE`且不生成`x_i`；局部映射不唯一按冻结operand/predicate处理。P11不得为source formula universe另写arm-specific`EXPECTED_TARGET_ITEM_MISSING`。request、response、PDF三层证据分别记录，任一层缺失不得推断另一层，也不得以全PDF全局命中替代局部identity。

### 4.5 Primary-grid preservation 的冻结规则

对每个 grid arm-item运行 P03/P07冻结合同，不进行人工改线：

1. source 与 target 坐标都归一化到旋转校正后的 CropBox；
2. grid node 是冻结 taxonomy 中的主要 column/row band，page furniture、full-bleed background和装饰框排除；
3. 只允许保持阅读方向的单调一对一 matching，不允许跨序置换来提高分数；
4. 合同字段和值必须恰为：`grid_line_merge_tolerance_norm=0.003`、`gutter_edge_tolerance_norm=0.005`、`column_boundary_match_tolerance_norm=0.010`、`row_boundary_match_tolerance_norm=0.010`、`min_gutter_width_norm=0.015`、`min_grid_support_fraction=0.50`、`reading_order_axis_tolerance_norm=0.005`；
5. `x_i=1` 当且仅当 source/target 的 column node数与row node数分别相同、全部对应 boundary按上述容差单调一对一匹配、每个 gutter edge在容差内，并且二值 cell-occupancy adjacency matrix完全相同；任一可判条件不满足则 `x_i=0`，同时保存每条 boundary drift与 topology reason；
6. 多个同优匹配候选引用冻结`MAPPING_UNRESOLVED` operand，不得择一，handler写`NOT_SCORED_OPERAND_STATE`；可用target page上extractor成功且唯一判定为合法单格grid时，handler按单格topology写`SCORED,x_i=0|1`。本handler不产生`EXPECTED_TARGET_ITEM_MISSING`。expected page缺失引用P10 `target_pages_v1/PAGE_MISSING`，并按P03封闭公式写`SCORED_FROM_OPERAND_STATE,x_i=0,quality_outcome=FAIL`；整份target artifact不可用引用target-document `ARM_UNAVAILABLE`且无`x_i`。source universe对该stratum没有grid item时命中`eligible_count_zero`，唯一合法终态是`NOT_APPLICABLE/NO_CASE`。

P11 独占并终结 deterministic grid metric/candidate evidence。P14 只能在已登记的 `defects.final_agent_proxy_census` 或 `decision.visible_page_kind_preservation` handler 中记录可见层级相关证据；不得创建第二个 primary-grid metric row，也不得覆盖本结果。

若 `pdf_metric_contract.v1.json` 的任一字段名/值与本计划不一致，停止 `BLOCKED_PLAN_AMBIGUITY`，不能由执行 Agent选择。

### 4.6 Reading-order conservation 的冻结规则

以 P07 source reading-flow graph 的全部冻结 directed adjacency edges 为分母：

1. source DAG规则固定为：同栏中 A.bottom 不高于 B.top+0.005 时建 `A→B`；同一 horizontal band且vertical overlap占较小框至少0.50时按left-to-right；跨栏按left-to-right；spanning heading在各栏首block之前，spanning footer在末block之后；
2. 框在axis tolerance内重叠、vertical text或规则产生cycle时冻结为 `AMBIGUOUS_EDGE`，不进入hard edge分母但进入source coverage；
3. 仅当一条 non-ambiguous source edge 的两个 endpoint 都有唯一 target identity时可判定；
4. target PDF object/glyph order与 P03同一空间 reading-flow规则同时支持同一先后时为 `preserved`；
5. 两者都支持相反先后时为`inverted`；PDF对象顺序与空间规则冲突、或已存在endpoint的target identity不唯一时为`unresolved`；可用artifact内expected page缺失引用`target_pages_v1/PAGE_MISSING`；page存在但endpoint不可取得时按P03 reading-order合同写`OMITTED_BY_CONTRACT`或已冻结mapping operand，不得由P11另造`EXPECTED_TARGET_ITEM_MISSING`，也不伪造成顺序值；
6. 主值为 `preserved / (preserved + inverted)`；coverage 为 `(preserved + inverted) / all frozen non-ambiguous edges`，另报 ambiguous-source/all-source coverage；
7. per-page row与 arm/direction aggregate全部输出；不得把 unresolved移出 eligible_count。

这是 PDF 可观察 reading-order diagnostic，不是 ArticleIR 或 chain render identity。P14 若做可见阅读顺序代理评审，只能写入已登记的 `defects.final_agent_proxy_census`、`subtype_id=reading_or_column_discontinuity` row；不得创建或覆盖 `conservation.reading_order` row。

### 4.7 确定性 visible-defect census

运行 P03/P06冻结的封闭 detector taxonomy：未译残留、异常碎片聚集、text-image overlap、text-text collision、正文/标题越界、异常空白、broken glyph、可见缺失、可见重复、reading-order/column-continuity warning。阈值只取冻结 contract，不能看结果后调整。

| subtype | 冻结触发规则 |
| --- | --- |
| untranslated residue | en→zh：连续不少于4个Latin字母的token；zh→en：连续不少于2个CJK字符；排除冻结 URL/email/formula/citation/brand/proper-name allowlist |
| text-image overlap | target text 与非背景图交叠占 text area 不少于10%，且 source对应位置比率低于2% |
| text-text collision | 两个不同、非嵌套 text blocks 的交叠占较小框面积不少于5% |
| body/title overflow | 仅角色已锁定为 `BODY` 或 `HEADING` 的可见 glyph bbox 越出 CropBox 任一边超过0.5pt；caption、页眉页脚、页码、装饰文字和未定角色不触发 |
| abnormal fragment cluster | 同一区域不少于5个长度不大于2个 target-script字符的碎片，median gap低于1em且中心落在归一化半径0.05内 |
| abnormal whitespace | 冻结主网格中的最大空白 cell 页比大于 `max(source对应比+0.10, 0.30)` |
| broken glyph | U+FFFD、`.notdef`、空 CID 映射，或可见 glyph 有框但无 Unicode 映射 |
| visible duplicate | 同一规范化 target paragraph 出现在两个不重叠区域，而 source/tracking 只有一个实例 |
| visible missing | tracking 有 final paragraph，但对应局部 PDF 无唯一文本/几何候选 |
| reading-order warning | PDF object/glyph顺序与冻结 reading-flow edge规则发生可判逆序；冲突或identity不唯一仍是 unresolved。可判逆序必须写入 `defects.final_deterministic_census/subtype_id=reading_or_column_discontinuity` 的确定性 terminal，并同时生成 P14 候选；P14 结果不得覆盖该 terminal |

若 contract 中任一规则或数值与本表不一致，停止 `BLOCKED_PLAN_AMBIGUITY`；不能任选其一。

每个 detector 事件保存 arm、page、subtype、element IDs、bbox、text hash、rule/version和证据。未触发缺陷是 `NO_DEFECT`；触发缺陷是 `SCORED` 且 defect count/severity 非零；两者都表示 evaluator成功。detector自身异常才是 `RUNTIME_FAILED`。

## 5. Operand state、handler item 与 metric status 三层严格分离

P11必须分别输出并验证两层ledger：

```text
operand_state.v1             唯一键=operand_universe_id × operand_arm_id × canonical_item_id
handler_item_result.v1       唯一键=metric_id × operand_universe_id × operand_key × subtype_id
```

operand row的状态只允许P02枚举`AVAILABLE|ARM_UNAVAILABLE|PAGE_MISSING|EXPECTED_TARGET_ITEM_MISSING|SOURCE_POINT_UNRESOLVED|MAPPING_UNRESOLVED|MULTIPLE_PLAUSIBLE|EXTRACTION_FAILED|NOT_ASSESSABLE`，且只能由universe registry指定的terminal producer写一次。P11唯一可写的operand universe是P10-defined / P11-terminal-produced `page_extraction_operands_v1`；`target_pages_v1`和historical/new target-document states全部由P10 terminal生产，source pages/assets/formulas由P07生产，P11只读引用它们的canonical path/hash。`P11_operand_states.jsonl`因此只能包含`page_extraction_operands_v1`。handler item不得复制operand字面量，只能写`SCORED|SCORED_FROM_OPERAND_STATE|NO_DEFECT|NOT_SCORED_OPERAND_STATE|OMITTED_BY_CONTRACT|REVIEW_FAILED|RUNTIME_FAILED`；非`AVAILABLE` operand默认是`NOT_SCORED_OPERAND_STATE`并带`operand_state_path/sha256`，只有P03逐ID预先封闭的presence/completeness缺页分支可以写`SCORED_FROM_OPERAND_STATE`。

禁止把质量不佳写成 evaluator failure：

| 场景 | operand state | handler item | `x_i` 与 metric execution status |
| --- | --- | --- | --- |
| overlap高、尺寸不一致、可判缺陷触发 | `AVAILABLE` | `SCORED, quality_outcome=FAIL` | 按P03公式写值；metric=`SUCCESS/NONE` |
| detector未发现缺陷 | `AVAILABLE` | `NO_DEFECT, quality_outcome=PASS` | detector count=0；metric=`SUCCESS/NONE` |
| 可用target内expected page被证明缺失 | P11 `page_extraction_operands_v1/PAGE_MISSING`，引用P10 target-page row | P03封闭七个presence/completeness handler为`SCORED_FROM_OPERAND_STATE,score=0,quality_outcome=FAIL`；其他handler为`NOT_SCORED_OPERAND_STATE`或冻结`OMITTED_BY_CONTRACT` | 只有封闭七项进固定分母零贡献；连续几何/位置/顺序/缺陷不补0 |
| 可用target/page内source asset/formula/paragraph对应单元被证明缺失 | source operand仍`AVAILABLE` | presence/integrity handler=`SCORED,score=0,quality_outcome=FAIL`；IoU/position等无几何operand者=`OMITTED_BY_CONTRACT` | 只按P03逐handler封闭公式处理；P11不写`EXPECTED_TARGET_ITEM_MISSING` |
| 整份document-arm target缺失、损坏或身份冲突 | `ARM_UNAVAILABLE` | `NOT_SCORED_OPERAND_STATE, quality_outcome=NOT_JUDGED` | 对应document metric=`NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE` |
| identity无法唯一映射 | `MAPPING_UNRESOLVED` | `NOT_SCORED_OPERAND_STATE` | metric按predicate为`NOT_EVALUABLE/OPERAND_MAPPING_UNRESOLVED` |
| 历史sidecar未采集 | `NOT_ASSESSABLE` | `NOT_SCORED_OPERAND_STATE` | `NOT_EVALUABLE/HISTORICAL_EVIDENCE_NOT_CAPTURED` |
| 新臂成功且required sidecar缺失 | `NOT_ASSESSABLE` | `NOT_SCORED_OPERAND_STATE` | `FAILED/REQUIRED_EVIDENCE_MISSING` |
| evaluator异常（operand本身仍可用） | `AVAILABLE` | `RUNTIME_FAILED` | `FAILED/EVALUATOR_RUNTIME_ERROR` |
| 该stratum冻结eligible数为0 | 无伪operand/item | 无伪item | `NOT_APPLICABLE/NO_CASE` |

一个 metric row 的 `SUCCESS` 只表示测量按合同执行，不表示质量通过。

## 6. Metric row 与 stratum 规则

每个 P11 registry handler必须生成：

1. 每个 arm 的 aggregate row；
2. 每个 `arm_id × direction` row，direction值只能是 `en_to_zh` 或 `zh_to_en`；
3. 除 deterministic defect census外，全部 P11 handler的 `subtype_id=all`；defect census恰好使用 `untranslated_residual`、`fragment_cluster`、`text_image_overlap`、`text_text_collision`、`body_or_title_overflow`、`abnormal_whitespace`、`broken_glyph`、`visible_omission`、`visible_duplication`、`reading_or_column_discontinuity`，不能把 asset/grid/formula/paragraph类别临时变成 subtype；这10类**只**是`subtype_id`，不得再创建第二个缺陷类别stratum或两个十分类别的笛卡尔积；
4. registry允许 `page_label` 的 P11 handler才按 `advertisement/article_body/article_opener/editorial/front_cover/infographic/masthead/photo_spread/section_divider/sidebar_heavy/toc` 写对应strata；`conservation.page_count`只写document/direction/overall，绝不写page_label；无该label item的其他合法组合按合同写 terminal零分母状态；
5. 必要的 document/page item rows。

始终使用 P02 注册的原始 `metric_id`。逻辑唯一键固定为 `metric_id × arm_id × subtype_id × stratum_type × stratum_value`；`contract_hash` 是独立必填 provenance，必须等于本 batch 唯一冻结的 P06 contract bundle hash。`arm_id` 只能取 `historical` 或 `new`（跨臂 evidence 才用 `cross_arm`）；`subtype_id` 取 registry enum或 `all`；P11实际`stratum_type`只可取registry为相应handler登记的`document/direction/overall/page_label`，overall 的 `stratum_value=all`。禁止动态拼接 metric ID或新增任何缺陷类别stratum。每个逻辑键都独立填写 eligible/scored/unknown/coverage、numerator/denominator/value、method、claim、evidence refs。若所需组合未在 registry允许，停止 `BLOCKED_PLAN_AMBIGUITY`，不得改 P02；旧 contract hash row必须被 verifier拒绝。

聚合完全沿用P03冻结合同：P11 `page_extraction_operands_v1/PAGE_MISSING`引用P10 target-page state后，可以以`SCORED_FROM_OPERAND_STATE,score=0`纳入固定eligible分母的封闭集合恰为`layout.primary_grid_preservation`、`conservation.page_dimensions`、`conservation.fixed_asset_presence`、`conservation.source_to_translation`、`conservation.formula_placeholder`、`text_layer.searchable`、`text_layer.selectable`。page可用而asset/paragraph/formula被确定缺失时，后三个presence/completeness handler以primary page-extraction operand `AVAILABLE`写`SCORED,x_i=0`，P07 source operand仅作support；P11不产生通用`EXPECTED_TARGET_ITEM_MISSING` operand。`conservation.page_count`只在两侧page count均可读取时以“相等=1、不等=0”评分，missing operand不进入数值分母；其余P11 handler同样不得补0。document row为可评分item的算术均值；direction、arm/overall row对可评分document value做**等权document macro**。不得把所有页或元素跨文档池化成micro-average。每层都保存`eligible_count/scored_count/unknown_count/coverage`。冻结source universe的`eligible_count=0`时唯一终态是`NOT_APPLICABLE/NO_CASE`；`eligible_count>0 && scored_count=0`的连续几何、位置或顺序行因identity/operand无法唯一映射时必须是`NOT_EVALUABLE/OPERAND_MAPPING_UNRESOLVED`。

每个 arm/subtype 即使没有可评分 target也必须有一个合法 metric row，不能静默漏行。

## 7. 工具与 fork 策略

- PDF extraction对象保持`tool_strategy=PINNED_DEPENDENCY`，按`pdf_dependencies.lock.json`运行、不fork，P11按stage-action锁表调用；coordinates/geometry/structure对象保持P03冻结的`tool_strategy=NEW_IMPLEMENTATION`，P11只追加`stage_action=EXECUTE_FROZEN_IMPLEMENTATION`，不改代码；
- tracking producer对象保持`READ_ONLY_REFERENCE`、P11 action=`CONSUME_READ_ONLY`；mapping adapter对象保持P04冻结的`NEW_IMPLEMENTATION`、P11 action=`EXECUTE_FROZEN_IMPLEMENTATION`；
- deterministic detector和P06 packet/evidence serializer的immutable object strategy均不得改写；P11只执行冻结实现，不fork；
- `tools/eval_report.py`：`DO_NOT_FORK`、不调用；
- 不调用 BabelDOC、不调用 API、不创建 reviewer、不解盲；
- 不写代码，不改变 thresholds、taxonomy 或 denominator。

ArticleIR、formal translation→render identity、joint chain/backfill、Repair invariant 不在此阶段制造 operand，留 P15 capability probe。

## 8. 执行命令

以下命令必须已在 P03/P04/P06 handoff 的 command manifest中冻结：

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval measure pdf-layout --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" --frozen-only
uv run --frozen --no-sync --project evaluation/e01 e01-eval measure hard-conservation --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" --frozen-only
uv run --frozen --no-sync --project evaluation/e01 e01-eval measure text-layer --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" --frozen-only
uv run --frozen --no-sync --project evaluation/e01 e01-eval measure visible-defects --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" --frozen-only
uv run --frozen --no-sync --project evaluation/e01 e01-eval metrics verify-group --batch-id "$E01_BATCH_ID" --group pdf_layout_completeness --require-full-ledger
```

缺少任何命令或其 hash 与 predecessor handoff不符时停止；P11不补实现。

## 9. 输出与完整 accounting

```text
evaluation/e01/reports/$E01_BATCH_ID/ledgers/P11_operand_states.jsonl
evaluation/e01/reports/$E01_BATCH_ID/ledgers/P11_items.jsonl  # schema=handler_item_result.v1
evaluation/e01/reports/$E01_BATCH_ID/ledgers/P11_metrics.jsonl
evaluation/e01/reports/$E01_BATCH_ID/layout_geometry.json
evaluation/e01/reports/$E01_BATCH_ID/fixed_assets.json
evaluation/e01/reports/$E01_BATCH_ID/page_text_layer.json
evaluation/e01/reports/$E01_BATCH_ID/deterministic_visible_defects.json
.runtime/e01/$E01_BATCH_ID/evidence/P11/**
$E01_P11_RECEIPT
$E01_P11_HANDOFF
$E01_ARTIFACT_INDEX
$E01_RECEIPT_INPUT
$E01_PRIOR_RECEIPT_INDEX
```

必须证明：

```text
24 document arm-items = scored + arm_unavailable + runtime/evidence_unknown
170 page arm-items = scored/no_defect + page_missing + arm_unavailable + not_assessable + runtime_failed
2×source paragraphs = produced + confirmed_missing_on_available_page + page_missing + evidence_unknown + arm_unavailable + runtime_failed
2×fixed assets = present + confirmed_missing_on_available_page + page_missing + ambiguous + arm_unavailable + runtime_failed
2×furniture/grid/formula = scored + confirmed_missing_on_available_page + page_missing + no_denominator + unresolved + arm_unavailable + runtime_failed
all frozen reading-order edges×2 = preserved + inverted + page_missing + omitted_by_contract + unresolved + arm_unavailable + runtime_failed
detector page×subtype rows = defect + no_defect + page_missing + arm_unavailable + runtime_failed
```

每个 registry handler及其要求的 arm/direction/subtype stratum恰好一个 metric row；不得出现未登记 metric ID、`SKIPPED` 或空行。

## 10. 验收、receipt 与停止

执行者运行：

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval metrics verify-group --batch-id "$E01_BATCH_ID" --group pdf_layout_completeness --require-full-ledger
uv run --frozen --no-sync --project evaluation/e01 e01-eval ledger check-accounting --batch-id "$E01_BATCH_ID" --stage P11
uv run --frozen --no-sync --project evaluation/e01 e01-eval contracts verify-evaluator-bundle --bundle evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json --rehash-all --expected-handlers 81
uv run --frozen --no-sync --project evaluation/e01 e01-eval source-freeze verify --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" --deny-target-access --rehash-all --strict
PYTHONDONTWRITEBYTECODE=1 python -B evaluation/e01/bootstrap/verify_p01.py --repo-root "$E01_REPO_ROOT" --strict --rehash-all
```

先以`eval(e01): run PDF layout and conservation metrics`提交允许的去敏tracked ledgers/report，随即以P02 journal producer写`HEAD_ADVANCED`；此后不得再改变tracked HEAD。上述report或immutable evidence manifest必须保存每个handler/stratum status、两层ledger、两臂完整accounting、data/evidence/runtime failures及全部contract hash。

READY与blocked/aborted共用下列完整producer闭环；这是可执行合同，不是伪代码。identity前preflight失败不进入本块。

```bash
: "${E01_EXECUTOR_OUTCOME:?READY_FOR_VALIDATION or a closed non-ready outcome}"
: "${E01_TERMINAL_SEQUENCE:?next six-digit journal sequence}"
E01_ATTEMPT_IDENTITY="$E01_STAGE_DIR/attempt_identity.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt-chain --tip-acceptance "$E01_PREV_ACCEPTANCE" --tip-acceptance-sha256 "$E01_PREV_ACCEPTANCE_SHA256" --from P01 --through P10 --rehash-all --out "$E01_PRIOR_RECEIPT_INDEX"

E01_TEST_ARGS=()
E01_ARTIFACT_SPECS=(
  --artifact-spec "p11_contract_bundle|evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json|null|INTERNAL|application/json"
  --artifact-spec "p11_target_index|evaluation/e01/frozen/target/artifact_index.lock.json|null|INTERNAL|application/json"
)
E01_INPUT_IDS=(--input-artifact-id p11_contract_bundle --input-artifact-id p11_target_index)
E01_OUTPUT_IDS=()
case "$E01_EXECUTOR_OUTCOME" in
  READY_FOR_VALIDATION)
    uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-executor-test --attempt-identity "$E01_ATTEMPT_IDENTITY" --command-id p11_metric_group --argv-redacted-json "$(jq -cn --arg b "$E01_BATCH_ID" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","metrics","verify-group","--batch-id",$b,"--group","pdf_layout_completeness","--require-full-ledger"]')" --out "$E01_STAGE_DIR/tests/p11_metric_group.json" -- uv run --frozen --no-sync --project evaluation/e01 e01-eval metrics verify-group --batch-id "$E01_BATCH_ID" --group pdf_layout_completeness --require-full-ledger
    uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-executor-test --attempt-identity "$E01_ATTEMPT_IDENTITY" --command-id p11_accounting --argv-redacted-json "$(jq -cn --arg b "$E01_BATCH_ID" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","ledger","check-accounting","--batch-id",$b,"--stage","P11"]')" --out "$E01_STAGE_DIR/tests/p11_accounting.json" -- uv run --frozen --no-sync --project evaluation/e01 e01-eval ledger check-accounting --batch-id "$E01_BATCH_ID" --stage P11
    E01_TEST_ARGS=(--test-result "$E01_STAGE_DIR/tests/p11_metric_group.json" --test-result "$E01_STAGE_DIR/tests/p11_accounting.json")
    E01_ARTIFACT_SPECS+=(--artifact-spec "p11_operand_states|evaluation/e01/reports/$E01_BATCH_ID/ledgers/P11_operand_states.jsonl|null|INTERNAL|application/x-ndjson" --artifact-spec "p11_items|evaluation/e01/reports/$E01_BATCH_ID/ledgers/P11_items.jsonl|null|INTERNAL|application/x-ndjson" --artifact-spec "p11_metrics|evaluation/e01/reports/$E01_BATCH_ID/ledgers/P11_metrics.jsonl|null|INTERNAL|application/x-ndjson" --artifact-spec "p11_layout|evaluation/e01/reports/$E01_BATCH_ID/layout_geometry.json|null|INTERNAL|application/json" --artifact-spec "p11_assets|evaluation/e01/reports/$E01_BATCH_ID/fixed_assets.json|null|INTERNAL|application/json" --artifact-spec "p11_text|evaluation/e01/reports/$E01_BATCH_ID/page_text_layer.json|null|INTERNAL|application/json" --artifact-spec "p11_defects|evaluation/e01/reports/$E01_BATCH_ID/deterministic_visible_defects.json|null|INTERNAL|application/json")
    E01_OUTPUT_IDS=(--output-artifact-id p11_operand_states --output-artifact-id p11_items --output-artifact-id p11_metrics --output-artifact-id p11_layout --output-artifact-id p11_assets --output-artifact-id p11_text --output-artifact-id p11_defects)
    E01_RECEIPT_BRANCH=(--next-stage P12) ;;
  BLOCKED_EXTERNAL|BLOCKED_AUTHORITY|BLOCKED_PERMISSION|BLOCKED_PLAN_AMBIGUITY|ABORTED_PROTOCOL)
    : "${E01_BLOCK_CODE:?}"; : "${E01_BLOCK_EVIDENCE_REF:?}"
    uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-executor-test --attempt-identity "$E01_ATTEMPT_IDENTITY" --command-id p11_block_evidence --argv-redacted-json "$(jq -cn --arg p "$E01_BLOCK_EVIDENCE_REF" '["test","-f",$p]')" --out "$E01_STAGE_DIR/tests/p11_block_evidence.json" -- test -f "$E01_BLOCK_EVIDENCE_REF"
    E01_TEST_ARGS=(--test-result "$E01_STAGE_DIR/tests/p11_block_evidence.json")
    E01_ARTIFACT_SPECS+=(--artifact-spec "p11_block_evidence|$E01_BLOCK_EVIDENCE_REF|null|INTERNAL|application/json")
    E01_OUTPUT_IDS=(--output-artifact-id p11_block_evidence)
    E01_RECEIPT_BRANCH=(--next-stage NONE --block-code "$E01_BLOCK_CODE" --block-evidence-ref "$E01_BLOCK_EVIDENCE_REF") ;;
  *) exit 64 ;;
esac
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-artifact-index --attempt-identity "$E01_ATTEMPT_IDENTITY" "${E01_ARTIFACT_SPECS[@]}" --out "$E01_ARTIFACT_INDEX"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-receipt-input --attempt-identity "$E01_ATTEMPT_IDENTITY" --executor-agent-id "$E01_EXECUTOR_AGENT_ID" --executor-outcome "$E01_EXECUTOR_OUTCOME" "${E01_TEST_ARGS[@]}" --invariant plan_hashes_unchanged=true --invariant branch_unchanged=true --invariant worktree_unchanged=true --invariant protected_hashes_unchanged=true --invariant stage_scope_respected=true --invariant next_stage_started=false "${E01_INPUT_IDS[@]}" "${E01_OUTPUT_IDS[@]}" "${E01_RECEIPT_BRANCH[@]}" --out "$E01_RECEIPT_INPUT"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-journal-payload --attempt-identity "$E01_ATTEMPT_IDENTITY" --event-type TERMINAL_PREPARED --evidence-ref "artifact_index=$E01_ARTIFACT_INDEX" --evidence-ref "receipt_input=$E01_RECEIPT_INPUT" --evidence-ref "prior_index=$E01_PRIOR_RECEIPT_INDEX" --out "$E01_STAGE_DIR/journal/payloads/terminal_prepared.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control append-stage-journal --attempt-identity "$E01_ATTEMPT_IDENTITY" --sequence "$E01_TERMINAL_SEQUENCE" --event-type TERMINAL_PREPARED --payload "$E01_STAGE_DIR/journal/payloads/terminal_prepared.json" --out "$E01_STAGE_DIR/journal/events/$E01_TERMINAL_SEQUENCE.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-handoff --stage P11 --batch-id "$E01_BATCH_ID" --attempt-id "$E01_ATTEMPT_ID" --artifact-index "$E01_ARTIFACT_INDEX" --out "$E01_P11_HANDOFF"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-receipt --stage P11 --batch-id "$E01_BATCH_ID" --attempt-id "$E01_ATTEMPT_ID" --plan "$E01_STAGE_PLAN" --accepted-head "$E01_ACCEPTED_HEAD" --receipt-input "$E01_RECEIPT_INPUT" --handoff "$E01_P11_HANDOFF" --prior-receipt-index "$E01_PRIOR_RECEIPT_INDEX" --out "$E01_P11_RECEIPT"
test "$(jq -e '.next_stage_suggested == null' "$E01_RECEIPT_INPUT")" = true || test "$E01_EXECUTOR_OUTCOME" = READY_FOR_VALIDATION
```

blocked/aborted发布receipt后当前attempt已关闭；不得虚构metric/ledger或controller acceptance。恢复只能由主控先写disposition，再开`NEW_AFTER_DISPOSITION`连续新attempt；无receipt的turn中断才用`RESUME_OPEN`。

receipt 精确写入 `$E01_P11_RECEIPT`，handoff 精确写入 `$E01_P11_HANDOFF`。主控随后运行：

```bash
E01_P11_HEAD_SHA="$(jq -er '.head_sha | select(test("^[0-9a-f]{40}$"))' "$E01_P11_RECEIPT")"
E01_RECEIPT="$E01_P11_RECEIPT"
E01_HANDOFF="$E01_P11_HANDOFF"
E01_HEAD_SHA="$E01_P11_HEAD_SHA"
E01_VALIDATION_DIR=".runtime/e01/$E01_BATCH_ID/control/controller/validation/P11/$E01_ATTEMPT_ID"
: "${E01_ACCEPTANCE_OUTCOME:?controller must derive P11 acceptance outcome from sealed metric artifacts}"
case "$E01_ACCEPTANCE_OUTCOME" in STAGE_ACCEPTED|STAGE_ACCEPTED_WITH_DATA_FAILURES) ;; *) exit 64;; esac

uv run --frozen --no-sync --project evaluation/e01 e01-eval control begin-controller-validation \
  --batch-id "$E01_BATCH_ID" --stage P11 --attempt-id "$E01_ATTEMPT_ID" \
  --receipt "$E01_RECEIPT" --handoff "$E01_HANDOFF" \
  --expected-head "$E01_HEAD_SHA" --plan "$E01_STAGE_PLAN" \
  --expect-command p11.verify_stage_journal \
  --expect-command p11.verify_receipt \
  --expect-command p11.verify_handoff \
  --expect-command p11.verify_git_scope \
  --expect-command p11.verify_metric_group \
  --expect-command p11.verify_accounting \
  --expect-command p11.verify_contract_bundle \
  --expect-command p11.verify_source_freeze \
  --expect-command p11.verify_p01 \
  --out "$E01_VALIDATION_DIR/validation_intent.json"

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p11.verify_stage_journal \
  --argv-redacted-json "$(jq -cn --arg p "$E01_STAGE_DIR/attempt_identity.json" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-stage-journal","--attempt-identity",$p,"--strict","--rehash-all"]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p11.verify_stage_journal.json" \
  -- uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-stage-journal --attempt-identity "$E01_STAGE_DIR/attempt_identity.json" --strict --rehash-all

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p11.verify_receipt \
  --argv-redacted-json "$(jq -cn --arg p "$E01_RECEIPT" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-receipt","--receipt",$p,"--strict"]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p11.verify_receipt.json" \
  -- uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "$E01_RECEIPT" --strict

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p11.verify_handoff \
  --argv-redacted-json "$(jq -cn --arg p "$E01_RECEIPT" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-handoff","--receipt",$p,"--rehash-all"]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p11.verify_handoff.json" \
  -- uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "$E01_RECEIPT" --rehash-all

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p11.verify_git_scope \
  --argv-redacted-json "$(jq -cn --arg b "$E01_ACCEPTED_HEAD" --arg h "$E01_P11_HEAD_SHA" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-git-scope","--stage","P11","--base",$b,"--head",$h]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p11.verify_git_scope.json" \
  -- uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-git-scope --stage P11 --base "$E01_ACCEPTED_HEAD" --head "$E01_P11_HEAD_SHA"

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p11.verify_metric_group \
  --argv-redacted-json "$(jq -cn --arg b "$E01_BATCH_ID" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","metrics","verify-group","--batch-id",$b,"--group","pdf_layout_completeness","--require-full-ledger"]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p11.verify_metric_group.json" \
  -- uv run --frozen --no-sync --project evaluation/e01 e01-eval metrics verify-group --batch-id "$E01_BATCH_ID" --group pdf_layout_completeness --require-full-ledger

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p11.verify_accounting \
  --argv-redacted-json "$(jq -cn --arg b "$E01_BATCH_ID" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","ledger","check-accounting","--batch-id",$b,"--stage","P11"]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p11.verify_accounting.json" \
  -- uv run --frozen --no-sync --project evaluation/e01 e01-eval ledger check-accounting --batch-id "$E01_BATCH_ID" --stage P11

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p11.verify_contract_bundle \
  --argv-redacted-json '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","contracts","verify-evaluator-bundle","--bundle","evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json","--rehash-all","--expected-handlers","81"]' \
  --out "$E01_VALIDATION_DIR/verifier_results/p11.verify_contract_bundle.json" \
  -- uv run --frozen --no-sync --project evaluation/e01 e01-eval contracts verify-evaluator-bundle --bundle evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json --rehash-all --expected-handlers 81

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p11.verify_source_freeze \
  --argv-redacted-json "$(jq -cn --arg r "$E01_REPO_ROOT" --arg b "$E01_BATCH_ID" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","source-freeze","verify","--repo-root",$r,"--batch-id",$b,"--deny-target-access","--rehash-all","--strict"]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p11.verify_source_freeze.json" \
  -- uv run --frozen --no-sync --project evaluation/e01 e01-eval source-freeze verify --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" --deny-target-access --rehash-all --strict

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p11.verify_p01 \
  --argv-redacted-json "$(jq -cn --arg r "$E01_REPO_ROOT" '["env","PYTHONDONTWRITEBYTECODE=1","python","-B","evaluation/e01/bootstrap/verify_p01.py","--repo-root",$r,"--strict","--rehash-all"]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p11.verify_p01.json" \
  -- env PYTHONDONTWRITEBYTECODE=1 python -B evaluation/e01/bootstrap/verify_p01.py --repo-root "$E01_REPO_ROOT" --strict --rehash-all

uv run --frozen --no-sync --project evaluation/e01 e01-eval control seal-controller-verifier-index \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" \
  --results-dir "$E01_VALIDATION_DIR/verifier_results" \
  --out "$E01_VALIDATION_DIR/verifier_index.lock.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-controller-acceptance \
  --validation-intent "$E01_VALIDATION_DIR/validation_intent.json" \
  --verifier-index "$E01_VALIDATION_DIR/verifier_index.lock.json" \
  --acceptance-outcome "$E01_ACCEPTANCE_OUTCOME" \
  --out ".runtime/e01/$E01_BATCH_ID/control/controller/accepted/P11.json"
```

`STAGE_ACCEPTED` 只用于全部 P11 metric rows terminal 且 sealed metric artifacts 无 data failure；若仅有合法的 arm/item data/evidence failure或已完整记账的handler runtime failure、但两层ledger/accounting/合同仍完整，则用 `STAGE_ACCEPTED_WITH_DATA_FAILURES`。只有control/contract/protocol失败或authority failure不得写 acceptance。九个实际 verifier 命令必须 frozen、no-sync、只读，除 canonical `validation/P11/$E01_ATTEMPT_ID` 与 `accepted/P11.json` 外不得产生 controller 文件。acceptance 写成后主控才可开启 P12；不得生成 P12 candidates。
