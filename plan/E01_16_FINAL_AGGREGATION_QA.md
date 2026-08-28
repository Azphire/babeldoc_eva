# P16 执行计划：三项派生指标、不可变 ledger 合并与最终 QA

## 1. 本阶段边界

本计划只供P16专用写入Agent `e01_p16_executor`执行。P15已由主控验收后，主控才可创建并派发本Agent。P16只能：

1. 创建 P02 明确归属 P16 的三个派生 terminal metric row；
2. 按原 row hash 不变地合并 P11–P15 owner ledgers；
3. 运行 P06 冻结的 reporter、全局 accounting、保护哈希、secret 与可复现性检查；
4. 写固定文件名的最终报告、handoff 和 receipt。

P16 不得 backfill、重写或“修正”P07/P10–P15 operand-state row或P11–P15 handler-item/metric row，不得修改分母、阈值、prompt、review、运行结果、capability whitelist 或产品。发现已验收owner stage错误时，executor写失败证据与`executor_outcome=ABORTED_PROTOCOL`关闭receipt，主控据此令当前batch=`PAUSED_PROTOCOL`并向用户报告；主控不得在当前batch重开或改写已验收stage。只有用户明确授权全新batch后才能从责任owner stage重新执行。

## 2. 必填环境变量与阶段入口

```bash
: "${E01_BATCH_ID:?主控必须提供 E01_BATCH_ID}"
: "${E01_STAGE_ID:?主控必须提供字面量 P16}"
: "${E01_STAGE_PLAN:?主控必须提供repo-relative canonical P16 plan path}"
: "${E01_ATTEMPT_MODE:?NEW, RESUME_OPEN, or NEW_AFTER_DISPOSITION}"
: "${E01_CONTROLLER_DISPOSITION:?canonical path or NONE}"
: "${E01_CONTROLLER_DISPOSITION_SHA256:?sha256 or NONE}"
: "${E01_ACCEPTED_HEAD:?主控必须提供 P15 accepted HEAD}"
: "${E01_BASE_SHA:?主控必须提供本次派发瞬间的 working base HEAD}"
: "${E01_DISPATCH_GENERATION:?主控必须提供六位 dispatch generation}"
: "${E01_PREV_ACCEPTANCE:?主控必须提供 P15 controller acceptance 的精确路径}"
: "${E01_PREV_ACCEPTANCE_SHA256:?主控必须提供 P15 acceptance SHA-256}"
: "${E01_PREV_RECEIPT:?主控必须提供 P15 receipt 的精确路径}"
: "${E01_PREV_RECEIPT_SHA256:?主控必须提供 P15 receipt SHA-256}"
: "${E01_PREV_HANDOFF:?主控必须提供 P15 handoff 的精确路径}"
: "${E01_PREV_HANDOFF_SHA256:?主控必须提供 P15 handoff SHA-256}"
: "${E01_PREV_ATTEMPT_ID:?主控必须提供已接受的 P15 attempt ID}"
: "${E01_ATTEMPT_ID:?主控必须提供本阶段 attempt ID，例如 attempt-001}"

case "${E01_BATCH_ID}" in e01-?*) ;; *) echo "invalid E01_BATCH_ID" >&2; exit 64;; esac
case "${E01_BATCH_ID}" in *[!A-Za-z0-9._-]*|*..*) echo "unsafe E01_BATCH_ID" >&2; exit 64;; esac
test "${E01_STAGE_ID}" = P16
case "${E01_ACCEPTED_HEAD}" in ''|*[!0-9a-f]*) echo "invalid E01_ACCEPTED_HEAD" >&2; exit 64;; esac
case "${#E01_ACCEPTED_HEAD}" in 40|64) ;; *) echo "invalid E01_ACCEPTED_HEAD length" >&2; exit 64;; esac
case "${E01_BASE_SHA}" in ''|*[!0-9a-f]*) echo "invalid E01_BASE_SHA" >&2; exit 64;; esac
case "${#E01_BASE_SHA}" in 40|64) ;; *) echo "invalid E01_BASE_SHA length" >&2; exit 64;; esac
case "${E01_DISPATCH_GENERATION}" in [0-9][0-9][0-9][0-9][0-9][0-9]) ;; *) echo "invalid E01_DISPATCH_GENERATION" >&2; exit 64;; esac
case "${E01_ATTEMPT_MODE}" in
  NEW) test "${E01_ATTEMPT_ID}" = attempt-001; test "${E01_DISPATCH_GENERATION}" = 000001; test "${E01_ACCEPTED_HEAD}" = "${E01_BASE_SHA}"; test "${E01_CONTROLLER_DISPOSITION}" = NONE; test "${E01_CONTROLLER_DISPOSITION_SHA256}" = NONE ;;
  NEW_AFTER_DISPOSITION) test "${E01_DISPATCH_GENERATION}" = 000001; test "${E01_CONTROLLER_DISPOSITION}" != NONE; test "${E01_CONTROLLER_DISPOSITION_SHA256}" != NONE ;;
  RESUME_OPEN) test "${E01_CONTROLLER_DISPOSITION}" = NONE; test "${E01_CONTROLLER_DISPOSITION_SHA256}" = NONE ;;
  *) echo "invalid E01_ATTEMPT_MODE" >&2; exit 64 ;;
esac
case "${E01_PREV_ATTEMPT_ID}" in attempt-[0-9][0-9][0-9]) ;; *) echo "invalid E01_PREV_ATTEMPT_ID" >&2; exit 64;; esac
case "${E01_ATTEMPT_ID}" in attempt-[0-9][0-9][0-9]) ;; *) echo "invalid E01_ATTEMPT_ID" >&2; exit 64;; esac

E01_REPO_ROOT="$(git rev-parse --show-toplevel)"
cd "${E01_REPO_ROOT}"
export PYTHONDONTWRITEBYTECODE=1
export UV_NO_SYNC=1
test "${E01_STAGE_PLAN}" = "plan/E01_16_FINAL_AGGREGATION_QA.md"

# 直接前驱只读 preflight 必须先于 attempt identity。失败即停止且不创建 P16
# attempt、artifact index、handoff 或 receipt。
git cat-file -e "${E01_ACCEPTED_HEAD}^{commit}"
git cat-file -e "${E01_BASE_SHA}^{commit}"
test "$(git rev-parse HEAD)" = "${E01_BASE_SHA}"
git merge-base --is-ancestor "${E01_ACCEPTED_HEAD}" "${E01_BASE_SHA}"
test -f "${E01_STAGE_PLAN}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-accepted-predecessor \
  --acceptance "${E01_PREV_ACCEPTANCE}" --acceptance-sha256 "${E01_PREV_ACCEPTANCE_SHA256}" \
  --receipt "${E01_PREV_RECEIPT}" --receipt-sha256 "${E01_PREV_RECEIPT_SHA256}" \
  --handoff "${E01_PREV_HANDOFF}" --handoff-sha256 "${E01_PREV_HANDOFF_SHA256}" \
  --attempt-id "${E01_PREV_ATTEMPT_ID}" --expected-stage P15 \
  --batch-id "${E01_BATCH_ID}" --accepted-head "${E01_ACCEPTED_HEAD}" --strict
test "$(uv run --frozen --no-sync --project evaluation/e01 e01-eval control accepted-head --acceptance "${E01_PREV_ACCEPTANCE}")" = "${E01_ACCEPTED_HEAD}"

# NEW/NEW_AFTER_DISPOSITION/RESUME_OPEN 的双 HEAD/disposition 语义完全采用 P02；
# accepted head 永远是 P15 logical accepted head，base 是本次 current working base。
# 所有 P16 scope/diff 从 accepted head 起算，不能从恢复 base 截断。
E01_STAGE_DIR=".runtime/e01/${E01_BATCH_ID}/control/stages/${E01_STAGE_ID}/${E01_ATTEMPT_ID}"
E01_ATTEMPT_IDENTITY="${E01_STAGE_DIR}/attempt_identity.json"
E01_ARTIFACT_INDEX="${E01_STAGE_DIR}/artifact_index.json"
E01_RECEIPT_INPUT="${E01_STAGE_DIR}/receipt_write_input.json"
E01_STAGE_HANDOFF="${E01_STAGE_DIR}/handoff_manifest.json"
E01_STAGE_RECEIPT="${E01_STAGE_DIR}/receipt.json"
E01_FINAL_DIR="evaluation/e01/reports/${E01_BATCH_ID}/final"

# preflight 通过后，这是第一条会写本批控制状态的命令。
uv run --frozen --no-sync --project evaluation/e01 e01-eval control init-stage-attempt \
  --batch-id "${E01_BATCH_ID}" --stage P16 --attempt-id "${E01_ATTEMPT_ID}" \
  --mode "${E01_ATTEMPT_MODE}" --dispatch-generation "${E01_DISPATCH_GENERATION}" \
  --accepted-head "${E01_ACCEPTED_HEAD}" --working-base "${E01_BASE_SHA}" \
  --controller-disposition "${E01_CONTROLLER_DISPOSITION}" \
  --controller-disposition-sha256 "${E01_CONTROLLER_DISPOSITION_SHA256}" \
  --plan "${E01_STAGE_PLAN}" \
  --out "${E01_ATTEMPT_IDENTITY}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-stage-journal \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --strict --rehash-all

# attempt identity durable后才允许其余业务读取、写入或mkdir。
E01_EXTERNAL_TMP="$(mktemp -d "${TMPDIR:-/tmp}/e01-P16-XXXXXX")"
E01_EXTERNAL_TMP="$(realpath "${E01_EXTERNAL_TMP}")"
case "${E01_EXTERNAL_TMP}" in "${E01_REPO_ROOT}"|"${E01_REPO_ROOT}/"*) echo "temp root must be outside repo" >&2; exit 64;; esac
export TMPDIR="${E01_EXTERNAL_TMP}"
export UV_CACHE_DIR="${E01_EXTERNAL_TMP}/uv-cache"
mkdir -p "${UV_CACHE_DIR}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt-chain \
  --tip-acceptance "${E01_PREV_ACCEPTANCE}" \
  --tip-acceptance-sha256 "${E01_PREV_ACCEPTANCE_SHA256}" \
  --from P01 --through P15 --rehash-all \
  --out "${E01_STAGE_DIR}/accepted_receipts_P01_P15.json"
E01_PRIOR_RECEIPT_INDEX="${E01_STAGE_DIR}/accepted_receipts_P01_P15.json"
test -f "${E01_PRIOR_RECEIPT_INDEX}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval contracts verify-evaluator-bundle \
  --bundle evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json --rehash-all --expected-handlers 81
```

