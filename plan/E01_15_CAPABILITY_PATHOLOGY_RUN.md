# P15 执行计划：能力探针、固定非成功终态与病理案例分析

## 1. 本阶段边界

本计划只供P15专用写入Agent `e01_p15_executor`执行。P14已由主控验收后，主控才可创建并派发本Agent。本阶段对纯上游实际缺失的机制运行只读capability probe，为每个owner handler写有证据的terminal row；随后建立完整病理案例目录，并让独立reviewer Agent只复核其中固定的残余可接受性子集。写receipt后停止，不得执行P16。

禁止把 ArticleIR、article joint translation、Repair、two-stage HITL 或新增功能复制到上游制造 operand；禁止用 0、空表或“没有发现”代替 typed status。完成 receipt 后停止，不得开始 P16。

## 2. 必填环境变量与阶段入口

```bash
: "${E01_BATCH_ID:?主控必须提供 E01_BATCH_ID}"
: "${E01_STAGE_ID:?主控必须提供字面量 P15}"
: "${E01_STAGE_PLAN:?主控必须提供repo-relative canonical P15 plan path}"
: "${E01_ATTEMPT_MODE:?NEW, RESUME_OPEN, or NEW_AFTER_DISPOSITION}"
: "${E01_CONTROLLER_DISPOSITION:?canonical path or NONE}"
: "${E01_CONTROLLER_DISPOSITION_SHA256:?sha256 or NONE}"
: "${E01_ACCEPTED_HEAD:?主控必须提供 P14 accepted HEAD}"
: "${E01_BASE_SHA:?主控必须提供本次派发瞬间的 working base HEAD}"
: "${E01_DISPATCH_GENERATION:?主控必须提供六位 dispatch generation}"
: "${E01_PREV_ACCEPTANCE:?主控必须提供 P14 controller acceptance 的精确路径}"
: "${E01_PREV_ACCEPTANCE_SHA256:?主控必须提供 P14 acceptance SHA-256}"
: "${E01_PREV_RECEIPT:?主控必须提供 P14 receipt 的精确路径}"
: "${E01_PREV_RECEIPT_SHA256:?主控必须提供 P14 receipt SHA-256}"
: "${E01_PREV_HANDOFF:?主控必须提供 P14 handoff 的精确路径}"
: "${E01_PREV_HANDOFF_SHA256:?主控必须提供 P14 handoff SHA-256}"
: "${E01_PREV_ATTEMPT_ID:?主控必须提供已接受的 P14 attempt ID}"
: "${E01_ATTEMPT_ID:?主控必须提供本阶段 attempt ID，例如 attempt-001}"

case "${E01_BATCH_ID}" in e01-?*) ;; *) echo "invalid E01_BATCH_ID" >&2; exit 64;; esac
case "${E01_BATCH_ID}" in *[!A-Za-z0-9._-]*|*..*) echo "unsafe E01_BATCH_ID" >&2; exit 64;; esac
test "${E01_STAGE_ID}" = P15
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
test "${E01_STAGE_PLAN}" = "plan/E01_15_CAPABILITY_PATHOLOGY_RUN.md"

# 直接前驱只读 preflight 必须先于 attempt identity。失败即停止；此时禁止创建
# P15 attempt、artifact index、handoff 或 receipt。
git cat-file -e "${E01_ACCEPTED_HEAD}^{commit}"
git cat-file -e "${E01_BASE_SHA}^{commit}"
test "$(git rev-parse HEAD)" = "${E01_BASE_SHA}"
git merge-base --is-ancestor "${E01_ACCEPTED_HEAD}" "${E01_BASE_SHA}"
test -f "${E01_STAGE_PLAN}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-accepted-predecessor \
  --acceptance "${E01_PREV_ACCEPTANCE}" --acceptance-sha256 "${E01_PREV_ACCEPTANCE_SHA256}" \
  --receipt "${E01_PREV_RECEIPT}" --receipt-sha256 "${E01_PREV_RECEIPT_SHA256}" \
  --handoff "${E01_PREV_HANDOFF}" --handoff-sha256 "${E01_PREV_HANDOFF_SHA256}" \
  --attempt-id "${E01_PREV_ATTEMPT_ID}" --expected-stage P14 \
  --batch-id "${E01_BATCH_ID}" --accepted-head "${E01_ACCEPTED_HEAD}" --strict
test "$(uv run --frozen --no-sync --project evaluation/e01 e01-eval control accepted-head --acceptance "${E01_PREV_ACCEPTANCE}")" = "${E01_ACCEPTED_HEAD}"

# NEW/NEW_AFTER_DISPOSITION/RESUME_OPEN 的双 HEAD 与 disposition 语义逐字采用
# P02：NEW accepted=base=current；NEW_AFTER base=current=关闭 receipt head 而
# accepted 不变；RESUME base=current 且由同 attempt dispatch/journal 证明为 origin
# descendant。所有 scope/diff 始终从 accepted head 起算。
E01_STAGE_DIR=".runtime/e01/${E01_BATCH_ID}/control/stages/${E01_STAGE_ID}/${E01_ATTEMPT_ID}"
E01_ATTEMPT_IDENTITY="${E01_STAGE_DIR}/attempt_identity.json"
E01_ARTIFACT_INDEX="${E01_STAGE_DIR}/artifact_index.json"
E01_RECEIPT_INPUT="${E01_STAGE_DIR}/receipt_write_input.json"
E01_PRIOR_RECEIPT_INDEX="${E01_STAGE_DIR}/prior_accepted_receipts.json"
E01_STAGE_HANDOFF="${E01_STAGE_DIR}/handoff_manifest.json"
E01_STAGE_RECEIPT="${E01_STAGE_DIR}/receipt.json"

# preflight 通过后，这是第一条会写本批控制状态的命令。
uv run --frozen --no-sync --project evaluation/e01 e01-eval control init-stage-attempt \
  --batch-id "${E01_BATCH_ID}" --stage P15 --attempt-id "${E01_ATTEMPT_ID}" \
  --mode "${E01_ATTEMPT_MODE}" --dispatch-generation "${E01_DISPATCH_GENERATION}" \
  --accepted-head "${E01_ACCEPTED_HEAD}" --working-base "${E01_BASE_SHA}" \
  --controller-disposition "${E01_CONTROLLER_DISPOSITION}" \
  --controller-disposition-sha256 "${E01_CONTROLLER_DISPOSITION_SHA256}" \
  --plan "${E01_STAGE_PLAN}" \
  --out "${E01_ATTEMPT_IDENTITY}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-stage-journal \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --strict --rehash-all

# attempt identity durable后才允许其余业务读取、写入或mkdir。
E01_EXTERNAL_TMP="$(mktemp -d "${TMPDIR:-/tmp}/e01-P15-XXXXXX")"
E01_EXTERNAL_TMP="$(realpath "${E01_EXTERNAL_TMP}")"
case "${E01_EXTERNAL_TMP}" in "${E01_REPO_ROOT}"|"${E01_REPO_ROOT}/"*) echo "temp root must be outside repo" >&2; exit 64;; esac
export TMPDIR="${E01_EXTERNAL_TMP}"
export UV_CACHE_DIR="${E01_EXTERNAL_TMP}/uv-cache"
mkdir -p "${UV_CACHE_DIR}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt-chain \
  --tip-acceptance "${E01_PREV_ACCEPTANCE}" \
  --tip-acceptance-sha256 "${E01_PREV_ACCEPTANCE_SHA256}" \
  --from P01 --through P14 --rehash-all \
  --out "${E01_PRIOR_RECEIPT_INDEX}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval contracts verify-evaluator-bundle \
  --bundle evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json --rehash-all --expected-handlers 81
```

`init-stage-attempt` 已绑定 `DISPATCH_BOUND`；P15 随后必须通过 P02 journal writer
顺序绑定 `PREDECESSOR_VERIFIED`、capability/pathology/reviewer 各里程碑、每次
`REVIEW_SPAWN_INTENT/RESULT`、提交后的 `HEAD_ADVANCED`，RESUME 时还必须以
`RECOVERED_HEAD_ADVANCE` 绑定上次 checkpoint 后的完整连续 commits，最终以
`TERMINAL_PREPARED` 同时绑定 artifact index、receipt input 与 prior index hash。
只允许同 attempt 的连续 sequence 和 canonical payload/event 路径；禁止 latest、
mtime、最大编号发现或 JSONL append。
最终receipt必须由writer派生并验证
`accepted_head_sha=E01_ACCEPTED_HEAD`、`last_dispatch_base_sha=E01_BASE_SHA`、
`head_sha=current HEAD`与immutable `attempt_origin_sha`；scope固定从accepted head起算。