`init-stage-attempt` 已绑定 `DISPATCH_BOUND`；P16 随后必须通过 P02 journal writer
顺序绑定 `PREDECESSOR_VERIFIED`、derive/finalize/report/QA 里程碑、每个提交后的
`HEAD_ADVANCED`，RESUME 时还要用 `RECOVERED_HEAD_ADVANCE` 绑定上次 checkpoint
后的完整连续 commits，最后以 `TERMINAL_PREPARED` 同时绑定 artifact index、
receipt input 与 `accepted_receipts_P01_P15.json` hash。只允许同 attempt 的连续
sequence 与 canonical payload/event 路径；禁止 latest/mtime/最大编号发现或 JSONL。
最终receipt必须由writer派生并验证
`accepted_head_sha=E01_ACCEPTED_HEAD`、`last_dispatch_base_sha=E01_BASE_SHA`、
`head_sha=current HEAD`与immutable `attempt_origin_sha`；scope/diff只从accepted head起算。

receipt chain 必须恰含 P01–P15 各一个已验收 receipt，stage、batch、base/head 链连续。任一检查失败停止，不生成最终报告。

`${E01_PRIOR_RECEIPT_INDEX}` 每个 entry 必须恰含 `stage_id,attempt_id,acceptance_path,acceptance_sha256,receipt_path,receipt_sha256,handoff_manifest_path,handoff_manifest_sha256,accepted_head_sha`，并逐项重验 controller accepted record；禁止 receipt tip、`latest` 或目录排序。只有主控能创建 `.runtime/e01/${E01_BATCH_ID}/control/controller/accepted/P15.json`，执行者无权写 acceptance。

## 2.1 工具与 fork 决策

P16 只从 P02 `contracts/tool_strategy.v1.json` 读取 immutable
`object_id/tool_strategy`，另写本阶段 action；“聚合已验收结果”不是新的
`REUSE_UNCHANGED` strategy：

| 冻结对象 | immutable `tool_strategy` | P16 `stage_action` |
| --- | --- | --- |
| P06 三项派生与 arm-neutral join harness | `NEW_IMPLEMENTATION` | `AGGREGATE_EXISTING_RESULTS` |
| P06 ledger finalizer/reporter | `NEW_IMPLEMENTATION` | `AGGREGATE_EXISTING_RESULTS` |
| P06 final verifier/secret scanner | `NEW_IMPLEMENTATION` | `VALIDATE_FROZEN_IMPLEMENTATION` |
| P01–P15 accepted rows、locks、handoffs | `READ_ONLY_REFERENCE` | `CONSUME_READ_ONLY` |

每行只写 `stage_id=P16,object_id,stage_action,evidence_refs[]`，strategy 只由对象
registry提供，不能在 action ledger 复制/覆写。不 fork 产品工具、旧评测脚本或
功能项目 reporter；不创建 reviewer、不调用模型/API、不重新测量 PDF/术语/接缝。
发现已验收 owner-stage 错误时当前 batch 固定 `PAUSED_PROTOCOL`并报告用户；
P16 不回退、不重开、不改写或临时补算法。只有用户授权新 batch 后才能重做 owner。

## 3. 必须重新哈希的前置输入

P16 从 P15 handoff 和 receipt chain 获取并重哈希：

```text
evaluation/e01/frozen/audit/product_tree.lock.json
evaluation/e01/frozen/audit/batch_identity.lock.json
evaluation/e01/frozen/audit/source_manifest.lock.json
evaluation/e01/frozen/audit/annotation_inventory.lock.json
evaluation/e01/frozen/audit/historical_artifacts.lock.json
evaluation/e01/frozen/audit/upstream_capabilities.lock.json
evaluation/e01/frozen/audit/tool_reuse.lock.json
evaluation/e01/frozen/audit/protected_paths.lock.json
evaluation/e01/contracts/status_contract.v1.json
evaluation/e01/contracts/metric_registry.v1.json
evaluation/e01/contracts/tool_strategy.v1.json
evaluation/e01/contracts/stage_action.v1.json
evaluation/e01/contracts/operand_universe_registry.v1.json
evaluation/e01/contracts/operand_view_registry.v1.json
evaluation/e01/contracts/expected_result_predicate_matrix.v1.json
evaluation/e01/schemas/operand_state.schema.json
evaluation/e01/schemas/handler_item_result.schema.json
evaluation/e01/schemas/metric_result.schema.json
evaluation/e01/contracts/aggregation_contract.v1.json
evaluation/e01/contracts/report_contract.v1.json
evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json
evaluation/e01/frozen/run/run_manifest.lock.json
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
evaluation/e01/frozen/source/glossary_universe.lock.json
evaluation/e01/frozen/source/evaluation_freeze.lock.json
evaluation/e01/frozen/target/artifact_index.lock.json
evaluation/e01/frozen/target/item_universes.lock.json
evaluation/e01/frozen/target/comparability.lock.json
evaluation/e01/reports/${E01_BATCH_ID}/translation_run_summary.json
evaluation/e01/reports/${E01_BATCH_ID}/ledgers/P11_operand_states.jsonl
evaluation/e01/reports/${E01_BATCH_ID}/ledgers/P11_items.jsonl
evaluation/e01/reports/${E01_BATCH_ID}/ledgers/P11_metrics.jsonl
evaluation/e01/reports/${E01_BATCH_ID}/ledgers/P12_operand_states.jsonl
evaluation/e01/reports/${E01_BATCH_ID}/ledgers/P12_items.jsonl
evaluation/e01/reports/${E01_BATCH_ID}/ledgers/P12_metrics.jsonl
evaluation/e01/reports/${E01_BATCH_ID}/ledgers/P13_operand_states.jsonl
evaluation/e01/reports/${E01_BATCH_ID}/ledgers/P13_items.jsonl
evaluation/e01/reports/${E01_BATCH_ID}/ledgers/P13_metrics.jsonl
evaluation/e01/reports/${E01_BATCH_ID}/automated_gpt4o_seam_mqm.json
evaluation/e01/reports/${E01_BATCH_ID}/ledgers/P14_items.jsonl
evaluation/e01/reports/${E01_BATCH_ID}/ledgers/P14_metrics.jsonl
evaluation/e01/reports/${E01_BATCH_ID}/agent_proxy_results.json
evaluation/e01/reports/${E01_BATCH_ID}/agent_proxy_agreement.json
evaluation/e01/reports/${E01_BATCH_ID}/agent_proxy_ltcr_recomputed.json
evaluation/e01/reports/${E01_BATCH_ID}/ledgers/P15_items.jsonl
evaluation/e01/reports/${E01_BATCH_ID}/ledgers/P15_metrics.jsonl
evaluation/e01/reports/${E01_BATCH_ID}/capability_matrix.json
evaluation/e01/reports/${E01_BATCH_ID}/capability_expected_status_verification.json
evaluation/e01/reports/${E01_BATCH_ID}/decision_reference_validity.json
evaluation/e01/reports/${E01_BATCH_ID}/pathological_failure_catalog.json
evaluation/e01/reports/${E01_BATCH_ID}/pathological_failure_analysis.md
evaluation/e01/reports/${E01_BATCH_ID}/pathology_residual_proxy_reviews.json
evaluation/e01/reports/${E01_BATCH_ID}/agent_proxy_residual_acceptance.json
.runtime/e01/${E01_BATCH_ID}/mqm-auto/anonymous_results.lock.jsonl
.runtime/e01/${E01_BATCH_ID}/blind/sealed_automated_mqm_map.json
.runtime/e01/${E01_BATCH_ID}/blind/sealed_blind_map.json
.runtime/e01/${E01_BATCH_ID}/proxy/target/final/all_families.lock.json
```

全部 path 必须由对应 handoff 登记；通配目录不能替代 artifact manifest。若 source denominator lock 的实际文件名由 P07 合同拆分，P16 按 P07 handoff 中逐文件 artifact ID 验证，不能 glob 后静默漏文件。

## 4. P16 唯一可写的三个注册 metric row

P16 新建 `evaluation/e01/reports/${E01_BATCH_ID}/ledgers/P16_metrics.jsonl`，且只允许以下三个 ID：

```text
diagnostic.upstream_configuration_comparability
comparison.historical_vs_new_upstream_descriptive
agreement.automated_gpt4o_vs_agent_proxy
```

每个 ID 必须按 registry 展开 `cross_arm × subtype_id=all × document|direction|overall` 的全部合法 row keys；下述判定逐 stratum 应用，不能用一个 overall row 代替 12 个 document rows和2个 direction rows。

这三个ID无论 `execution_status` 成功或非成功，`measurement_method` 都固定为 `DETERMINISTIC`、`claim_scope` 都固定为 `DIAGNOSTIC`；status/reason只控制数值、coverage与publishable，不能把scope改成`NONE`。

### 4.1 Upstream configuration comparability

它测量历史输出与新 GPT-4o+人工 glossary 输出是否只有预先声明的 glossary intervention 差异，逐项检查 P06 冻结的 11 字段：`source_pdf_sha256`、`product_tree_or_commit`、`dependency_lock`、`provider`、`requested_model_alias`、`actual_model`、`prompt_and_non_glossary_config_digest`、`temperature`、`layout_output_argv_digest`、`cache_policy`、`auto_glossary_policy`。human glossary 文件与启用状态是唯一允许差异。

- P10 证据全部已知、除声明 intervention 外均相同：`SUCCESS/NONE + DETERMINISTIC/DIAGNOSTIC`，`numerator=11,denominator=11,value=1`；
- 任一关键字段 unknown 或存在额外差异：`NOT_EVALUABLE/NONCOMPARABLE_ARMS + DETERMINISTIC/DIAGNOSTIC`；
- joiner 自身异常：`FAILED/EVALUATOR_RUNTIME_ERROR`。

### 4.2 Historical-vs-new descriptive comparison

它只比较两个 upstream 配置在共同可评分 item 上的绝对值和逐 item 描述性差，不估计新增机制效果。

唯一 primary operand 是同一 `arm_neutral_seam_pair_key` 下 historical/new 两个
`arm_seam_operand_key` 的 P14 A/B proxy total penalty（accuracy + fluency）。禁止按
arm-specific key直接相等、row order或文本匹配。对每个 paired neutral key 固定
`d_i = new_total_i - historical_total_i`；document row 为
`numerator=sum(d_i), denominator=paired_seams, value=mean(d_i)`，direction/overall 对
有值 document mean 等权 macro。负值表示 new penalty 较低。报告可以展示其他 owner
metric 的 absolute/delta secondary tables，但不得换成terminal primary；每个组成量
保存neutral key、两个arm operand keys与source row/item hash。

- comparability 为 SUCCESS 且至少一个合法 paired item：`SUCCESS/NONE + DETERMINISTIC/DIAGNOSTIC`；逐 arm absolute、paired coverage、差值和方向分别报告；
- comparability业务终态为`NOT_EVALUABLE/*`：`NOT_EVALUABLE/NONCOMPARABLE_ARMS + DETERMINISTIC/DIAGNOSTIC`；comparability为`FAILED/EVALUATOR_RUNTIME_ERROR`或`FAILED/PROTOCOL_VALIDATION_FAILED`时逐字传播同一合法CROSS failure pair，但本 P16 handler 的 claim scope 仍固定为`DIAGNOSTIC`；
- 任一必需 arm output 不可用：`NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE + DETERMINISTIC/DIAGNOSTIC`；
- 两臂存在但没有任何合法paired operand：`NOT_EVALUABLE/NO_VALID_TREATMENT + DETERMINISTIC/DIAGNOSTIC`；
- 已登记join输入缺失、hash/schema不符：`FAILED/PROTOCOL_VALIDATION_FAILED`；joiner程序异常：`FAILED/EVALUATOR_RUNTIME_ERROR`。

即使 SUCCESS，也不得做因果、显著性或跨出版物泛化声明。

### 4.3 Automated GPT-4o vs Agent proxy agreement

它只按 P02 的 post-unblind arm-neutral identity连接 P13 与 P14：

```text
arm_neutral_seam_pair_key = SHA256(LP("e01-arm-neutral-seam-pair-v1", canonical_source_seam_id))
arm_seam_operand_key = SHA256(LP("e01-arm-seam-operand-v1", arm_neutral_seam_pair_key, operand_arm_id))
```

P16必须先验证25个唯一neutral keys，每key恰有historical/new两个不同arm operand keys，
共50个operand；P13与P14各自namespace到这50个operand均是总双射。连接键只能是
`arm_neutral_seam_pair_key + explicit operand_arm_id`，并核对arm-specific operand key、
source seam provenance和join-contract hash。C consensus只作secondary sensitivity，
不替换A/B主分。两个原始匿名namespace必须不相交；缺key、额外key、同neutral key
缺臂/重臂或provenance不一致均为`FAILED/PROTOCOL_VALIDATION_FAILED`，不得按匿名ID、
row位置、输出文件名或文本近似配对。

因为 registry 的 `subtype_id` 固定为字面量 `all`，terminal row 的 primary `value` 必须是 P06 合同冻结的 automated total 与 proxy A/B-mean total 之间 Spearman；强制 secondary fields 恰为 `spearman_accuracy`、`spearman_fluency`、`pearson_total`、`mad_total`、`paired_count`、`eligible_count`、`paired_coverage`、`c_consensus_sensitivity`。secondary 不能拆成未登记 subtype 或另造 metric ID；全部 join 只按neutral pair key+显式arm，缺失不能补 0。

- P13/P14 owner metric 均非 FAILED，且至少三个合法 paired item、两组 rank 方差均非零：`SUCCESS/NONE + DETERMINISTIC/DIAGNOSTIC`；
- 任一对应 owner row 为 `NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE`：派生 row 同为 `NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE`；
- 两边存在但无法建立共同 item identity：`NOT_EVALUABLE/NO_VALID_TREATMENT + DETERMINISTIC/DIAGNOSTIC`；共同 identity 已建立但合法paired item少于三个或任一rank方差为零：`NOT_APPLICABLE/NO_DENOMINATOR + DETERMINISTIC/DIAGNOSTIC`。两类都报告 paired coverage，不能互换 reason；
- P14必需proxy row为`FAILED/REVIEW_FAILED`：派生row=`FAILED/REVIEW_FAILED`；P13/P14必需owner row为`FAILED/EVALUATOR_RUNTIME_ERROR`：派生row=`FAILED/EVALUATOR_RUNTIME_ERROR`；任一owner为`FAILED/PROTOCOL_VALIDATION_FAILED`，或已登记join evidence缺失、hash/schema不符：派生row=`FAILED/PROTOCOL_VALIDATION_FAILED`；
- joiner 异常：`FAILED/EVALUATOR_RUNTIME_ERROR`。

P13 已在自己的受控 finalize 中等待50个anonymous MQM item全部锁定后完成自动MQM解盲并发布canonical-key ledger；P14也只在全部proxy role/family locks后完成自身解盲并发布另一份canonical-key ledger。P16必须验证两类unlock event、sealed input hashes、join-contract hash与owner rows，再按同一canonical key join；P16不持有未解盲packet、不执行任何解盲、不运行新judge/reviewer，也不改变P13/P14结果。

所有 P14 agreement rows 还必须通过 formula provenance 复核：每个 document/direction/overall/page-label stratum 的 κ 来自该 stratum 原子 A/B pairs 的 pooled confusion matrix；direction/overall 不能是 document κ 的 macro average。若 provenance 显示 macro-of-κ 或缺原子 confusion matrix，owner row 属协议失败，P16 不得重算掩盖。

## 5. 不可变 ledger 合并

`ledger finalize` 必须：

1. 重哈希 `contracts/expected_result_predicate_matrix.v1.json`，对全部81个handler按registry逐一展开每个合法 arm/subtype/stratum/value row key；
2. P11–P15 row 逐 byte/canonical-row hash 复制到最终 ledger，保存 `producer_stage` 和 `source_row_sha256`；
3. 只追加第4节三个 P16 rows；
4. 拒绝 duplicate row key、owner mismatch、last-write-wins、缺行自动补非成功值或任何 field mutation；
5. operand-state rows与handler-item rows分开复制，各自保存producer row hash；不得把两层合并成旧式item outcome，也不重算原状态/结果。

全81矩阵验证不是“每个metric ID出现一次”。对每个展开row key，P16必须：重算
registry row hash；按priority从1连续执行该arm的
`expected_result_predicates[]`；从已哈希operand/accounting事实计算全部 `when_all`
atoms；证明且只证明一个predicate命中；逐字比较实际
`execution_status,reason_code,measurement_method,claim_scope,expected_predicate_id,
expected_predicate_inputs_sha256`。最终row-key集合必须与matrix展开集合完全相等，
无漏row、extra、duplicate、alias或跨arm传播。P15第5节只是P15 owner子集，不能替代
这项81-handler验证；P16也不能从allowed pair中现场择一。

terminal row 唯一键严格是：

```text
metric_id × arm_id × subtype_id × stratum_type × stratum_value
```

`subtype_id` 无细分时也必须写字面量 `all`，不能为 null。若 `K` 是 registry 按 allowed arms/subtypes/strata 与冻结 strata values 展开的实际 terminal row-key 数，则必须满足：

defect taxonomy 的 10 类只允许出现在 `subtype_id`，不得同时作为 stratum；禁止构造 subtype×缺陷类别的 10×10 product。defect handlers 的合法 strata 只有 registry 列出的 `document,direction,overall,page_label`。`conservation.page_count` 只有 `document,direction,overall`，不得生成 page-label row。

```text
K = unique terminal metric row keys in final ledger
P16-owned metric IDs = 3
P16-owned terminal row keys = registry 对这三个 ID 展开的精确 key 集合
mutated P11–P15 metric rows = 0
mutated predecessor operand-state rows = 0
mutated P11–P15 handler-item rows = 0
missing owner row keys = 0
duplicate owner row keys = 0
```

P16 可以从不可变 rows 聚合报告，但不得把聚合值写回 owner row。

`ledger finalize` 的三份canonical内部输出固定为
`evaluation/e01/reports/${E01_BATCH_ID}/ledgers/final_operand_states.jsonl`、
`final_handler_items.jsonl`、`final_metrics.jsonl`；三者分别只装一种schema。
最终 `final/item_execution_ledger.jsonl` 是 `final_handler_items.jsonl` 的发布视图，
不得混入operand状态；operand账本由artifact index/handoff单独保留并由final verifier
重哈希。任何“一个item ledger同时放九种operand状态和六种handler outcome”的文件
都必须拒绝。

对 P14 `FAILED/REVIEW_FAILED` 必须重验 membership propagation：只有包含 invalid required item 的 document、对应 direction、overall，以及 visual handler中该 item 每个所属 page-label row 可以失败；其他 document/direction/page-label 不得被连带污染。受影响 row 必须保留 partial counts/evidence 但 `publishable=false`，reporter 不得展示其 partial value 为正式分数。

## 6. 全 universe accounting

所有变量从冻结 lock 读取并在报告中写实际整数：`N_occ`=source term occurrence 数，`C_full`=full column transition 数，`P_source/R_order/S_query/I_pure`=source paragraph、reading-order、search-query、pure-image page 数，`A_fixed/F_furniture/G_grid/Q_formula`=fixed asset、page furniture、grid、formula fixture 数，`N_official`=official editorial site 数，`M/R_raw/R_pdf/B`=P14 alignment、raw mismatch、PDF mismatch、mid-unit proxy 数。outcome 集合与 official count 必须使用这里的不同全名，不得复用单字母变量。

P16 必须分别验证两层，禁止把 operand 状态复制成 handler outcome。

`operand_state.v1` 唯一键为
`operand_universe_id × operand_arm_id × canonical_item_id`；封闭状态为：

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