任一检查失败即停止，不运行 probe 或 reviewer。

`${E01_PRIOR_RECEIPT_INDEX}` 的每个 P01–P14 entry 必须恰含 `stage_id,attempt_id,acceptance_path,acceptance_sha256,receipt_path,receipt_sha256,handoff_manifest_path,handoff_manifest_sha256,accepted_head_sha`，并逐项重哈希 controller accepted record；禁止 receipt tip、`latest` 或目录排序。只有主控能创建 `.runtime/e01/${E01_BATCH_ID}/control/controller/accepted/P14.json`，执行者与 reviewer 不得写 acceptance。

## 2.1 工具与 fork 决策

P15 不得把对象策略和本阶段动作合成一句“复用”。`tool_strategy` 只从 P02
`contracts/tool_strategy.v1.json` 按 exact `object_id` 读取；本阶段另写下列
`stage_action`：

| 冻结对象 | immutable `tool_strategy` | P15 `stage_action` |
| --- | --- | --- |
| P06 capability harness object | `NEW_IMPLEMENTATION` | `RUN_PROBE` |
| P06 pathology selector/reporter object | `NEW_IMPLEMENTATION` | `EXECUTE_FROZEN_IMPLEMENTATION` |
| P06 proxy review object | `NEW_IMPLEMENTATION` | `EXECUTE_FROZEN_IMPLEMENTATION` |
| ArticleIR、joint translation、Repair、two-stage HITL、ablation 能力对象 | `PROBE_ONLY` | `RUN_PROBE` |
| P03/P04 extractor 与 P07 normalized source rows | extractor/依赖按 P02 原策略，source row 为 `READ_ONLY_REFERENCE` | extractor `CALL_UNCHANGED`，source row `CONSUME_READ_ONLY` |

每条 stage-action row 只含 `stage_id=P15,object_id,stage_action,evidence_refs[]`；
不得覆写对象 registry。`PROBE_ONLY` 对象只能查存在性，不能 fork、复制或补实现。
residual reviewer 固定 `gpt-5.6-sol/high/fork_turns=none`、
`INSTRUCTION_AND_PACKET_ONLY`；不得由 executor 自答或用同一 response 重采样替代。
本阶段不修改产品、翻译输出、合同或 universe。

## 3. 必须重新哈希的前置输入

P15 从 P14 handoff 获取并重新哈希：

```text
evaluation/e01/frozen/audit/product_tree.lock.json
evaluation/e01/frozen/audit/upstream_capabilities.lock.json
evaluation/e01/frozen/audit/protected_paths.lock.json
evaluation/e01/contracts/status_contract.v1.json
evaluation/e01/contracts/metric_registry.v1.json
evaluation/e01/contracts/tool_strategy.v1.json
evaluation/e01/contracts/stage_action.v1.json
evaluation/e01/contracts/operand_universe_registry.v1.json
evaluation/e01/contracts/expected_result_predicate_matrix.v1.json
evaluation/e01/schemas/operand_state.schema.json
evaluation/e01/schemas/handler_item_result.schema.json
evaluation/e01/contracts/capability_contract.v1.json
evaluation/e01/contracts/pathology_contract.v1.json
evaluation/e01/contracts/proxy_review_contract.v1.json
evaluation/e01/contracts/proxy_dispatch_contract.v1.json
evaluation/e01/schemas/review_packet.schema.json
evaluation/e01/schemas/review_response.schema.json
evaluation/e01/contracts/build/P06/build_manifest.lock.json
evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json
evaluation/e01/frozen/source/term_occurrence_universe.lock.jsonl
evaluation/e01/frozen/source/page_kind_universe.lock.json
evaluation/e01/frozen/source/drop_cap_keep_universe.lock.json
evaluation/e01/frozen/target/item_universes.lock.json
evaluation/e01/frozen/target/comparability.lock.json
evaluation/e01/reports/${E01_BATCH_ID}/translation_run_summary.json
evaluation/e01/reports/${E01_BATCH_ID}/ledgers/P11_operand_states.jsonl
evaluation/e01/reports/${E01_BATCH_ID}/ledgers/P11_items.jsonl
evaluation/e01/reports/${E01_BATCH_ID}/ledgers/P11_metrics.jsonl
evaluation/e01/reports/${E01_BATCH_ID}/ledgers/P12_operand_states.jsonl
evaluation/e01/reports/${E01_BATCH_ID}/ledgers/P12_items.jsonl
evaluation/e01/reports/${E01_BATCH_ID}/ledgers/P12_metrics.jsonl
evaluation/e01/reports/${E01_BATCH_ID}/ledgers/P13_items.jsonl
evaluation/e01/reports/${E01_BATCH_ID}/ledgers/P13_metrics.jsonl
evaluation/e01/reports/${E01_BATCH_ID}/ledgers/P14_items.jsonl
evaluation/e01/reports/${E01_BATCH_ID}/ledgers/P14_metrics.jsonl
evaluation/e01/reports/${E01_BATCH_ID}/agent_proxy_results.json
```

任一 ledger 缺失、schema 不合法或 hash 漂移时不得生成 capability row。

residual review 不猜 prompt 文件名。P15 必须从 P06 `build_manifest.lock.json` 读取并重哈希 `pathology_residual` 的 A/B prompt、C prompt、rubric、packet schema 与 response schema refs，并确认每个 ref/hash 逐项存在于 evaluator bundle；缺失、重复或漂移即停止。

## 4. Capability probe 的证据规则

每个机制至少保存两类彼此独立的证据：

1. CLI/config/consumer graph：是否存在入口、配置与实际消费点；
2. state/schema/artifact：本批真实产物是否产生所需状态、identity 或 trace；
3. 必要时增加 dependency/entry-path probe。

单独一次 `rg` 未命中不能证明能力缺失。probe 必须记录 path、symbol/schema、blob hash、probe version和结论理由；只读产品与既有 artifact，不 import 缺失机制，不修改 producer。

`UNSUPPORTED/CAPABILITY_ABSENT` 表示上游没有该 operand，不是质量 0。`NOT_APPLICABLE` 表示当前固定 universe 无 case 或主动未触发；`NOT_EVALUABLE` 表示比较所需 treatment/证据不足；三者不得互换。

## 5. P15 owner handler 的精确预期矩阵

以下矩阵由 P06 capability contract 预冻结。P15 只能验证，不能看完结果后改 whitelist。

矩阵中的 pair 不是“每个 ID 只写一行”：必须先按 registry 的 `allowed_arms × allowed_subtypes × allowed_strata` 和冻结的 document/direction/branch/reason values 展开全部合法 row key，再按该row的P02有序`expected_result_predicates[]`选择唯一预期 pair。大多数CAP row为固定pair；`decision.source_reference_validity`必须按eligible membership在SUCCESS与NO_CASE间选择，不能把overall结果复制到零例document。任何合法 key 缺行、额外 key、多行或使用错误 `metric_id,arm_id,subtype_id,stratum_type,stratum_value` 组合，均是 protocol failure。