每个universe key只能由registry指定的terminal producer写一条；P16逐行验证其合法
status/reason pair、producer stage、contract hash与evidence。`ARM_UNAVAILABLE`只表示
整臂artifact absent/invalid；`PAGE_MISSING`只表示有效PDF内缺页；
`EXPECTED_TARGET_ITEM_MISSING`只表示arm与页有效但冻结expected unit缺失。
`OUTPUT_MISSING`非法。

`handler_item_result.v1` 唯一键为
`metric_id × operand_universe_id × operand_key × subtype_id`；封闭 outcome 仅为：

```text
SCORED
NO_DEFECT
NOT_SCORED_OPERAND_STATE
OMITTED_BY_CONTRACT
REVIEW_FAILED
RUNTIME_FAILED
```

operand非`AVAILABLE`时对应handler item只能是`NOT_SCORED_OPERAND_STATE`，并逐字引用
唯一 `operand_state_path/operand_state_sha256`；`PAGE_MISSING`、`ARM_UNAVAILABLE`等
绝不能出现在handler `item_outcome`。`OMITTED_BY_CONTRACT`必须有冻结predicate，
`REVIEW_FAILED|RUNTIME_FAILED`按membership传播metric FAILED。

因此每个universe先验证
`|U| = sum(operand_status in nine-state enum)`且每个operand key恰一row；再对每个
handler展开其应消费的operand/subtype集合，验证每个handler-item key恰一row并满足
上述映射。下面的专用bucket只是operand partition或handler结果的二次投影，不能替代
任一层闭合检查。

必须验证：

```text
12 historical samples = 12 unique valid baseline PDFs
12 translation rows = SUCCEEDED + TERMINAL_FAILED + BLOCKED_EXTERNAL
12 translation rows = 12 durable launch intents = 12 rows with process_spawn_count == 1
0 translation rows = no-spawn + active + ambiguous + unattempted

25 source-only positive seam operands = count_operand_states(source_positive_seam)
N_occ source-only term occurrence operands = count_operand_states(source_term_occurrence)
C_full source-only column-transition operands = count_operand_states(source_column_transition)

24 document_arm operands = count_operand_states(document_arm)
170 page_arm operands = count_operand_states(page_arm)
206 page-label-arm memberships = 103 frozen source label assignments * 2 arms
page-label report rows count each membership once; document/direction/overall count each of 170 page_arm items once
50 positive_seam_arm operands = count_operand_states(positive_seam_arm)
25 arm_neutral_seam_pair_key rows; each has exactly one historical and one new arm_seam_operand_key
P13 canonical operand-key set = P14 canonical operand-key set = those same 50 operands
50 P13 automated_mqm_items_v1 supporting operand states = count_rows(P13_operand_states.jsonl)
P13 supporting operand-key set = those same 50 positive_seam_arm operands（逐项引用P12 primary operand path/hash）
100 P13 handler items = 50 mqm.automated_gpt4o_accuracy + 50 mqm.automated_gpt4o_fluency
each of the 50 P13 operand keys has exactly one accuracy handler item and one fluency handler item; no merged, missing, duplicate, or extra handler row
146 page_boundary_arm operands = count_operand_states(page_boundary_arm)
2*C_full column_transition_arm operands = count_operand_states(column_transition_arm)
48 scoped_column_truth_arm operands = count_operand_states(scoped_column_truth_arm)
214 glossary_decision_arm operands = count_operand_states(glossary_decision_arm)
2*N_occ term_occurrence_arm operands = count_operand_states(term_occurrence_arm)
106 page_kind_arm operands = count_operand_states(page_kind_arm)
historical drop_cap_keep_arm operands = 4; new drop_cap_keep_arm operands = 4; total = 8
historical/new keep-en branch membership = 0; historical/new flatten branch membership = 0
2*A_fixed fixed_asset_arm operands = count_operand_states(fixed_asset_arm)
2*F_furniture page_furniture_arm operands = count_operand_states(page_furniture_arm)
2*G_grid primary_grid_arm operands = count_operand_states(primary_grid_arm)
2*R_order reading_order_arm operands = count_operand_states(reading_order_arm)
2*Q_formula formula_placeholder_arm operands = count_operand_states(formula_placeholder_arm)
2*S_query search_query_arm operands = count_operand_states(search_query_arm)
2*I_pure pure_image_page_arm operands = count_operand_states(pure_image_page_arm)
2*P_source source_paragraph_arm operands = count_operand_states(source_paragraph_arm)
2*N_official official_editorial_site_arm operands = count_operand_states(official_editorial_site_arm)
50 automated_mqm_anonymous view rows = count_anonymous_route_rows(automated_mqm_anonymous)
50 automated_mqm_anonymous runtime terminals = VALIDATED + NOT_SUBMITTED_FIXED_REASON + RUNTIME_FAILED
automated_mqm_anonymous anonymous IDs <-> positive_seam_arm IDs is a total bijection

N_occ new-arm raw occurrence items = strict_match_raw + R_raw + raw_unavailable_or_unknown
2*N_occ final-PDF occurrence-arm items = strict_match_pdf + R_pdf + pdf_unavailable_or_unknown
frozen reliable cross-page LTCR pair IDs = equal + unequal
fixed potential cross-page pair accounting = frozen reliable pairs + unknown
document-wide secondary pairs only = sum over document-term C(k_reliable,2)

scored scoped-column-truth items = TP + FP + TN + FN
106 page-kind items = upstream_not_reviewable + review_expected
page-kind A/B valid verdicts = PRESERVED + NOT_PRESERVED + NOT_ASSESSABLE
8 drop-cap keep items = upstream_not_reviewable + review_expected
drop-cap A/B valid verdicts = PRESERVED + NOT_PRESERVED + NOT_ASSESSABLE
```

`scoped_column_truth_arm` 只是 `column_transition_arm` 的冻结 subset tag，不能在跨-universe 总计中再算一份独立 item population；`automated_mqm_anonymous` 同样是 `positive_seam_arm` 的独立匿名 ID视图，只用于请求闭合与双射校验，不能把同一 50 个 seam-arm operand重复计为新的语料样本。

任一 no-spawn、active、ambiguous 或 unattempted row 本应阻止 P10 acceptance，因此在 P16 发现它既是 predecessor-chain 违规也是 `attempt_complete=false`，必须 `ABORTED_PROTOCOL`；不能到 P16 再补 spawn 或把它归入 partial/external。

P13 请求 accounting：

```text
50 = terminal_no_request_source_unresolved
   + terminal_no_request_arm_unavailable
   + terminal_no_request_page_missing
   + terminal_no_request_expected_target_item_missing
   + terminal_no_request_mapping_unresolved
   + terminal_no_request_multiple_plausible
   + terminal_no_request_not_assessable
   + terminal_no_request_extraction_failed
   + terminal_no_request_transport_exhausted
   + terminal_items_with_submission_attempt
   + NOT_SUBMITTED_EXTERNAL_BLOCK
accepted P13 requires NOT_SUBMITTED_EXTERNAL_BLOCK = 0
base_requests_submitted = distinct confirmed-or-ambiguous base submissions
repair_requests_submitted = distinct confirmed-or-ambiguous repair submissions
total_requests_submitted = base_requests_submitted + repair_requests_submitted
base_requests_submitted <= base_request_cap
repair_requests_submitted <= repair_request_cap
```

P14/P15 reviewer accounting 对每个 family 单独验证：

```text
fixed universe = upstream_not_reviewable + review_expected
review_expected = A_valid + A_failed
review_expected = B_valid + B_failed
substantive disagreements = C_valid + C_unresolved + C_failed

50 seam slots = seam_not_reviewable + seam_review_expected
M alignment candidates = alignment_review_expected
R_raw raw mismatches = raw_not_reviewable + raw_review_expected
R_pdf PDF mismatches = pdf_not_reviewable + pdf_review_expected
170 pages = page_not_reviewable + visual_review_expected
106 page-kind items = page_kind_not_reviewable + page_kind_review_expected
historical: 4 keep-zh = drop_cap_not_reviewable_historical + drop_cap_review_expected_historical
new: 4 keep-zh = drop_cap_not_reviewable_new + drop_cap_review_expected_new
historical/new keep-en = 0; historical/new flatten = 0
B mid-unit candidates = mid_unit_review_expected
2*N_official official site-arm items = official_not_reviewable + official_review_expected
```

P15 capability accounting：所有 P15 owner ID 恰有第5节预期或允许的 terminal pair；`repair.agent_proxy_residual_acceptance` 只存在 `upstream_capability` rows，且全部为 `UNSUPPORTED/CAPABILITY_ABSENT`，不得出现 historical/new；`diagnostic.pathological_failure_catalog` 必须分别投影 historical、new、upstream_capability。完整 pathology selection 等于 cataloged + runtime_failed；historical/new residual secondary subset满足 reviewer等式，但不另造 repair metric。任一 universe 等式失败都不是“coverage较低”，而是 protocol accounting failure。

`decision.source_reference_validity` 每个展开row还要验证：冻结membership=0恰为
`NOT_APPLICABLE/NO_CASE`；membership>0恰为`SUCCESS/NONE`并满足
`denominator=valid+invalid+unresolved>0`。全unresolved不是NO_CASE。

drop-cap terminal precedence须逐arm重放：keep-en/flatten因冻结membership=0，先命中
`NOT_APPLICABLE/NO_CASE`，即使该arm unavailable也不能改为arm-unavailable；keep-zh
每臂membership=4，是非空分支，才继续评review failure、arm availability、mapping与
denominator。cross-page LTCR只消费P14所引用的冻结reliable cross-page pair IDs；
document-wide secondary才允许从每个document-term的冻结可靠occurrences生成`C(k,2)`。

## 7. 四个布尔状态与唯一 completion outcome

先独立计算：