| metric ID | 唯一预期正常终态 | reason | method / scope |
| --- | --- | --- | --- |
| `comparison.formal_page_block_vs_article_seam` | `UNSUPPORTED` | `CAPABILITY_ABSENT` | `CAPABILITY_PROBE/NONE` |
| `layout.article_region_envelope_iou` | `UNSUPPORTED` | `CAPABILITY_ABSENT` | `CAPABILITY_PROBE/NONE` |
| `conservation.translation_to_render` | `UNSUPPORTED` | `CAPABILITY_ABSENT` | `CAPABILITY_PROBE/NONE` |
| `conservation.article_attribution` | `UNSUPPORTED` | `CAPABILITY_ABSENT` | `CAPABILITY_PROBE/NONE` |
| `conservation.continuity_chain_text` | `UNSUPPORTED` | `CAPABILITY_ABSENT` | `CAPABILITY_PROBE/NONE` |
| `conservation.backfill_interval_no_gap_overlap` | `UNSUPPORTED` | `CAPABILITY_ABSENT` | `CAPABILITY_PROBE/NONE` |
| `conservation.untouched_after_repair` | `UNSUPPORTED` | `CAPABILITY_ABSENT` | `CAPABILITY_PROBE/NONE` |
| `repair.pre_post_reduction` | `UNSUPPORTED` | `CAPABILITY_ABSENT` | `CAPABILITY_PROBE/NONE` |
| `repair.closed_action_schema` | `UNSUPPORTED` | `CAPABILITY_ABSENT` | `CAPABILITY_PROBE/NONE` |
| `repair.parameter_bounds` | `UNSUPPORTED` | `CAPABILITY_ABSENT` | `CAPABILITY_PROBE/NONE` |
| `repair.executor_revalidation` | `UNSUPPORTED` | `CAPABILITY_ABSENT` | `CAPABILITY_PROBE/NONE` |
| `repair.invariant_protection` | `UNSUPPORTED` | `CAPABILITY_ABSENT` | `CAPABILITY_PROBE/NONE` |
| `repair.detector_recheck` | `UNSUPPORTED` | `CAPABILITY_ABSENT` | `CAPABILITY_PROBE/NONE` |
| `repair.round_acceptance` | `UNSUPPORTED` | `CAPABILITY_ABSENT` | `CAPABILITY_PROBE/NONE` |
| `repair.audit_log` | `UNSUPPORTED` | `CAPABILITY_ABSENT` | `CAPABILITY_PROBE/NONE` |
| `repair.rollback` | `UNSUPPORTED` | `CAPABILITY_ABSENT` | `CAPABILITY_PROBE/NONE` |
| `repair.replay` | `UNSUPPORTED` | `CAPABILITY_ABSENT` | `CAPABILITY_PROBE/NONE` |
| `repair.termination_bounds` | `UNSUPPORTED` | `CAPABILITY_ABSENT` | `CAPABILITY_PROBE/NONE` |
| `repair.residual_issue_report` | `UNSUPPORTED` | `CAPABILITY_ABSENT` | `CAPABILITY_PROBE/NONE` |
| `repair.agent_proxy_residual_acceptance` | `UNSUPPORTED` | `CAPABILITY_ABSENT` | `CAPABILITY_PROBE/NONE` |
| `decision.source_reference_validity` | eligible refs > 0 时 `SUCCESS`；eligible refs = 0 时 `NOT_APPLICABLE` | 分别为 `NONE`；`NO_CASE` | `DETERMINISTIC/DIAGNOSTIC` |
| `hitl.formal_two_stage_term_delivery` | `UNSUPPORTED` | `CAPABILITY_ABSENT` | `CAPABILITY_PROBE/NONE` |
| `hitl.formal_term_priority` | `UNSUPPORTED` | `CAPABILITY_ABSENT` | `CAPABILITY_PROBE/NONE` |
| `hitl.human_over_auto_term_priority` | `UNSUPPORTED` | `CAPABILITY_ABSENT` | `CAPABILITY_PROBE/NONE` |
| `hitl.page_policy_delivery` | `UNSUPPORTED` | `CAPABILITY_ABSENT` | `CAPABILITY_PROBE/NONE` |
| `hitl.page_policy_priority` | `UNSUPPORTED` | `CAPABILITY_ABSENT` | `CAPABILITY_PROBE/NONE` |
| `hitl.drop_cap_delivery` | `UNSUPPORTED` | `CAPABILITY_ABSENT` | `CAPABILITY_PROBE/NONE` |
| `hitl.drop_cap_priority` | `UNSUPPORTED` | `CAPABILITY_ABSENT` | `CAPABILITY_PROBE/NONE` |
| `hitl.decision_persistence` | `UNSUPPORTED` | `CAPABILITY_ABSENT` | `CAPABILITY_PROBE/NONE` |
| `ablation.project_mechanism_arms` | `UNSUPPORTED` | `CAPABILITY_ABSENT` | `CAPABILITY_PROBE/NONE` |
| `diagnostic.pathological_failure_catalog` | `SUCCESS` | `NONE` | `DETERMINISTIC/DIAGNOSTIC` |

`repair.agent_proxy_residual_acceptance` 与其余 repair handler 一样只允许 `arm_id=upstream_capability`，并固定为 `UNSUPPORTED/CAPABILITY_ABSENT + CAPABILITY_PROBE/NONE`。纯上游没有 repair residual set；不得借用 historical/new 最终 PDF 的可见缺陷把该 metric 改成成功，也不得为它生成 `historical` 或 `new` row。

`diagnostic.pathological_failure_catalog` 依 P02 允许分别投影 `historical`、`new`、`upstream_capability`。前两臂 catalog 记录输出侧 case；`upstream_capability` catalog 记录机制缺失/无 treatment 等 case。第7节 residual proxy verdict 只是前两臂 catalog case 的 secondary evidence，不产生新的 metric ID，不改变该 handler 的 `DETERMINISTIC/DIAGNOSTIC` 主方法。代理判为 `requires_manual_followup` 是处置结论，不能把不利判断误写成 reviewer failure。

实际`(execution_status,reason_code)`必须精确服从每个registry行自己的P02 profile。尤其所有CAP行除表中业务终态外，只能在probe runtime异常时写`FAILED/EVALUATOR_RUNTIME_ERROR`、在协议验证失败时写`FAILED/PROTOCOL_VALIDATION_FAILED`；不得借用SOURCE/PATH profile的失败reason。expected-status whitelist必须覆盖全部预期非成功和条件行。任何未列pair或预期SUCCESS未执行都使阶段失败；禁止现场扩白名单。

## 6. 各机制实际测什么

- formal page/block-vs-article：同一接缝在现有上游处理与 article joint treatment 之间的 paired MQM；纯上游缺少后者对应的机制能力，因此CAP profile固定为`UNSUPPORTED/CAPABILITY_ABSENT`，不能改写成任何cross-arm状态。
- ArticleIR envelope：权威文章区域在 source/target 的 IoU；纯上游没有 ArticleIR identity。
- translation→render、article attribution、chain text、backfill intervals：分别要求稳定 translated block→render identity、target fragment article ID、merged unit→片段守恒和无 gap/overlap interval trace；PDF 表面映射不能冒充权威内部 identity。
- Repair handlers：检查 pre/post defect set、封闭动作、参数界、executor复验、不变量、动作后检测、round accept/reject、审计日志、rollback、replay、终止上限与残余报告；上游缺 repair state 时逐行 unsupported，不能共用一条空证据。
- source reference validity：外部重验 107 terms、53 page-kind、4 drop-cap 引用仍匹配 source。每个 registry document/direction/overall row先读取其冻结 membership；membership=0 时必须 `NOT_APPLICABLE/NO_CASE`，此判定优先于引用可解析性。有记录时 valid/invalid/unresolved 全部进入固定 denominator；即使全为 invalid/unresolved 仍是 `SUCCESS/NONE`、numerator=0、denominator>0，不得误写 NO_CASE 或 mapping unresolved。
- formal HITL：检查两阶段 consumer、delivery、priority 与 persistence；可见术语或版面恰好匹配不能反推这些内部机制。
- human-over-auto：它要求正式人工优先级机制；本批纯上游缺该能力，CAP profile固定为`UNSUPPORTED/CAPABILITY_ABSENT`。关闭auto extraction只是运行配置事实，不能改变CAP handler终态。
- project ablation：要求新增机制 on/off treatment arms；纯上游缺少项目消融能力，CAP profile固定为`UNSUPPORTED/CAPABILITY_ABSENT`，两个upstream配置不能冒充项目消融。

P14 的可见 page-kind/drop-cap结果仍是独立 diagnostic，不得被 P15 formal HITL terminal rows覆盖。

## 7. Pathology：完整目录与代理子集严格分离

### 7.1 Deterministic catalog 全集

先写完第5节除 `diagnostic.pathological_failure_catalog` 外的全部 P15 terminal rows，
然后在任何 catalog case、catalog metric row、residual packet或review result产生前，
原子冻结唯一 selection input：

```text
.runtime/e01/${E01_BATCH_ID}/proxy/pathology/case_selection/selection_input_snapshot.lock.json
```

该 snapshot 必须以 JCS hash 锁定 P09–P14 已验收 terminal ledgers、P15 capability/
source-reference rows、P10 provisional comparability evidence、P06 selector contract与
registry matrix；逐 source artifact保存 canonical path、SHA-256、schema和producer
receipt hash。它必须显式排除 `diagnostic.pathological_failure_catalog` 自身的任何
metric/item row、`case_selection/**`产物、residual universe/packet/reviewer/adjudication
产物、P16 quality gate与全部最终报告。selector只能消费该 snapshot，不能读取自己
正在生成的 catalog；snapshot 一经创建只能byte-identical复验。

固定选择必须包含：

- P09 所有 terminal data failures；
- P10 comparability provisional evidence 若为 non-success，即使其正式 metric row 由 P16 创建；
- P11–P14 全部 `FAILED`、unknown、`UNSUPPORTED`、`NOT_APPLICABLE`、`NOT_EVALUABLE` item/metric；
- snapshot 中 P15 自己刚生成的全部 non-success terminal rows（明确排除 catalog 自身）；
- P06 冻结规则选出的每个连续指标 top/bottom extremes；
- deterministic-vs-Agent冲突、A/B/C unresolved或高分歧；
- official editorial diagnostic points；
- major/critical visual defects、completeness failure和hard conservation failure。