```text
attempt_complete:
  12 个 sample 均有 durable launch intent
  每个 sample process_spawn_count == 1
  12 行 terminal state 恰为 SUCCEEDED | TERMINAL_FAILED | BLOCKED_EXTERNAL
  无 no-spawn、active、unattempted 或 START_AMBIGUOUS

run_valid:
  12 个新臂 PDF 全部通过 P09 acceptance

evaluation_complete:
  registry 展开的每个合法 metric row key 恰有一个 schema-valid terminal row
  全部 fixed universe item 有 terminal outcome
  没有 handler 缺失、合法 key 缺行、duplicate key 或额外 key

experiment_pass:
  attempt_complete=true 且 run_valid=true 且 evaluation_complete=true
  evaluator/reviewer/protocol failure均为0
  unexpected UNSUPPORTED/NOT_APPLICABLE/NOT_EVALUABLE均为0
  launch 与 paid evaluator 的 BLOCKED_EXTERNAL 均为0
  产品与protected data hash均未漂移

quality_gate_pass:
  只按各 metric 预注册质量阈值汇总 quality_outcome
  与 evaluator/protocol 是否成功分开
```

另计算唯一 `completion_outcome`。封闭枚举固定为`EXPERIMENT_PASS|COMPLETE_PARTIAL|BLOCKED_EXTERNAL|BLOCKED_AUTHORITY|BLOCKED_PERMISSION|BLOCKED_PLAN_AMBIGUITY|ABORTED_PROTOCOL`，优先级严格为 protocol abort > plan ambiguity > permission block > authority block > external block > experiment pass > complete partial；按下表自上而下命中第一行后停止：

| 优先级 | 条件 | 唯一 `completion_outcome` |
| ---: | --- | --- |
| 1 | receipt chain/accepted HEAD/branch/worktree/plan hash失败；产品、source、annotation、baseline保护 hash漂移；secret scan命中；P11–P15 row被改；`attempt_complete=false`；`evaluation_complete=false`；任一 full-universe accounting、owner/duplicate/reviewer/evaluator协议失败 | `ABORTED_PROTOCOL` |
| 2 | 计划存在会改变实验语义的多种解释，已形成明确controller plan-ambiguity block，且无更高优先级protocol failure | `BLOCKED_PLAN_AMBIGUITY` |
| 3 | repo、artifact、process、API或runtime所需写入/执行权限不足，已形成明确permission block，且无更高优先级failure | `BLOCKED_PERMISSION` |
| 4 | 有明确controller authority block，且无更高优先级failure | `BLOCKED_AUTHORITY` |
| 5 | P09 launch、P13 paid evaluator或P14/P15 reviewer runtime有已核实external account/quota/model/network block，且无更高优先级failure | `BLOCKED_EXTERNAL` |
| 6 | 上述均未命中且 `experiment_pass=true` | `EXPERIMENT_PASS` |
| 7 | 上述均未命中、协议完整，但 `run_valid=false` 或存在与非 external P09 data failure 一一对应的 `NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE` | `COMPLETE_PARTIAL` |

这里：

- 若 P13 或任何更早阶段的 external block 按其阶段合同禁止 controller acceptance，则主控不得启动 P16；主控直接从该阶段 block artifact/receipt记录 `BLOCKED_EXTERNAL`，并保留已有 process/request ledger。P16只处理已经进入 accepted predecessor chain 的 external terminal evidence，不能为未验收阶段补 acceptance；

- evaluator/runtime metric failure 包含 `FAILED/EVALUATOR_RUNTIME_ERROR`、`FAILED/REQUIRED_EVIDENCE_MISSING`；
- reviewer failure 包含 item outcome `REVIEW_FAILED` 或 metric `FAILED/REVIEW_FAILED`；
- unexpected non-success 是不匹配冻结 expected-status whitelist 的任一非 SUCCESS pair；预期的 capability absence/no-case/no-treatment 不阻止 PASS；
- 已有 `process_spawn_count>0` 或 paid `submitted_request_count>0` 后发生 external block，仍须完整保留 process/request/usage/partial response ledger；不得回写为 no-spawn、伪造 `attempt_complete/run_valid`，也不得降级称 `COMPLETE_PARTIAL`；
- `NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE` 只有与同 sample 的 P09 `TERMINAL_FAILED` data failure 一一对应时，才是 data-conditioned expected non-success并可进入 `COMPLETE_PARTIAL`；若对应 `BLOCKED_EXTERNAL`，completion 必须是更高优先级的 `BLOCKED_EXTERNAL`；不能替 evaluator/reviewer失败开脱。

该表保证`ABORTED_PROTOCOL`、`BLOCKED_PLAN_AMBIGUITY`、`BLOCKED_PERMISSION`、`BLOCKED_AUTHORITY`、`BLOCKED_EXTERNAL`、`EXPERIMENT_PASS`、`COMPLETE_PARTIAL`互斥且穷尽。`PAUSED_NO_PROGRESS`不是completion值；它只能映射并保留上述一个底层block outcome。四个布尔、`completion_outcome`和`quality_gate_pass`必须分别保存，不能互相覆盖。

`quality_gate_pass=false` 表示测得的系统质量没有达到阈值，不把成功执行的 metric 改成 FAILED，也不单独把 `EXPERIMENT_PASS` 改成 protocol failure；最终报告必须把实验执行状态与质量结论并列呈现。

P16 必须在 `quality_gate_results.json` 内写独立非metric `quality_gate_failures[]`，每项只含冻结 threshold ID、metric row key、observed value、operator、threshold、pass=false和evidence hash。该数组不使用 pathology `reason_code`、不新增 metric row，也不得修改P15已经seal的catalog或其九值strata；无失败时写空数组。

## 8. 固定最终报告文件

P06 reporter 必须生成以下精确文件名，不得以自由命名文件替代：

```text
evaluation/e01/reports/${E01_BATCH_ID}/final/run_acceptance.json
evaluation/e01/reports/${E01_BATCH_ID}/final/quality_gate_results.json
evaluation/e01/reports/${E01_BATCH_ID}/final/metric_execution_ledger.jsonl
evaluation/e01/reports/${E01_BATCH_ID}/final/item_execution_ledger.jsonl
evaluation/e01/reports/${E01_BATCH_ID}/final/translation_run_results.json
evaluation/e01/reports/${E01_BATCH_ID}/final/seam_capture_and_completeness.json
evaluation/e01/reports/${E01_BATCH_ID}/final/automated_gpt4o_seam_mqm.json
evaluation/e01/reports/${E01_BATCH_ID}/final/agent_proxy_seam_mqm.json
evaluation/e01/reports/${E01_BATCH_ID}/final/agent_proxy_agreement.json
evaluation/e01/reports/${E01_BATCH_ID}/final/automated_vs_agent_proxy_agreement.json
evaluation/e01/reports/${E01_BATCH_ID}/final/term_alignment_and_proxy_review.json
evaluation/e01/reports/${E01_BATCH_ID}/final/ltcr_cross_page_and_document.json
evaluation/e01/reports/${E01_BATCH_ID}/final/glossary_delivery_and_compliance.json
evaluation/e01/reports/${E01_BATCH_ID}/final/layout_geometry_and_assets.json
evaluation/e01/reports/${E01_BATCH_ID}/final/content_conservation_and_text_layer.json
evaluation/e01/reports/${E01_BATCH_ID}/final/visible_defects_and_mid_unit_breaks.json
evaluation/e01/reports/${E01_BATCH_ID}/final/decision_visible_preservation.json
evaluation/e01/reports/${E01_BATCH_ID}/final/decision_source_reference_validity.json
evaluation/e01/reports/${E01_BATCH_ID}/final/official_editorial_diagnostic.json
evaluation/e01/reports/${E01_BATCH_ID}/final/capability_matrix.json
evaluation/e01/reports/${E01_BATCH_ID}/final/pathological_failure_catalog.json
evaluation/e01/reports/${E01_BATCH_ID}/final/pathological_failure_analysis.md
evaluation/e01/reports/${E01_BATCH_ID}/final/upstream_configuration_comparability.json
evaluation/e01/reports/${E01_BATCH_ID}/final/historical_vs_new_descriptive.json
evaluation/e01/reports/${E01_BATCH_ID}/final/claim_readiness.json
evaluation/e01/reports/${E01_BATCH_ID}/final/limitations.md
evaluation/e01/reports/${E01_BATCH_ID}/final/final_summary.md
evaluation/e01/reports/${E01_BATCH_ID}/final/artifact_manifest.json
```

固定表格：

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

`final_summary.md` 首段必须写唯一 `completion_outcome`、四个布尔值、`quality_gate_pass` 和关键失败，不美化 partial/external block。`claim_readiness.json` 每条 claim 写 supporting metric IDs、scope、publishable、limitations和 forbidden wording。

`artifact_manifest.json` 只列出并哈希其余 41 个固定 final/report-table artifacts，不能写自身 hash 或自身 byte size；P16 control `artifact_index.json`、handoff 和 receipt 负责哈希 `artifact_manifest.json` 本身。publish build 的 `--out` 固定为 `${E01_FINAL_DIR}`；第二次可复现 build 的唯一额外允许根为 `.runtime/e01/${E01_BATCH_ID}/repro-build-2`，不得接受任意输出目录。

## 9. 报告限制

- Agent 结果标 `agent_proxy_review` 或 `agent_adjudicated`，不得写 human/professional translator；
- A/B/C均以requested配置`model=gpt-5.6-sol,reasoning_effort=high,fork_turns=none`创建新上下文；报告保存spawn被runtime接受的事件和Agent ID，并明确actual model/reasoning/fork为`NOT_RUNTIME_VERIFIABLE`。`isolation_level=INSTRUCTION_AND_PACKET_ONLY`，只能声明匿名packet/context隔离，不能声明工具/OS强制隔离、独立人类或独立模型评审；
- 自动 GPT-4o evaluator 标 automated LLM judge，并披露与翻译模型重叠；
- 每 arm 只有一次配置运行，不报显著性、因果效应或跨出版物泛化；
- comparability 不通过时不报 paired delta；
- visible page-kind/drop-cap match 不等于 HITL delivery、priority或persistence；
- capability absence 不等于质量 0；
- official editorial 只作 diagnostic，不作逐句 reference gold；
- 不创建计划外通用质量分。

## 10. 产品、输入、Git 与 secret 复核

重新哈希 P01 保护集合：当前仓库原有 tracked 产品文件、12 source PDFs、`reviews/**`、`corpus/**`、`examples/ci/output_baseline/**`、`plan/**`。必须逐 blob 等于 P01/start lock。新 output、evaluation reports 与 runtime 使用独立 manifest，不混入 reference。