`diagnostic.pathological_failure_catalog` 是 deterministic catalog：每个 case 写 selection rule、source metric/item、arm/page/item、`OBSERVED|TRACE_SUPPORTED|HYPOTHESIS|UNKNOWN`、evidence、影响和归因边界。它覆盖全部选择项，不要求每项由 Agent复核。没有 trace 时不得把 hypothesis 写成根因。所有 runtime selection、subset lock、review packet、disagreement 与 reviewer 状态都必须位于 canonical `.runtime/e01/${E01_BATCH_ID}/proxy/pathology/` 树；确定性 selection 专用子树为 `case_selection/`，不得另建 `.runtime/e01/${E01_BATCH_ID}/pathology/`。

case identity 与 conflict predicate在 selection 前冻结如下：

```text
pathology_case_id = lowercase_hex(SHA256(LP(
  "e01-pathology-case-v1",
  source_metric_id, source_arm_id, source_subtype_id,
  source_stratum_type, source_stratum_value,
  source_handler_item_key_or_metric_row_key,
  canonical_item_id_or_empty, source_page_id_or_empty
)))
```

ID 输入只取 snapshot 内 immutable row/item identity，不含selection reason、数组位置、
文件路径、rounded value或review输出顺序。同一case命中多条规则只保留一个ID，并按
封闭顺序合并全部 `reason_codes[]` 与 evidence refs；禁止按每条reason复制case。

`detector-vs-Agent` 只在同一 arm×canonical page/item×defect subtype上做二值比较。
detector端：schema-valid `NO_DEFECT`/severity=`none` 为 `ABSENT`，schema-valid
`minor|major|critical` 为 `PRESENT`；缺operand、not-assessable、runtime/review/protocol
failure或没有同identity detector row均为 `UNKNOWN`。Agent端先取已seal C resolution；
C若给出可判定 `none|minor|major|critical`，它优先于A/B。没有C（因为A/B一致）时只在
A与B均valid且同值时取共同二值；C unresolved/failed、A/B任一invalid、
`not_assessable`或不一致但未获C解决均为 `UNKNOWN`。只有两端都为
`PRESENT|ABSENT`且值相反才命中 conflict并写 `review_disagreement`；任一端UNKNOWN
不算冲突，只按其他规则可写 `operand_unknown`。C优先规则不能被A/B多数票覆盖。

连续值极端在 snapshot 内按每个 `(metric_id,arm_id,direction)`、未四舍五入值，
固定 `K=5` 选择最高/最低；第K位同值 ties 全纳入，不足K则全取。snapshot同时锁
每组排序输入hash、上下cut value、全部tie IDs和selected IDs；catalog不得重排后重选。

每个case的`reason_codes[]`只能从P06封闭九值枚举取值并按固定顺序去重：`hard_failure,metric_extreme_low,metric_extreme_high,operand_unknown,expected_non_success,unexpected_non_success,review_disagreement,external_block,protocol_failure`。capability registry声明预期的typed N/A写`expected_non_success`，未预期非成功写`unexpected_non_success`；unsupported/not-evaluable/no-case写`operand_unknown`；A/B/C或detector冲突写`review_disagreement`；review response/repair最终失败同时写`hard_failure`，其metric terminal必须使用PATH profile合法的`FAILED/REVIEW_FAILED`。P16后算出的quality gate失败只进入独立非metric报告字段，不能追加或改写P15 catalog。不得以自由文本替代reason，也不得把这些reason写入drop-cap专用`decision_branch`。

### 7.2 Agent residual subset

只把以下固定子集送代理复核：major/critical 可见缺陷、hard output/conservation failure、A/B/C unresolved，以及 P06 contract 明确要求人工式可接受性判断的case。单纯capability absence、无case和配置不可比只进入deterministic catalog，不浪费代理复核。

A/B 对每个子集项只使用 P06 冻结 verdict：

```text
ACCEPTABLE
NOT_ACCEPTABLE
DIFFERENT_NOT_WORSE
NOT_ASSESSABLE
```

C 只裁决 A/B 实质分歧。`requires_manual_followup` 只能作为由 verdict 与固定规则派生的处置字段，不能替代或扩展 verdict 枚举。结果 artifact 固定名为 `pathology_residual_proxy_reviews.json`，只作为 `diagnostic.pathological_failure_catalog` 中 historical/new case 的 secondary 诊断证据；它不写 `repair.agent_proxy_residual_acceptance`，不证明上游存在 repair loop，也不称人工验收。

## 8. P15 reviewer durable 派发

复用P06/P14已验收的完整生产命令：`proxy dispatch-plan`、`dispatch-intent`、
`record-spawn-result`、`next-generation`、`attach-agent`、
`recover-task --runtime-agent-id|--runtime-agent-snapshot`、`ingest-response`、
`repair-intent`、`record-repair-followup-result`、`next-repair-delivery`、
`attach-repair --repair-delivery-generation`、
`recover-repair --repair-delivery-generation --runtime-agent-id|--runtime-agent-snapshot`、
`ingest-repair-response`、`seal-role`。固定program/generation task ID：

```text
LP(x1,...,xn) = concat(uint64_big_endian(byte_length(x_i)) || raw_bytes(x_i))
review_program_id = sha256(LP("proxy-review-program-v1",E01_BATCH_ID,"pathology","pathology_residual",packet_manifest_sha256))
reviewer_role = lower(role), role in A|B|C
generation = g0001 | g0002
review_task_id = sha256(LP("proxy-review-task-v2",review_program_id,reviewer_role,shard_id,generation))
task_name = e01_pathology_pathology_residual_{shard_id}_{reviewer_role}_{generation}_{review_task_id前12位}
```

`reviewer_role`只允许`a|b|c`，`shard_id`匹配`s[0-9]{4}`，generation从g0001
开始且`max_generation=g0002`，绝无g0003；task_name整体匹配`[a-z0-9_]+`。
跨generation的packet/prompt/rubric/schema/reviewer-config hashes必须逐字不变。

A/B/C 的 reviewer 请求配置逐字固定为 `model=gpt-5.6-sol`、`reasoning_effort=high`、`fork_turns=none`，并与P06 manifest、dispatch plan和实际spawn调用一致。provenance只要求保存requested三值、spawn被runtime接受的事件与runtime Agent ID；协作runtime未承诺返回actual model/reasoning/fork字段，故actual统一披露为`NOT_RUNTIME_VERIFIABLE`，不得因这些字段缺失而`BLOCKED_EXTERNAL`。只有runtime原始结果明确拒绝固定spawn请求并证明没有创建Agent时，才可按拒绝原因进入关闭分支；无法证明是否创建必须走ambiguity/abort。A/B 的每个冻结 shard×role task 必须各创建一个该配置 Agent，使用相同 rubric但不共享上下文或结果；C 只能在 A/B seal 与 disagreement lock 后按 disagreement shard逐 task创建。每个 task 先持久化 intent，随后精确调用 `spawn_agent({task_name, message: spawn_message_exact, fork_turns:"none", model:"gpt-5.6-sol", reasoning_effort:"high"})`，不得添加`tools_allowed`或content blocks；调用结果必须先原子保存，再以`record-spawn-result`闭合三态，accepted后才attach/ingest。message只允许对`allowed_crop_paths`使用`view_image`，禁止shell/web/search/其他文件。intent 已存在但未 attach 时，先按冻结 task_name 在协作运行时查找；恰有一个 Agent 才恢复为`SPAWN_ACCEPTED`，找不到或多个均为`SPAWN_AMBIGUOUS/ABORTED_PROTOCOL`，绝不respawn。C不能替代缺失A/B。

每个固定 task 还必须写 P02 `review_task_generation.v1`，generation 从 `g0001`
连续；每代先 durable intent、再恰一次 spawn、再 terminal result，并把两步分别绑定
stage journal `REVIEW_SPAWN_INTENT/RESULT`。结果三态不可互换：明确 accepted且恰有
一个Agent ID=`SPAWN_ACCEPTED`并立即attach；原tool result结构化明确拒绝且证明没有
Agent=`SPAWN_REJECTED_CONFIRMED_NO_AGENT`，保存P02 `rejection_code`与原结果hash，
并按`CAPACITY_UNAVAILABLE|TOOL_UNAVAILABLE|OTHER_CONFIRMED_REJECTION -> BLOCKED_EXTERNAL`、
`PERMISSION_DENIED -> BLOCKED_PERMISSION`、`INVALID_REQUEST -> ABORTED_PROTOCOL`
关闭receipt、next=null；仅主控disposition后的`NEW_AFTER_DISPOSITION`才能由
`next-generation`引用前代terminal创建g0002。timeout、
异常、不可解析或不能证明是否创建=`SPAWN_AMBIGUOUS`，持久化canonical snapshot后
P15=`ABORTED_PROTOCOL`，禁止respawn/role seal。intent后的零匹配或多匹配也只是
ambiguous，不能改称confirmed rejection；唯一匹配只恢复同一代。accepted且pending
只能attach/wait/recover，不能开新代。g0001 schema/task failure可在cap内派生g0002；
g0002仍失败则required item=`REVIEW_FAILED`，绝无g0003。所有代都留在ledger，metric只消费唯一validated代。