检查产品入口不 import `evaluation/e01`，产品默认运行语义未变；branch/worktree/remote 不变，无 push 或新 worktree证据。

必须显式运行 secret scan，覆盖 tracked、untracked、runtime logs、translation tracking、自动 judge/reviewer raw、journal 与 reports；命中时只报告文件和计数，不回显 secret：

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval control scan-secrets \
  --repo-root . \
  --batch-id "${E01_BATCH_ID}" \
  --include-tracked \
  --include-untracked \
  --include-runtime \
  --strict
```

secret 命中不得自动删文件或改历史，`completion_outcome=ABORTED_PROTOCOL` 并交主控处理。

## 11. 执行与可复现 QA

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval ledger validate-operands --repo-root . --batch-id "${E01_BATCH_ID}" --strict --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval ledger validate-handler-items --repo-root . --batch-id "${E01_BATCH_ID}" --strict --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval ledger validate-metrics --repo-root . --batch-id "${E01_BATCH_ID}" --expected-matrix evaluation/e01/contracts/expected_result_predicate_matrix.v1.json --expected-handlers 81 --strict --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval ledger validate-review-generations --repo-root . --batch-id "${E01_BATCH_ID}" --strict --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval ledger derive-p16 --repo-root . --batch-id "${E01_BATCH_ID}" --exact-owner-ids
uv run --frozen --no-sync --project evaluation/e01 e01-eval ledger finalize --repo-root . --batch-id "${E01_BATCH_ID}" --preserve-source-row-hashes
uv run --frozen --no-sync --project evaluation/e01 e01-eval report build --repo-root . --batch-id "${E01_BATCH_ID}" --out "${E01_FINAL_DIR}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval report build --repo-root . --batch-id "${E01_BATCH_ID}" --out ".runtime/e01/${E01_BATCH_ID}/repro-build-2"
uv run --frozen --no-sync --project evaluation/e01 e01-eval report compare-builds --left "${E01_FINAL_DIR}" --right ".runtime/e01/${E01_BATCH_ID}/repro-build-2"
uv run --frozen --no-sync --project evaluation/e01 e01-eval verify final --repo-root . --batch-id "${E01_BATCH_ID}" --strict --rehash-all
uv run --frozen --no-sync --project evaluation/e01 pytest -q -p no:cacheprovider evaluation/e01/tests
```

两次 build 必须在 canonical JSON/CSV/Markdown bytes 上一致；排序、浮点格式、locale、timezone、path redaction稳定。所有 evidence ref存在且hash匹配；表格分母能从 final ledger重算；runtime raw、大 PDF/PNG/cache不提交 Git。

## 12. Receipt 只记录 P01–P15 hashes

P16 receipt 必须引用并哈希 `accepted_receipts_P01_P15.json` 中的 P01–P15 receipt，不能声称包含自身 receipt hash。P16 receipt 生成后，只有主控在独立验收时计算 P16 receipt hash，并把 P01–P16 全链写入 controller-owned `final_acceptance.json`。

执行者不得手写 `receipt_write_input.json`。READY与blocked/aborted两条路径都只能调用
P02 `build-receipt-input`。第11节每条只读验证/QA命令必须先由`record-executor-test`实际执行并
原子写入`${E01_STAGE_DIR}/tests/`；六个invariant只能是共同六键。三项owner ID、
row immutability、operand/handler两层验证、全81 expected matrix、四个总体布尔、
`completion_outcome`、quality gate、full-universe accounting、保护hash与secret scan
都进入artifact-index引用的事实artifact，不扩展receipt schema。data failures按P02
producer参数逐项提供，不能用空数组掩盖。P16无论任何executor outcome都向producer
传`--next-stage NONE`，所以JSON `next_stage_suggested`始终为null。

完整 schema 字段由 `control write-receipt` 从阶段事实、handoff、base/head、计划 hash、P01–P15 chain 和上述 input 组合；执行者不得手写 receipt JSON。

### 12.1 READY writer 分支

所有最终文件与 QA 通过后，执行者把允许的 tracked final report/ledger 以提交主题
`eval(e01): finalize upstream evaluation evidence`提交；runtime复现副本和raw/cache
不提交。提交后追加`HEAD_ADVANCED`并确认current HEAD为P16最终HEAD。P16 finalizer
必须已写 `.runtime/e01/${E01_BATCH_ID}/final/input_rehash_manifest.lock.json`，逐项锁
第3节inputs与P01–P15 accepted chain；`artifact_manifest.json`索引其余41个固定报告。
canonical producer调用如下：

```bash
E01_EXECUTOR_AGENT_ID=e01_p16_executor
E01_EXECUTOR_OUTCOME=READY_FOR_VALIDATION
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-executor-test \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --command-id p16_validate_operands \
  --argv-redacted-json "$(jq -cn --arg b "${E01_BATCH_ID}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","ledger","validate-operands","--repo-root",".","--batch-id",$b,"--strict","--rehash-all"]')" \
  --out "${E01_STAGE_DIR}/tests/p16_validate_operands.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval ledger validate-operands --repo-root . --batch-id "${E01_BATCH_ID}" --strict --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-executor-test \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --command-id p16_validate_handler_items \
  --argv-redacted-json "$(jq -cn --arg b "${E01_BATCH_ID}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","ledger","validate-handler-items","--repo-root",".","--batch-id",$b,"--strict","--rehash-all"]')" \
  --out "${E01_STAGE_DIR}/tests/p16_validate_handler_items.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval ledger validate-handler-items --repo-root . --batch-id "${E01_BATCH_ID}" --strict --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-executor-test \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --command-id p16_validate_metrics_81 \
  --argv-redacted-json "$(jq -cn --arg b "${E01_BATCH_ID}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","ledger","validate-metrics","--repo-root",".","--batch-id",$b,"--expected-matrix","evaluation/e01/contracts/expected_result_predicate_matrix.v1.json","--expected-handlers","81","--strict","--rehash-all"]')" \
  --out "${E01_STAGE_DIR}/tests/p16_validate_metrics_81.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval ledger validate-metrics --repo-root . --batch-id "${E01_BATCH_ID}" --expected-matrix evaluation/e01/contracts/expected_result_predicate_matrix.v1.json --expected-handlers 81 --strict --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-executor-test \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --command-id p16_validate_review_generations \
  --argv-redacted-json "$(jq -cn --arg b "${E01_BATCH_ID}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","ledger","validate-review-generations","--repo-root",".","--batch-id",$b,"--strict","--rehash-all"]')" \
  --out "${E01_STAGE_DIR}/tests/p16_validate_review_generations.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval ledger validate-review-generations --repo-root . --batch-id "${E01_BATCH_ID}" --strict --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-executor-test \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --command-id p16_final_verify \
  --argv-redacted-json "$(jq -cn --arg b "${E01_BATCH_ID}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","verify","final","--repo-root",".","--batch-id",$b,"--strict","--rehash-all"]')" \
  --out "${E01_STAGE_DIR}/tests/p16_final_verify.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval verify final --repo-root . --batch-id "${E01_BATCH_ID}" --strict --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-executor-test \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --command-id p16_reproducibility \
  --argv-redacted-json "$(jq -cn --arg l "${E01_FINAL_DIR}" --arg r ".runtime/e01/${E01_BATCH_ID}/repro-build-2" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","report","compare-builds","--left",$l,"--right",$r]')" \
  --out "${E01_STAGE_DIR}/tests/p16_reproducibility.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval report compare-builds --left "${E01_FINAL_DIR}" --right ".runtime/e01/${E01_BATCH_ID}/repro-build-2"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-executor-test \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --command-id p16_secret_scan \
  --argv-redacted-json "$(jq -cn --arg b "${E01_BATCH_ID}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","scan-secrets","--repo-root",".","--batch-id",$b,"--include-tracked","--include-untracked","--include-runtime","--strict"]')" \
  --out "${E01_STAGE_DIR}/tests/p16_secret_scan.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control scan-secrets --repo-root . --batch-id "${E01_BATCH_ID}" --include-tracked --include-untracked --include-runtime --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-executor-test \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --command-id p16_test_suite \
  --argv-redacted-json '["uv","run","--frozen","--no-sync","--project","evaluation/e01","pytest","-q","-p","no:cacheprovider","evaluation/e01/tests"]' \
  --out "${E01_STAGE_DIR}/tests/p16_test_suite.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 pytest -q -p no:cacheprovider evaluation/e01/tests
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-artifact-index \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" \
  --artifact-spec "input_rehash_manifest|.runtime/e01/${E01_BATCH_ID}/final/input_rehash_manifest.lock.json|e01.input_rehash_manifest.v1|INTERNAL|application/json" \
  --artifact-spec "p16_metrics|evaluation/e01/reports/${E01_BATCH_ID}/ledgers/P16_metrics.jsonl|e01.metric_result.v1|INTERNAL|application/x-ndjson" \
  --artifact-spec "final_operand_states|evaluation/e01/reports/${E01_BATCH_ID}/ledgers/final_operand_states.jsonl|e01.operand_state.v1|INTERNAL|application/x-ndjson" \
  --artifact-spec "final_handler_items|evaluation/e01/reports/${E01_BATCH_ID}/ledgers/final_handler_items.jsonl|e01.handler_item_result.v1|INTERNAL|application/x-ndjson" \
  --artifact-spec "final_metrics|evaluation/e01/reports/${E01_BATCH_ID}/ledgers/final_metrics.jsonl|e01.metric_result.v1|INTERNAL|application/x-ndjson" \
  --artifact-spec "run_acceptance|evaluation/e01/reports/${E01_BATCH_ID}/final/run_acceptance.json|e01.run_acceptance.v1|INTERNAL|application/json" \
  --artifact-spec "final_artifact_manifest|evaluation/e01/reports/${E01_BATCH_ID}/final/artifact_manifest.json|e01.report_artifact_manifest.v1|INTERNAL|application/json" \
  --out "${E01_ARTIFACT_INDEX}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-receipt-input \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --executor-agent-id "${E01_EXECUTOR_AGENT_ID}" \
  --executor-outcome "${E01_EXECUTOR_OUTCOME}" \
  --test-result "${E01_STAGE_DIR}/tests/p16_validate_operands.json" \
  --test-result "${E01_STAGE_DIR}/tests/p16_validate_handler_items.json" \
  --test-result "${E01_STAGE_DIR}/tests/p16_validate_metrics_81.json" \
  --test-result "${E01_STAGE_DIR}/tests/p16_validate_review_generations.json" \
  --test-result "${E01_STAGE_DIR}/tests/p16_final_verify.json" \
  --test-result "${E01_STAGE_DIR}/tests/p16_reproducibility.json" \
  --test-result "${E01_STAGE_DIR}/tests/p16_secret_scan.json" \
  --test-result "${E01_STAGE_DIR}/tests/p16_test_suite.json" \
  --invariant plan_hashes_unchanged=true --invariant branch_unchanged=true \
  --invariant worktree_unchanged=true --invariant protected_hashes_unchanged=true \
  --invariant stage_scope_respected=true --invariant next_stage_started=false \
  --input-artifact-id input_rehash_manifest --output-artifact-id p16_metrics \
  --output-artifact-id final_operand_states --output-artifact-id final_handler_items \
  --output-artifact-id final_metrics --output-artifact-id run_acceptance \
  --output-artifact-id final_artifact_manifest --next-stage NONE --out "${E01_RECEIPT_INPUT}"
test "$(jq -r '.executor_outcome' "${E01_RECEIPT_INPUT}")" = "READY_FOR_VALIDATION"
test "$(jq -r 'has("next_stage_suggested") and (.next_stage_suggested == null)' "${E01_RECEIPT_INPUT}")" = "true"
: "${E01_TERMINAL_SEQUENCE:?主控必须提供下一六位journal sequence}"
case "${E01_TERMINAL_SEQUENCE}" in [0-9][0-9][0-9][0-9][0-9][0-9]) ;; *) exit 64;; esac
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-journal-payload \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --event-type TERMINAL_PREPARED \
  --evidence-ref "artifact_index=${E01_ARTIFACT_INDEX}" --evidence-ref "receipt_input=${E01_RECEIPT_INPUT}" \
  --evidence-ref "prior_index=${E01_PRIOR_RECEIPT_INDEX}" \
  --out "${E01_STAGE_DIR}/journal/payloads/terminal_prepared.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control append-stage-journal \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --sequence "${E01_TERMINAL_SEQUENCE}" \
  --event-type TERMINAL_PREPARED --payload "${E01_STAGE_DIR}/journal/payloads/terminal_prepared.json" \
  --out "${E01_STAGE_DIR}/journal/events/${E01_TERMINAL_SEQUENCE}.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-stage-journal --attempt-identity "${E01_ATTEMPT_IDENTITY}" --strict --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-handoff \
  --stage "${E01_STAGE_ID}" --batch-id "${E01_BATCH_ID}" --attempt-id "${E01_ATTEMPT_ID}" \
  --artifact-index "${E01_ARTIFACT_INDEX}" --out "${E01_STAGE_HANDOFF}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-receipt \
  --stage "${E01_STAGE_ID}" --batch-id "${E01_BATCH_ID}" --attempt-id "${E01_ATTEMPT_ID}" \
  --plan "${E01_STAGE_PLAN}" --accepted-head "${E01_ACCEPTED_HEAD}" \
  --receipt-input "${E01_RECEIPT_INPUT}" --handoff "${E01_STAGE_HANDOFF}" \
  --prior-receipt-index "${E01_PRIOR_RECEIPT_INDEX}" --out "${E01_STAGE_RECEIPT}"
```

### 12.2 P16 BLOCKED/ABORTED 真正收口分支

若P16自身在attempt durable后发现owner hash mutation、两层ledger冲突、81矩阵缺失、
arm-neutral key不守恒、secret、scope或report reproducibility协议错误，不得继续构造
虚假final报告，也不得留下半关闭attempt。检测命令必须原子生成
`${E01_STAGE_DIR}/block_evidence.json`，其中保存失败command/result hash、
已存在partial output hashes及不得发布的理由；其`completion_outcome`必须与executor
outcome同名映射（`ABORTED_PROTOCOL`或四个`BLOCKED_*`之一），不得写
`COMPLETE_PARTIAL`掩盖block。然后：

```bash
case "${E01_EXECUTOR_OUTCOME}" in BLOCKED_EXTERNAL|BLOCKED_AUTHORITY|BLOCKED_PERMISSION|BLOCKED_PLAN_AMBIGUITY|ABORTED_PROTOCOL) ;; *) exit 64;; esac
: "${E01_BLOCK_CODE:?closed block code}"
: "${E01_INV_PLAN_HASHES_UNCHANGED:?true or false}"
: "${E01_INV_BRANCH_UNCHANGED:?true or false}"
: "${E01_INV_WORKTREE_UNCHANGED:?true or false}"
: "${E01_INV_PROTECTED_HASHES_UNCHANGED:?true or false}"
: "${E01_INV_STAGE_SCOPE_RESPECTED:?true or false}"
for E01_INV_VALUE in "${E01_INV_PLAN_HASHES_UNCHANGED}" "${E01_INV_BRANCH_UNCHANGED}" "${E01_INV_WORKTREE_UNCHANGED}" "${E01_INV_PROTECTED_HASHES_UNCHANGED}" "${E01_INV_STAGE_SCOPE_RESPECTED}"; do case "${E01_INV_VALUE}" in true|false) ;; *) exit 64;; esac; done
E01_BLOCK_EVIDENCE_REF="${E01_STAGE_DIR}/block_evidence.json"
test -f "${E01_BLOCK_EVIDENCE_REF}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-artifact-index \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" \
  --artifact-spec "block_evidence|${E01_BLOCK_EVIDENCE_REF}|e01.block_evidence.v1|INTERNAL|application/json" \
  --out "${E01_ARTIFACT_INDEX}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-receipt-input \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --executor-agent-id e01_p16_executor \
  --executor-outcome "${E01_EXECUTOR_OUTCOME}" \
  --invariant plan_hashes_unchanged="${E01_INV_PLAN_HASHES_UNCHANGED}" --invariant branch_unchanged="${E01_INV_BRANCH_UNCHANGED}" \
  --invariant worktree_unchanged="${E01_INV_WORKTREE_UNCHANGED}" --invariant protected_hashes_unchanged="${E01_INV_PROTECTED_HASHES_UNCHANGED}" \
  --invariant stage_scope_respected="${E01_INV_STAGE_SCOPE_RESPECTED}" --invariant next_stage_started=false \
  --output-artifact-id block_evidence --next-stage NONE \
  --block-code "${E01_BLOCK_CODE}" --block-evidence-ref "${E01_BLOCK_EVIDENCE_REF}" \
  --out "${E01_RECEIPT_INPUT}"
test "$(jq -r 'has("next_stage_suggested") and (.next_stage_suggested == null)' "${E01_RECEIPT_INPUT}")" = true
: "${E01_TERMINAL_SEQUENCE:?主控必须提供下一六位journal sequence}"
case "${E01_TERMINAL_SEQUENCE}" in [0-9][0-9][0-9][0-9][0-9][0-9]) ;; *) exit 64;; esac
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-journal-payload \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --event-type TERMINAL_PREPARED \
  --evidence-ref "artifact_index=${E01_ARTIFACT_INDEX}" --evidence-ref "receipt_input=${E01_RECEIPT_INPUT}" \
  --evidence-ref "prior_index=${E01_PRIOR_RECEIPT_INDEX}" \
  --out "${E01_STAGE_DIR}/journal/payloads/terminal_prepared.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control append-stage-journal \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --sequence "${E01_TERMINAL_SEQUENCE}" \
  --event-type TERMINAL_PREPARED --payload "${E01_STAGE_DIR}/journal/payloads/terminal_prepared.json" \
  --out "${E01_STAGE_DIR}/journal/events/${E01_TERMINAL_SEQUENCE}.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-stage-journal --attempt-identity "${E01_ATTEMPT_IDENTITY}" --strict --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-handoff \
  --stage P16 --batch-id "${E01_BATCH_ID}" --attempt-id "${E01_ATTEMPT_ID}" \
  --artifact-index "${E01_ARTIFACT_INDEX}" --out "${E01_STAGE_HANDOFF}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-receipt \
  --stage P16 --batch-id "${E01_BATCH_ID}" --attempt-id "${E01_ATTEMPT_ID}" \
  --plan "${E01_STAGE_PLAN}" --accepted-head "${E01_ACCEPTED_HEAD}" \
  --receipt-input "${E01_RECEIPT_INPUT}" --handoff "${E01_STAGE_HANDOFF}" \
  --prior-receipt-index "${E01_PRIOR_RECEIPT_INDEX}" --out "${E01_STAGE_RECEIPT}"
```

该receipt是真实terminal closeout，但不是accepted evaluation：主控只映射到相应
`PAUSED_*`并报告，禁止运行第13节READY verifier、禁止写P16 acceptance或
`write-controller-final`。P16所有分支的`next_stage_suggested`均为null；preflight在
attempt前失败时本分支也禁止运行。

receipt 只通过已封口字段引用 P01–P15 chain、artifact index 和共同六 invariants；P16 三个 owner rows、四个实验执行布尔、独立 `quality_gate_pass`、唯一 `completion_outcome`、handler status counts、review failures、unexpected non-success、universe accounting、保护哈希、secret scan与第8节所有 artifact paths 必须存在于 receipt 所哈希的 artifact，而不是扩展 receipt schema。

## 13. 主控 durable 最终只读验收

主控不得裸跑验收命令后直接写acceptance。以下十四个literal `command_id`是唯一验收集合；逐条必须由`record-controller-verifier`实际执行，全部exit 0后才能seal并写P16 acceptance：