pathology dispatch plan root keys 必须恰为 `schema_version,batch_id,phase,family,role,reviewer_role,packet_manifest_path,packet_manifest_sha256,prompt_sha256,rubric_sha256,response_schema_sha256,runtime,max_generation,tasks,dispatch_plan_sha256`；`runtime`逐字为`model=gpt-5.6-sol,reasoning_effort=high,fork_turns=none,isolation_level=INSTRUCTION_AND_PACKET_ONLY`，`max_generation=g0002`。每个g0001 task keys必须恰为`review_program_id,reviewer_role,generation,review_task_id,task_name,shard_id,ordered_item_ids,prior_generation_terminal_ref,prior_generation_terminal_sha256,packet_sha256,prompt_sha256,rubric_sha256,response_schema_sha256,spawn_message_exact,spawn_message_sha256,repair_message_template_exact,repair_message_template_sha256,packet_path,packet_file_sha256,allowed_crop_paths,allowed_crop_hashes,isolation_level`，两个prior字段为null；g0002只由`next-generation`引用g0001 terminal派生。缺键、多键、越界路径或hash不符即停止。

首次 response schema invalid 时，validation errors按固定三元组排序并运行
`repair-intent`；命令锁相同packet/crop/schema、完整raw/error与三个repair hashes，
同时exclusive-create payload intent与首个`repair_delivery_generation=d0001` intent。
只有delivery intent durable后才能向同一Agent精确follow-up一次；随后先原子保存脱敏
call result，再用`record-repair-followup-result`写：明确accepted=
`REPAIR_FOLLOWUP_ACCEPTED`并立即按同delivery generation attach；明确证明既未排队也
未投递=`REPAIR_FOLLOWUP_REJECTED_CONFIRMED_NO_DELIVERY`，按spawn code映射关闭receipt，
仅主控disposition后的`NEW_AFTER_DISPOSITION`可用`next-repair-delivery`派生d0002；
timeout/异常/不可解析/零或多匹配/无法证明投递=`REPAIR_FOLLOWUP_AMBIGUOUS`并使P15
永久`ABORTED_PROTOCOL`。d0001/d0002 target/message/payload hashes完全相同，绝无
d0003；accepted pending只wait/recover同一Agent。repair仍invalid/Agent failed使当前
reviewer generation terminal，cap内可派生g0002，否则全部required case=
`REVIEW_FAILED`。禁止repair-002、新Agent或部分发布。

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy repair-intent \
  --batch-id "${E01_BATCH_ID}" --review-task-id "${E01_REVIEW_TASK_ID}" \
  --invalid-response-sha256 "${E01_INVALID_RESPONSE_SHA256}" \
  --validation-errors-sha256 "${E01_VALIDATION_ERRORS_SHA256}"
case "${E01_REPAIR_FOLLOWUP_STATE}" in
  REPAIR_FOLLOWUP_ACCEPTED|REPAIR_FOLLOWUP_AMBIGUOUS) E01_REPAIR_REJECTION_ARGS=() ;;
  REPAIR_FOLLOWUP_REJECTED_CONFIRMED_NO_DELIVERY) : "${E01_REPAIR_REJECTION_CODE:?confirmed rejection code}"; E01_REPAIR_REJECTION_ARGS=(--rejection-code "${E01_REPAIR_REJECTION_CODE}") ;;
  *) exit 64 ;;
esac
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy record-repair-followup-result \
  --batch-id "${E01_BATCH_ID}" --review-task-id "${E01_REVIEW_TASK_ID}" \
  --repair-delivery-generation "${E01_REPAIR_DELIVERY_GENERATION}" \
  --result-state "${E01_REPAIR_FOLLOWUP_STATE}" --call-result "${E01_REPAIR_FOLLOWUP_RESULT_FILE}" \
  "${E01_REPAIR_REJECTION_ARGS[@]}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy attach-repair \
  --batch-id "${E01_BATCH_ID}" --review-task-id "${E01_REVIEW_TASK_ID}" \
  --repair-delivery-generation "${E01_REPAIR_DELIVERY_GENERATION}" \
  --runtime-agent-id "${E01_REVIEW_AGENT_ID}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy recover-repair \
  --batch-id "${E01_BATCH_ID}" --review-task-id "${E01_REVIEW_TASK_ID}" \
  --repair-delivery-generation "${E01_REPAIR_DELIVERY_GENERATION}" \
  --runtime-agent-id "${E01_REVIEW_AGENT_ID}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy ingest-repair-response \
  --batch-id "${E01_BATCH_ID}" --review-task-id "${E01_REVIEW_TASK_ID}" \
  --raw-response ".runtime/e01/${E01_BATCH_ID}/proxy/pathology/raw/${E01_REVIEW_TASK_ID}.repair-001.response.json"
```

若 residual packet 含图，builder 必须在 `.runtime/e01/${E01_BATCH_ID}/proxy/pathology/packets/pathology_residual/ab/media/{packet_id}/{image_id}.png`（C用 `c_disagreement/media/...`）保存去 metadata、匿名化的 sRGB PNG byte，并在 locked shard payload锁canonical path、byte SHA-256、decoded-pixel hash与尺寸。dispatch task把这些精确路径列入`allowed_crop_paths`；reviewer只可用`view_image`打开这些路径。validator做realpath containment、symlink拒绝、hash和arm/model/source-name泄漏检查；缺图或hash漂移在spawn前停止，不得让Agent根据文字代评。最终报告必须披露这是instruction/packet isolation，不是工具或OS强制隔离。

不设置600秒阶段或reviewer总超时；每个shard terminal后立即写journal。Agent turn结束时由同一P15阶段Agent `e01_p15_executor`依据durable task state恢复，不能换reviewer重做。pre-adjudication raw agreement/κ必须按每个registry stratum汇总全部共同有效item的pooled confusion matrix后计算；direction/overall不得macro-average document κ，C结果不回写pre-C κ。

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy dispatch-plan \
  --batch-id "${E01_BATCH_ID}" --phase pathology --family pathology_residual \
  --role "${E01_REVIEW_ROLE}" --packets "${E01_REVIEW_PACKET_MANIFEST}" \
  --out "${E01_REVIEW_DISPATCH_PLAN}"

uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy dispatch-intent \
  --batch-id "${E01_BATCH_ID}" --review-task-id "${E01_REVIEW_TASK_ID}"
case "${E01_REVIEW_SPAWN_STATE}" in
  SPAWN_ACCEPTED|SPAWN_AMBIGUOUS) E01_REVIEW_REJECTION_ARGS=() ;;
  SPAWN_REJECTED_CONFIRMED_NO_AGENT) : "${E01_REVIEW_REJECTION_CODE:?confirmed rejection code}"; E01_REVIEW_REJECTION_ARGS=(--rejection-code "${E01_REVIEW_REJECTION_CODE}") ;;
  *) exit 64 ;;
esac
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy record-spawn-result \
  --batch-id "${E01_BATCH_ID}" --review-task-id "${E01_REVIEW_TASK_ID}" \
  --result-state "${E01_REVIEW_SPAWN_STATE}" --call-result "${E01_REVIEW_SPAWN_RESULT_FILE}" \
  "${E01_REVIEW_REJECTION_ARGS[@]}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy attach-agent \
  --batch-id "${E01_BATCH_ID}" --review-task-id "${E01_REVIEW_TASK_ID}" --runtime-agent-id "${E01_REVIEW_AGENT_ID}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy ingest-response \
  --batch-id "${E01_BATCH_ID}" --review-task-id "${E01_REVIEW_TASK_ID}" --raw-response "${E01_REVIEW_RESPONSE_FILE}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy recover-task \
  --batch-id "${E01_BATCH_ID}" --review-task-id "${E01_REVIEW_TASK_ID}" --runtime-agent-id "${E01_REVIEW_AGENT_ID}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy recover-task \
  --batch-id "${E01_BATCH_ID}" --review-task-id "${E01_REVIEW_TASK_ID}" --runtime-agent-snapshot "${E01_REVIEW_AGENT_SNAPSHOT}"
```

上述 review role、packet manifest、dispatch plan、task ID、Agent ID和response path每次使用前必须非空。令 `R=.runtime/e01/${E01_BATCH_ID}/proxy/pathology`：universe=`R/packets/pathology_residual/universe.lock.json`，A/B manifest=`R/packets/pathology_residual/ab/packet_manifest.lock.json`，C disagreements=`R/packets/pathology_residual/c_disagreement/disagreements.lock.json`，C manifest=`R/packets/pathology_residual/c_disagreement/packet_manifest.lock.json`，dispatch=`R/dispatch_plans/pathology_residual/${E01_REVIEW_ROLE}.lock.json`。每个 task 的 durable artifacts 必须逐字遵循 P06：dispatch intent=`R/intents/{task}.dispatch.json`；generation terminal=`R/review_generations/{review_program_id}/{reviewer_role}/{shard_id}/{generation}.lock.json`；repair payload intent=`R/intents/{task}.repair-001.json`；repair delivery intent/result=`R/intents/{task}.repair-001.{d0001|d0002}.delivery.json|result.json`；Agent link=`R/agent_links/{task}.dispatch.json|repair-001.{delivery_generation}.json`；recovery snapshot=`R/runtime_snapshots/{task}.dispatch.recovery.lock.json|repair-001.{delivery_generation}.recovery.lock.json`；raw/validation=`R/raw/{task}.base.response.json|repair-001.response.json`与对应`validated/`文件；terminal=`R/task_terminals/{task}.lock.json`；role seal=`R/role_seals/{family}.{role}.lock.json`。禁止非 `.lock.json` dispatch、第二份 disagreement tree 或自选 journal root。intent 未 attach 时立即把 runtime snapshot exclusive-create到对应canonical `runtime_snapshots/`路径：唯一匹配用 `--runtime-agent-id` recover；零个或多个匹配用 `--runtime-agent-snapshot` 持久化ambiguity与snapshot hash后停止，绝不respawn。A/B 分布分别报告；C-adjudicated分布另列，不覆盖 A/B。

## 9. 执行顺序与命令

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval capability probe --repo-root . --batch-id "${E01_BATCH_ID}" --all-registered --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval capability verify-decisions --repo-root . --batch-id "${E01_BATCH_ID}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval capability audit-config --repo-root . --batch-id "${E01_BATCH_ID}" --reject-sample-specific-rules

E01_PATHOLOGY_SELECTION_SNAPSHOT=".runtime/e01/${E01_BATCH_ID}/proxy/pathology/case_selection/selection_input_snapshot.lock.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval pathology build --batch-id "${E01_BATCH_ID}" --fixed-selection
test -f "${E01_PATHOLOGY_SELECTION_SNAPSHOT}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval pathology freeze-residual-subset --batch-id "${E01_BATCH_ID}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy verify-packets --batch-id "${E01_BATCH_ID}" --phase pathology --deny-leaks --strict

# 按第8节先为 A/B 各生成 plan并完成 intent、spawn、attach、ingest。
E01_REVIEW_UNIVERSE_LOCK=".runtime/e01/${E01_BATCH_ID}/proxy/pathology/packets/pathology_residual/universe.lock.json"
E01_REVIEW_PACKET_MANIFEST=".runtime/e01/${E01_BATCH_ID}/proxy/pathology/packets/pathology_residual/ab/packet_manifest.lock.json"
test -f "${E01_REVIEW_UNIVERSE_LOCK}"
test -f "${E01_REVIEW_PACKET_MANIFEST}"
for E01_REVIEW_ROLE in A B; do
  E01_REVIEW_DISPATCH_PLAN=".runtime/e01/${E01_BATCH_ID}/proxy/pathology/dispatch_plans/pathology_residual/${E01_REVIEW_ROLE}.lock.json"
  uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy dispatch-plan --batch-id "${E01_BATCH_ID}" --phase pathology --family pathology_residual --role "${E01_REVIEW_ROLE}" --packets "${E01_REVIEW_PACKET_MANIFEST}" --out "${E01_REVIEW_DISPATCH_PLAN}"
done
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy validate --batch-id "${E01_BATCH_ID}" --phase pathology --reviewer A --all
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy validate --batch-id "${E01_BATCH_ID}" --phase pathology --reviewer B --all
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy seal-role --batch-id "${E01_BATCH_ID}" --phase pathology --family pathology_residual --role A
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy seal-role --batch-id "${E01_BATCH_ID}" --phase pathology --family pathology_residual --role B
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy agreement --batch-id "${E01_BATCH_ID}" --phase pathology --family pathology_residual --pre-adjudication
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy build-adjudication --batch-id "${E01_BATCH_ID}" --phase pathology --family pathology_residual --disagreements-only

# C plan只使用 disagreement packet；按同一 durable 协议派发后校验并seal。
E01_REVIEW_ROLE=C
E01_REVIEW_DISAGREEMENTS=".runtime/e01/${E01_BATCH_ID}/proxy/pathology/packets/pathology_residual/c_disagreement/disagreements.lock.json"
E01_REVIEW_PACKET_MANIFEST=".runtime/e01/${E01_BATCH_ID}/proxy/pathology/packets/pathology_residual/c_disagreement/packet_manifest.lock.json"
E01_REVIEW_DISPATCH_PLAN=".runtime/e01/${E01_BATCH_ID}/proxy/pathology/dispatch_plans/pathology_residual/C.lock.json"
test -f "${E01_REVIEW_DISAGREEMENTS}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy dispatch-plan --batch-id "${E01_BATCH_ID}" --phase pathology --family pathology_residual --role C --packets "${E01_REVIEW_PACKET_MANIFEST}" --out "${E01_REVIEW_DISPATCH_PLAN}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy validate --batch-id "${E01_BATCH_ID}" --phase pathology --reviewer C --all
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy seal-role --batch-id "${E01_BATCH_ID}" --phase pathology --family pathology_residual --role C
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy verify-run --batch-id "${E01_BATCH_ID}" --phase pathology --require-a-b-complete --require-c-all-disagreements
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy audit-provenance --batch-id "${E01_BATCH_ID}" --phase pathology --require-distinct-agent-ids --reject-human-labels

uv run --frozen --no-sync --project evaluation/e01 e01-eval pathology finalize --batch-id "${E01_BATCH_ID}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval capability verify-run --batch-id "${E01_BATCH_ID}" --require-all-registered
uv run --frozen --no-sync --project evaluation/e01 e01-eval capability verify-expected-statuses --batch-id "${E01_BATCH_ID}" --all-statuses --strict
```

`packets/pathology_residual/ab/packet_manifest.lock.json` 与 `c_disagreement/packet_manifest.lock.json` 必须逐 shard 引用同批 `universe.lock.json` hash；`review_task_id` 绑定对应 role manifest SHA，而不是只绑定选择 lock。任一漂移即停止。P15 不运行新 translation 或自动 MQM 请求。

## 10. Accounting

```text
P15 owner handlers = exact expected pair + allowed conditional pair + unexpected pair + failed
unexpected pair count = 0
missing owner terminal rows = 0

deterministic pathology selection
  = P09 failures
  ∪ P10 provisional non-success
  ∪ P11–P14 failed/unknown/non-success
  ∪ P15 current non-success excluding diagnostic.pathological_failure_catalog itself
  ∪ frozen extremes/conflicts/official/major-critical cases