```bash
export PYTHONDONTWRITEBYTECODE=1
export UV_NO_SYNC=1
: "${E01_ACCEPTED_HEAD:?主控提供P15 accepted HEAD}"
: "${E01_VERIFY_TMP:?主控提供repo外已存在临时目录}"
: "${E01_ACCEPTANCE_OUTCOME:?STAGE_ACCEPTED or STAGE_ACCEPTED_WITH_DATA_FAILURES}"
case "${E01_ACCEPTANCE_OUTCOME}" in STAGE_ACCEPTED|STAGE_ACCEPTED_WITH_DATA_FAILURES) ;; *) exit 64;; esac
E01_REPO_ROOT="$(git rev-parse --show-toplevel)"
cd "${E01_REPO_ROOT}"
E01_VERIFY_TMP="$(realpath "${E01_VERIFY_TMP}")"
case "${E01_VERIFY_TMP}" in "${E01_REPO_ROOT}"|"${E01_REPO_ROOT}/"*) exit 64;; esac
export TMPDIR="${E01_VERIFY_TMP}"
export XDG_CACHE_HOME="${E01_VERIFY_TMP}/xdg-cache"
export UV_CACHE_DIR="${E01_VERIFY_TMP}/uv-cache"
E01_SCOPE_ACCEPTED_HEAD="${E01_ACCEPTED_HEAD}"
E01_STAGE_ID=P16
E01_STAGE_PLAN=plan/E01_16_FINAL_AGGREGATION_QA.md
E01_STAGE_RECEIPT=".runtime/e01/${E01_BATCH_ID}/control/stages/P16/${E01_ATTEMPT_ID}/receipt.json"
E01_STAGE_HANDOFF=".runtime/e01/${E01_BATCH_ID}/control/stages/P16/${E01_ATTEMPT_ID}/handoff_manifest.json"
E01_ATTEMPT_IDENTITY=".runtime/e01/${E01_BATCH_ID}/control/stages/P16/${E01_ATTEMPT_ID}/attempt_identity.json"
E01_HEAD_SHA="$(jq -er '.head_sha' "${E01_STAGE_RECEIPT}")"
E01_FINAL_DIR="evaluation/e01/reports/${E01_BATCH_ID}/final"
E01_REPRO_DIR=".runtime/e01/${E01_BATCH_ID}/repro-build-2"
E01_VALIDATION_DIR=".runtime/e01/${E01_BATCH_ID}/control/controller/validation/P16/${E01_ATTEMPT_ID}"

uv run --frozen --no-sync --project evaluation/e01 e01-eval control begin-controller-validation \
  --batch-id "${E01_BATCH_ID}" --stage P16 --attempt-id "${E01_ATTEMPT_ID}" \
  --receipt "${E01_STAGE_RECEIPT}" --handoff "${E01_STAGE_HANDOFF}" \
  --expected-head "${E01_HEAD_SHA}" --plan "${E01_STAGE_PLAN}" \
  --expect-command p16_receipt_strict \
  --expect-command p16_handoff_rehash \
  --expect-command p16_git_scope \
  --expect-command p16_receipt_chain \
  --expect-command p16_validate_operands \
  --expect-command p16_validate_handler_items \
  --expect-command p16_validate_metrics_81 \
  --expect-command p16_validate_review_generations \
  --expect-command p16_final_verify \
  --expect-command p16_reproducibility \
  --expect-command p16_secret_scan \
  --expect-command p16_test_suite \
  --expect-command p16_diff_check \
  --expect-command p16_stage_journal \
  --out "${E01_VALIDATION_DIR}/validation_intent.json"

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p16_receipt_strict \
  --argv-redacted-json "$(jq -cn --arg r "${E01_STAGE_RECEIPT}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-receipt","--receipt",$r,"--strict"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p16_receipt_strict.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "${E01_STAGE_RECEIPT}" --strict

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p16_handoff_rehash \
  --argv-redacted-json "$(jq -cn --arg r "${E01_STAGE_RECEIPT}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-handoff","--receipt",$r,"--rehash-all"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p16_handoff_rehash.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "${E01_STAGE_RECEIPT}" --rehash-all

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p16_git_scope \
  --argv-redacted-json "$(jq -cn --arg b "${E01_SCOPE_ACCEPTED_HEAD}" --arg h "${E01_HEAD_SHA}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-git-scope","--stage","P16","--accepted-head",$b,"--head",$h]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p16_git_scope.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-git-scope --stage P16 --accepted-head "${E01_SCOPE_ACCEPTED_HEAD}" --head "${E01_HEAD_SHA}"

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p16_receipt_chain \
  --argv-redacted-json "$(jq -cn --arg a "${E01_PREV_ACCEPTANCE}" --arg s "${E01_PREV_ACCEPTANCE_SHA256}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-receipt-chain","--tip-acceptance",$a,"--tip-acceptance-sha256",$s,"--from","P01","--through","P15","--rehash-all"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p16_receipt_chain.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt-chain --tip-acceptance "${E01_PREV_ACCEPTANCE}" --tip-acceptance-sha256 "${E01_PREV_ACCEPTANCE_SHA256}" --from P01 --through P15 --rehash-all

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p16_validate_operands \
  --argv-redacted-json "$(jq -cn --arg b "${E01_BATCH_ID}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","ledger","validate-operands","--repo-root",".","--batch-id",$b,"--strict","--rehash-all"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p16_validate_operands.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval ledger validate-operands --repo-root . --batch-id "${E01_BATCH_ID}" --strict --rehash-all

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p16_validate_handler_items \
  --argv-redacted-json "$(jq -cn --arg b "${E01_BATCH_ID}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","ledger","validate-handler-items","--repo-root",".","--batch-id",$b,"--strict","--rehash-all"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p16_validate_handler_items.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval ledger validate-handler-items --repo-root . --batch-id "${E01_BATCH_ID}" --strict --rehash-all

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p16_validate_metrics_81 \
  --argv-redacted-json "$(jq -cn --arg b "${E01_BATCH_ID}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","ledger","validate-metrics","--repo-root",".","--batch-id",$b,"--expected-matrix","evaluation/e01/contracts/expected_result_predicate_matrix.v1.json","--expected-handlers","81","--strict","--rehash-all"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p16_validate_metrics_81.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval ledger validate-metrics --repo-root . --batch-id "${E01_BATCH_ID}" --expected-matrix evaluation/e01/contracts/expected_result_predicate_matrix.v1.json --expected-handlers 81 --strict --rehash-all

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p16_validate_review_generations \
  --argv-redacted-json "$(jq -cn --arg b "${E01_BATCH_ID}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","ledger","validate-review-generations","--repo-root",".","--batch-id",$b,"--strict","--rehash-all"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p16_validate_review_generations.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval ledger validate-review-generations --repo-root . --batch-id "${E01_BATCH_ID}" --strict --rehash-all

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p16_final_verify \
  --argv-redacted-json "$(jq -cn --arg b "${E01_BATCH_ID}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","verify","final","--repo-root",".","--batch-id",$b,"--strict","--rehash-all"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p16_final_verify.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval verify final --repo-root . --batch-id "${E01_BATCH_ID}" --strict --rehash-all

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p16_reproducibility \
  --argv-redacted-json "$(jq -cn --arg l "${E01_FINAL_DIR}" --arg r "${E01_REPRO_DIR}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","report","compare-builds","--left",$l,"--right",$r]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p16_reproducibility.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval report compare-builds --left "${E01_FINAL_DIR}" --right "${E01_REPRO_DIR}"

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p16_secret_scan \
  --argv-redacted-json "$(jq -cn --arg b "${E01_BATCH_ID}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","scan-secrets","--repo-root",".","--batch-id",$b,"--include-tracked","--include-untracked","--include-runtime","--strict"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p16_secret_scan.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control scan-secrets --repo-root . --batch-id "${E01_BATCH_ID}" --include-tracked --include-untracked --include-runtime --strict

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p16_test_suite \
  --argv-redacted-json '["uv","run","--frozen","--no-sync","--project","evaluation/e01","pytest","-q","-p","no:cacheprovider","evaluation/e01/tests"]' \
  --out "${E01_VALIDATION_DIR}/verifier_results/p16_test_suite.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 pytest -q -p no:cacheprovider evaluation/e01/tests

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p16_diff_check \
  --argv-redacted-json "$(jq -cn --arg r "${E01_SCOPE_ACCEPTED_HEAD}..${E01_HEAD_SHA}" '["git","diff","--check",$r]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p16_diff_check.json" -- \
  git diff --check "${E01_SCOPE_ACCEPTED_HEAD}..${E01_HEAD_SHA}"

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p16_stage_journal \
  --argv-redacted-json "$(jq -cn --arg i "${E01_ATTEMPT_IDENTITY}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-stage-journal","--attempt-identity",$i,"--strict","--rehash-all"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p16_stage_journal.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-stage-journal --attempt-identity "${E01_ATTEMPT_IDENTITY}" --strict --rehash-all

uv run --frozen --no-sync --project evaluation/e01 e01-eval control seal-controller-verifier-index \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" \
  --results-dir "${E01_VALIDATION_DIR}/verifier_results" \
  --out "${E01_VALIDATION_DIR}/verifier_index.lock.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-controller-acceptance \
  --validation-intent "${E01_VALIDATION_DIR}/validation_intent.json" \
  --verifier-index "${E01_VALIDATION_DIR}/verifier_index.lock.json" \
  --acceptance-outcome "${E01_ACCEPTANCE_OUTCOME}" \
  --out ".runtime/e01/${E01_BATCH_ID}/control/controller/accepted/P16.json"
```

主控还必须读取`final_summary.md`、`claim_readiness.json`、`artifact_manifest.json`和三项P16 row，确认proxy/human、diagnostic/formal、partial/pass未误标。P16 acceptance存在后，主控才可运行最终共同writer：

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-controller-final \
  --batch-id "${E01_BATCH_ID}" \
  --p16-acceptance ".runtime/e01/${E01_BATCH_ID}/control/controller/accepted/P16.json" \
  --run-acceptance "evaluation/e01/reports/${E01_BATCH_ID}/final/run_acceptance.json" \
  --final-artifact-manifest "evaluation/e01/reports/${E01_BATCH_ID}/final/artifact_manifest.json" \
  --out ".runtime/e01/${E01_BATCH_ID}/control/controller/final_acceptance.json"
```

只有`final_acceptance.json`写成后才能宣布完成。executor写完P16 receipt即停止，不能自称PASS，也不得调用任何controller validation/acceptance/final writer。