all selected case IDs = cataloged + catalog_runtime_failed
residual subset = upstream_not_reviewable + review_expected
review_expected = A_valid + A_failed
review_expected = B_valid + B_failed
A/B substantive disagreements = C_valid + C_unresolved + C_failed
```

集合 union 必须按稳定 case ID 去重，并保留所有 selection reasons，不能重复计数。`catalog_runtime_failed>0` 使对应 `diagnostic.pathological_failure_catalog` stratum=`FAILED/EVALUATOR_RUNTIME_ERROR`。任何 A/B 必需结果失败只使包含该 case 的 historical/new pathology catalog row=`FAILED/REVIEW_FAILED`、`publishable=false`；未受影响 stratum 保持独立终态，`repair.agent_proxy_residual_acceptance` 仍固定为 upstream-capability `UNSUPPORTED/CAPABILITY_ABSENT`。

## 11. 输出与允许写入

```text
evaluation/e01/reports/${E01_BATCH_ID}/ledgers/P15_items.jsonl
evaluation/e01/reports/${E01_BATCH_ID}/ledgers/P15_metrics.jsonl
evaluation/e01/reports/${E01_BATCH_ID}/capability_matrix.json
evaluation/e01/reports/${E01_BATCH_ID}/capability_expected_status_verification.json
evaluation/e01/reports/${E01_BATCH_ID}/decision_reference_validity.json
evaluation/e01/reports/${E01_BATCH_ID}/pathological_failure_catalog.json
evaluation/e01/reports/${E01_BATCH_ID}/pathological_failure_analysis.md
evaluation/e01/reports/${E01_BATCH_ID}/pathology_residual_proxy_reviews.json
evaluation/e01/reports/${E01_BATCH_ID}/agent_proxy_residual_acceptance.json
.runtime/e01/${E01_BATCH_ID}/capability_evidence/**
.runtime/e01/${E01_BATCH_ID}/proxy/pathology/case_selection/selection_input_snapshot.lock.json
.runtime/e01/${E01_BATCH_ID}/proxy/pathology/**
```

`agent_proxy_residual_acceptance.json` 只保存 `repair.agent_proxy_residual_acceptance` 的 `arm_id=upstream_capability`、`UNSUPPORTED/CAPABILITY_ABSENT` capability row及其 probe 证据；不得复制 `pathology_residual_proxy_reviews.json` 的 historical/new verdict、数值或 Agent provenance。

只允许 P15 report/ledger/runtime/control artifacts。禁止产品、evaluator、contract、freeze、source、target、P10–P14 rows修改；禁止增加缺失机制、把 proxy 写成人类或把 unsupported 写 0 分。

## 12. Receipt、handoff 与主控验收

完成所有 terminal rows 后，把允许的 tracked 小型 ledger/report 以提交主题
`eval(e01): audit upstream capabilities and pathological cases`提交；runtime probe/raw
不提交。提交后追加 `HEAD_ADVANCED`，确认current HEAD为本阶段最终HEAD。全部 verifier
必须通过P02 `record-executor-test`实际执行并原子写 `${E01_STAGE_DIR}/tests/`。

### 12.1 READY writer 分支

P15先生成 `.runtime/e01/${E01_BATCH_ID}/capability_evidence/input_rehash_manifest.lock.json`
逐项锁第3节输入和P14 handoff IDs；selection snapshot、完整catalog、proxy final seal及
probe证据由各自manifest索引。只有 expected-status、pathology、proxy、accounting 全部
通过，才用canonical producer创建：

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-executor-test \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --command-id p15_capability_run \
  --argv-redacted-json "$(jq -cn --arg b "${E01_BATCH_ID}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","capability","verify-run","--batch-id",$b,"--require-all-registered"]')" \
  --out "${E01_STAGE_DIR}/tests/p15_capability_run.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval capability verify-run --batch-id "${E01_BATCH_ID}" --require-all-registered
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-executor-test \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --command-id p15_expected_statuses \
  --argv-redacted-json "$(jq -cn --arg b "${E01_BATCH_ID}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","capability","verify-expected-statuses","--batch-id",$b,"--all-statuses","--strict"]')" \
  --out "${E01_STAGE_DIR}/tests/p15_expected_statuses.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval capability verify-expected-statuses --batch-id "${E01_BATCH_ID}" --all-statuses --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-executor-test \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --command-id p15_pathology \
  --argv-redacted-json "$(jq -cn --arg b "${E01_BATCH_ID}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","pathology","verify","--batch-id",$b,"--require-fixed-selection","--require-agent-provenance"]')" \
  --out "${E01_STAGE_DIR}/tests/p15_pathology.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval pathology verify --batch-id "${E01_BATCH_ID}" --require-fixed-selection --require-agent-provenance
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-executor-test \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --command-id p15_proxy_run \
  --argv-redacted-json "$(jq -cn --arg b "${E01_BATCH_ID}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","proxy","verify-run","--batch-id",$b,"--phase","pathology","--require-a-b-complete","--require-c-all-disagreements"]')" \
  --out "${E01_STAGE_DIR}/tests/p15_proxy_run.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy verify-run --batch-id "${E01_BATCH_ID}" --phase pathology --require-a-b-complete --require-c-all-disagreements
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-executor-test \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --command-id p15_proxy_provenance \
  --argv-redacted-json "$(jq -cn --arg b "${E01_BATCH_ID}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","proxy","audit-provenance","--batch-id",$b,"--phase","pathology","--require-distinct-agent-ids","--reject-human-labels"]')" \
  --out "${E01_STAGE_DIR}/tests/p15_proxy_provenance.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy audit-provenance --batch-id "${E01_BATCH_ID}" --phase pathology --require-distinct-agent-ids --reject-human-labels
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-executor-test \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --command-id p15_accounting \
  --argv-redacted-json "$(jq -cn --arg b "${E01_BATCH_ID}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","ledger","check-accounting","--batch-id",$b,"--stage","P15"]')" \
  --out "${E01_STAGE_DIR}/tests/p15_accounting.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval ledger check-accounting --batch-id "${E01_BATCH_ID}" --stage P15
test -f "${E01_PRIOR_RECEIPT_INDEX}"
E01_EXECUTOR_AGENT_ID=e01_p15_executor
E01_EXECUTOR_OUTCOME=READY_FOR_VALIDATION
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-artifact-index \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" \
  --artifact-spec "input_rehash_manifest|.runtime/e01/${E01_BATCH_ID}/capability_evidence/input_rehash_manifest.lock.json|e01.input_rehash_manifest.v1|INTERNAL|application/json" \
  --artifact-spec "pathology_selection_snapshot|.runtime/e01/${E01_BATCH_ID}/proxy/pathology/case_selection/selection_input_snapshot.lock.json|e01.pathology_selection_snapshot.v1|INTERNAL|application/json" \
  --artifact-spec "p15_items|evaluation/e01/reports/${E01_BATCH_ID}/ledgers/P15_items.jsonl|e01.handler_item_result.v1|INTERNAL|application/x-ndjson" \
  --artifact-spec "p15_metrics|evaluation/e01/reports/${E01_BATCH_ID}/ledgers/P15_metrics.jsonl|e01.metric_result.v1|INTERNAL|application/x-ndjson" \
  --artifact-spec "capability_matrix|evaluation/e01/reports/${E01_BATCH_ID}/capability_matrix.json|e01.capability_matrix.v1|INTERNAL|application/json" \
  --artifact-spec "capability_expected|evaluation/e01/reports/${E01_BATCH_ID}/capability_expected_status_verification.json|e01.expected_status_verification.v1|INTERNAL|application/json" \
  --artifact-spec "decision_reference_validity|evaluation/e01/reports/${E01_BATCH_ID}/decision_reference_validity.json|e01.decision_reference_validity.v1|INTERNAL|application/json" \
  --artifact-spec "pathology_catalog|evaluation/e01/reports/${E01_BATCH_ID}/pathological_failure_catalog.json|e01.pathology_catalog.v1|INTERNAL|application/json" \
  --artifact-spec "pathology_analysis|evaluation/e01/reports/${E01_BATCH_ID}/pathological_failure_analysis.md|null|INTERNAL|text/markdown" \
  --artifact-spec "pathology_proxy|evaluation/e01/reports/${E01_BATCH_ID}/pathology_residual_proxy_reviews.json|e01.pathology_proxy.v1|INTERNAL|application/json" \
  --artifact-spec "repair_residual_capability|evaluation/e01/reports/${E01_BATCH_ID}/agent_proxy_residual_acceptance.json|e01.capability_result.v1|INTERNAL|application/json" \
  --out "${E01_ARTIFACT_INDEX}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-receipt-input \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --executor-agent-id "${E01_EXECUTOR_AGENT_ID}" \
  --executor-outcome "${E01_EXECUTOR_OUTCOME}" \
  --test-result "${E01_STAGE_DIR}/tests/p15_capability_run.json" \
  --test-result "${E01_STAGE_DIR}/tests/p15_expected_statuses.json" \
  --test-result "${E01_STAGE_DIR}/tests/p15_pathology.json" \
  --test-result "${E01_STAGE_DIR}/tests/p15_proxy_run.json" \
  --test-result "${E01_STAGE_DIR}/tests/p15_proxy_provenance.json" \
  --test-result "${E01_STAGE_DIR}/tests/p15_accounting.json" \
  --invariant plan_hashes_unchanged=true --invariant branch_unchanged=true \
  --invariant worktree_unchanged=true --invariant protected_hashes_unchanged=true \
  --invariant stage_scope_respected=true --invariant next_stage_started=false \
  --input-artifact-id input_rehash_manifest --output-artifact-id pathology_selection_snapshot \
  --output-artifact-id p15_items --output-artifact-id p15_metrics \
  --output-artifact-id capability_matrix --output-artifact-id capability_expected \
  --output-artifact-id decision_reference_validity --output-artifact-id pathology_catalog \
  --output-artifact-id pathology_analysis --output-artifact-id pathology_proxy \
  --output-artifact-id repair_residual_capability --next-stage P16 --out "${E01_RECEIPT_INPUT}"
test "$(jq -r '.executor_outcome' "${E01_RECEIPT_INPUT}")" = "READY_FOR_VALIDATION"
test "$(jq -r '.next_stage_suggested' "${E01_RECEIPT_INPUT}")" = "P16"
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

### 12.2 BLOCKED/ABORTED writer 分支

只在preflight通过且attempt durable后使用；可恢复中断保持open并用`RESUME_OPEN`。
canonical detector/probe/dispatch command原子生成`${E01_STAGE_DIR}/block_evidence.json`，
禁止手写。完整关闭命令为：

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
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --executor-agent-id e01_p15_executor \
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
  --stage P15 --batch-id "${E01_BATCH_ID}" --attempt-id "${E01_ATTEMPT_ID}" \
  --artifact-index "${E01_ARTIFACT_INDEX}" --out "${E01_STAGE_HANDOFF}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-receipt \
  --stage P15 --batch-id "${E01_BATCH_ID}" --attempt-id "${E01_ATTEMPT_ID}" \
  --plan "${E01_STAGE_PLAN}" --accepted-head "${E01_ACCEPTED_HEAD}" \
  --receipt-input "${E01_RECEIPT_INPUT}" --handoff "${E01_STAGE_HANDOFF}" \
  --prior-receipt-index "${E01_PRIOR_RECEIPT_INDEX}" --out "${E01_STAGE_RECEIPT}"
```

本分支JSON必须`next_stage_suggested=null`；主控只做对应`PAUSED_*` disposition，
不得运行READY验收或派发P16。attempt前preflight失败时也禁止写本分支receipt。

receipt 所哈希的 artifact 必须列出每个 owner ID 的 actual/expected pair、双证据 hash、P10/P15 non-success 入选数、完整 catalog partition、residual A/B distributions、C resolutions、reviewer/task IDs、`agent_proxy_residual_acceptance.json` 的 typed-unsupported row和所有 output hashes；这些事实不得扩展 sealed receipt invariants。

主控不得裸跑验收命令后直接写acceptance。以下十个literal `command_id`是唯一验收集合；逐条必须由`record-controller-verifier`实际执行，全部exit 0后才能seal并写acceptance：

```bash
export PYTHONDONTWRITEBYTECODE=1
export UV_NO_SYNC=1
: "${E01_ACCEPTED_HEAD:?主控提供P14 accepted HEAD}"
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
E01_STAGE_ID=P15
E01_STAGE_PLAN=plan/E01_15_CAPABILITY_PATHOLOGY_RUN.md
E01_STAGE_RECEIPT=".runtime/e01/${E01_BATCH_ID}/control/stages/P15/${E01_ATTEMPT_ID}/receipt.json"
E01_STAGE_HANDOFF=".runtime/e01/${E01_BATCH_ID}/control/stages/P15/${E01_ATTEMPT_ID}/handoff_manifest.json"
E01_ATTEMPT_IDENTITY=".runtime/e01/${E01_BATCH_ID}/control/stages/P15/${E01_ATTEMPT_ID}/attempt_identity.json"
E01_HEAD_SHA="$(jq -er '.head_sha' "${E01_STAGE_RECEIPT}")"
E01_VALIDATION_DIR=".runtime/e01/${E01_BATCH_ID}/control/controller/validation/P15/${E01_ATTEMPT_ID}"

uv run --frozen --no-sync --project evaluation/e01 e01-eval control begin-controller-validation \
  --batch-id "${E01_BATCH_ID}" --stage P15 --attempt-id "${E01_ATTEMPT_ID}" \
  --receipt "${E01_STAGE_RECEIPT}" --handoff "${E01_STAGE_HANDOFF}" \
  --expected-head "${E01_HEAD_SHA}" --plan "${E01_STAGE_PLAN}" \
  --expect-command p15_receipt_strict \
  --expect-command p15_handoff_rehash \
  --expect-command p15_git_scope \
  --expect-command p15_capability_run \
  --expect-command p15_expected_statuses \
  --expect-command p15_pathology \
  --expect-command p15_proxy_run \
  --expect-command p15_proxy_provenance \
  --expect-command p15_accounting \
  --expect-command p15_stage_journal \
  --out "${E01_VALIDATION_DIR}/validation_intent.json"

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p15_receipt_strict \
  --argv-redacted-json "$(jq -cn --arg r "${E01_STAGE_RECEIPT}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-receipt","--receipt",$r,"--strict"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p15_receipt_strict.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "${E01_STAGE_RECEIPT}" --strict

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p15_handoff_rehash \
  --argv-redacted-json "$(jq -cn --arg r "${E01_STAGE_RECEIPT}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-handoff","--receipt",$r,"--rehash-all"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p15_handoff_rehash.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "${E01_STAGE_RECEIPT}" --rehash-all

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p15_git_scope \
  --argv-redacted-json "$(jq -cn --arg b "${E01_SCOPE_ACCEPTED_HEAD}" --arg h "${E01_HEAD_SHA}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-git-scope","--stage","P15","--accepted-head",$b,"--head",$h]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p15_git_scope.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-git-scope --stage P15 --accepted-head "${E01_SCOPE_ACCEPTED_HEAD}" --head "${E01_HEAD_SHA}"

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p15_capability_run \
  --argv-redacted-json "$(jq -cn --arg b "${E01_BATCH_ID}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","capability","verify-run","--batch-id",$b,"--require-all-registered"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p15_capability_run.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval capability verify-run --batch-id "${E01_BATCH_ID}" --require-all-registered

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p15_expected_statuses \
  --argv-redacted-json "$(jq -cn --arg b "${E01_BATCH_ID}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","capability","verify-expected-statuses","--batch-id",$b,"--all-statuses","--strict"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p15_expected_statuses.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval capability verify-expected-statuses --batch-id "${E01_BATCH_ID}" --all-statuses --strict

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p15_pathology \
  --argv-redacted-json "$(jq -cn --arg b "${E01_BATCH_ID}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","pathology","verify","--batch-id",$b,"--require-fixed-selection","--require-agent-provenance"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p15_pathology.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval pathology verify --batch-id "${E01_BATCH_ID}" --require-fixed-selection --require-agent-provenance

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p15_proxy_run \
  --argv-redacted-json "$(jq -cn --arg b "${E01_BATCH_ID}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","proxy","verify-run","--batch-id",$b,"--phase","pathology","--require-a-b-complete","--require-c-all-disagreements"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p15_proxy_run.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy verify-run --batch-id "${E01_BATCH_ID}" --phase pathology --require-a-b-complete --require-c-all-disagreements

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p15_proxy_provenance \
  --argv-redacted-json "$(jq -cn --arg b "${E01_BATCH_ID}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","proxy","audit-provenance","--batch-id",$b,"--phase","pathology","--require-distinct-agent-ids","--reject-human-labels"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p15_proxy_provenance.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy audit-provenance --batch-id "${E01_BATCH_ID}" --phase pathology --require-distinct-agent-ids --reject-human-labels

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p15_accounting \
  --argv-redacted-json "$(jq -cn --arg b "${E01_BATCH_ID}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","ledger","check-accounting","--batch-id",$b,"--stage","P15"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p15_accounting.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval ledger check-accounting --batch-id "${E01_BATCH_ID}" --stage P15

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p15_stage_journal \
  --argv-redacted-json "$(jq -cn --arg i "${E01_ATTEMPT_IDENTITY}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-stage-journal","--attempt-identity",$i,"--strict","--rehash-all"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p15_stage_journal.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-stage-journal --attempt-identity "${E01_ATTEMPT_IDENTITY}" --strict --rehash-all

uv run --frozen --no-sync --project evaluation/e01 e01-eval control seal-controller-verifier-index \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" \
  --results-dir "${E01_VALIDATION_DIR}/verifier_results" \
  --out "${E01_VALIDATION_DIR}/verifier_index.lock.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-controller-acceptance \
  --validation-intent "${E01_VALIDATION_DIR}/validation_intent.json" \
  --verifier-index "${E01_VALIDATION_DIR}/verifier_index.lock.json" \
  --acceptance-outcome "${E01_ACCEPTANCE_OUTCOME}" \
  --out ".runtime/e01/${E01_BATCH_ID}/control/controller/accepted/P15.json"
```

执行者只能报告`READY_FOR_VALIDATION`或明确阻塞，不能自称PASS。写完receipt后停止；只有sealed verifier index和controller acceptance成功后，主控才可派发P16。
