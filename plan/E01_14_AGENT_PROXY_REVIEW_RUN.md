# P14 执行计划：独立 Agent 代理评审、争议裁决与 LTCR 重算

## 1. 本阶段边界

本计划只供P14专用写入Agent `e01_p14_executor`执行。P13已由主控验收后，主控才可创建并派发本Agent。`e01_p14_executor`只构造净化packet、持久化派发、创建真正独立reviewer Agent、验证返回和写ledger；它本人不得评分、裁决或补字段。写receipt后停止，不得执行P15。

本阶段不调用翻译或自动 MQM API，不修改产品、evaluator、contract、rubric、freeze、目标输出或固定 universe。A/B/C 全部锁定前不得解盲。完成 receipt 后停止，不得开始 P15。

## 2. 必填环境变量与阶段入口

```bash
: "${E01_BATCH_ID:?主控必须提供 E01_BATCH_ID}"
: "${E01_STAGE_ID:?主控必须提供字面量 P14}"
: "${E01_STAGE_PLAN:?主控必须提供repo-relative canonical P14 plan path}"
: "${E01_ATTEMPT_MODE:?NEW, RESUME_OPEN, or NEW_AFTER_DISPOSITION}"
: "${E01_CONTROLLER_DISPOSITION:?canonical path or NONE}"
: "${E01_CONTROLLER_DISPOSITION_SHA256:?sha256 or NONE}"
: "${E01_ACCEPTED_HEAD:?主控必须提供 P13 accepted HEAD}"
: "${E01_BASE_SHA:?主控必须提供本次派发瞬间的 working base HEAD}"
: "${E01_DISPATCH_GENERATION:?主控必须提供六位 dispatch generation}"
: "${E01_PREV_ACCEPTANCE:?主控必须提供 P13 controller acceptance 的精确路径}"
: "${E01_PREV_ACCEPTANCE_SHA256:?主控必须提供 P13 acceptance SHA-256}"
: "${E01_PREV_RECEIPT:?主控必须提供 P13 receipt 的精确路径}"
: "${E01_PREV_RECEIPT_SHA256:?主控必须提供 P13 receipt SHA-256}"
: "${E01_PREV_HANDOFF:?主控必须提供 P13 handoff 的精确路径}"
: "${E01_PREV_HANDOFF_SHA256:?主控必须提供 P13 handoff SHA-256}"
: "${E01_PREV_ATTEMPT_ID:?主控必须提供已接受的 P13 attempt ID}"
: "${E01_ATTEMPT_ID:?主控必须提供本阶段 attempt ID，例如 attempt-001}"

case "${E01_BATCH_ID}" in e01-?*) ;; *) echo "invalid E01_BATCH_ID" >&2; exit 64;; esac
case "${E01_BATCH_ID}" in *[!A-Za-z0-9._-]*|*..*) echo "unsafe E01_BATCH_ID" >&2; exit 64;; esac
test "${E01_STAGE_ID}" = P14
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
test "${E01_STAGE_PLAN}" = "plan/E01_14_AGENT_PROXY_REVIEW_RUN.md"

# 直接前驱只读 preflight 必须先于 attempt identity。失败即停止；此时禁止创建
# P14 attempt、artifact index、handoff 或 receipt。
git cat-file -e "${E01_ACCEPTED_HEAD}^{commit}"
git cat-file -e "${E01_BASE_SHA}^{commit}"
test "$(git rev-parse HEAD)" = "${E01_BASE_SHA}"
git merge-base --is-ancestor "${E01_ACCEPTED_HEAD}" "${E01_BASE_SHA}"
test -f "${E01_STAGE_PLAN}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-accepted-predecessor \
  --acceptance "${E01_PREV_ACCEPTANCE}" --acceptance-sha256 "${E01_PREV_ACCEPTANCE_SHA256}" \
  --receipt "${E01_PREV_RECEIPT}" --receipt-sha256 "${E01_PREV_RECEIPT_SHA256}" \
  --handoff "${E01_PREV_HANDOFF}" --handoff-sha256 "${E01_PREV_HANDOFF_SHA256}" \
  --attempt-id "${E01_PREV_ATTEMPT_ID}" --expected-stage P13 \
  --batch-id "${E01_BATCH_ID}" --accepted-head "${E01_ACCEPTED_HEAD}" --strict
test "$(uv run --frozen --no-sync --project evaluation/e01 e01-eval control accepted-head --acceptance "${E01_PREV_ACCEPTANCE}")" = "${E01_ACCEPTED_HEAD}"

# 双 HEAD/attempt mode 不得互换。NEW 要求 accepted=base=current、attempt-001、
# generation-000001 且 disposition=NONE；NEW_AFTER_DISPOSITION 要求
# base=current=已关闭 receipt.head_sha、accepted 仍为 P13 logical accepted head、连续新
# attempt、generation-000001；RESUME_OPEN 要求 base=current 且是同一 open attempt
# origin 的 descendant、generation 连续、disposition=NONE。init writer 逐项验证这些事实。
E01_STAGE_DIR=".runtime/e01/${E01_BATCH_ID}/control/stages/${E01_STAGE_ID}/${E01_ATTEMPT_ID}"
E01_ATTEMPT_IDENTITY="${E01_STAGE_DIR}/attempt_identity.json"
E01_ARTIFACT_INDEX="${E01_STAGE_DIR}/artifact_index.json"
E01_RECEIPT_INPUT="${E01_STAGE_DIR}/receipt_write_input.json"
E01_PRIOR_RECEIPT_INDEX="${E01_STAGE_DIR}/prior_accepted_receipts.json"
E01_STAGE_HANDOFF="${E01_STAGE_DIR}/handoff_manifest.json"
E01_STAGE_RECEIPT="${E01_STAGE_DIR}/receipt.json"

# preflight 通过后，这是第一条会写本批控制状态的命令。
uv run --frozen --no-sync --project evaluation/e01 e01-eval control init-stage-attempt \
  --batch-id "${E01_BATCH_ID}" --stage P14 --attempt-id "${E01_ATTEMPT_ID}" \
  --mode "${E01_ATTEMPT_MODE}" --dispatch-generation "${E01_DISPATCH_GENERATION}" \
  --accepted-head "${E01_ACCEPTED_HEAD}" --working-base "${E01_BASE_SHA}" \
  --controller-disposition "${E01_CONTROLLER_DISPOSITION}" \
  --controller-disposition-sha256 "${E01_CONTROLLER_DISPOSITION_SHA256}" \
  --plan "${E01_STAGE_PLAN}" \
  --out "${E01_ATTEMPT_IDENTITY}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-stage-journal \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --strict --rehash-all

# attempt identity durable后才允许其余业务读取、写入或mkdir。
E01_EXTERNAL_TMP="$(mktemp -d "${TMPDIR:-/tmp}/e01-P14-XXXXXX")"
E01_EXTERNAL_TMP="$(realpath "${E01_EXTERNAL_TMP}")"
case "${E01_EXTERNAL_TMP}" in "${E01_REPO_ROOT}"|"${E01_REPO_ROOT}/"*) echo "temp root must be outside repo" >&2; exit 64;; esac
export TMPDIR="${E01_EXTERNAL_TMP}"
export UV_CACHE_DIR="${E01_EXTERNAL_TMP}/uv-cache"
mkdir -p "${UV_CACHE_DIR}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt-chain \
  --tip-acceptance "${E01_PREV_ACCEPTANCE}" \
  --tip-acceptance-sha256 "${E01_PREV_ACCEPTANCE_SHA256}" \
  --from P01 --through P13 --rehash-all \
  --out "${E01_PRIOR_RECEIPT_INDEX}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval contracts verify-evaluator-bundle \
  --bundle evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json --rehash-all --expected-handlers 81
```

`init-stage-attempt` 已原子绑定 `DISPATCH_BOUND`。随后 P14 必须用 P02 的
`build-journal-payload` + `append-stage-journal` 依次绑定
`PREDECESSOR_VERIFIED`、每个两波评审里程碑的 `MILESTONE_STARTED/COMPLETED`、
每次 reviewer `REVIEW_SPAWN_INTENT/RESULT`、每个阶段提交的 `HEAD_ADVANCED`
（RESUME 时还要把上次 checkpoint 后的完整连续 commit 列表绑定为
`RECOVERED_HEAD_ADVANCE`），最后绑定 `TERMINAL_PREPARED`。sequence 从同一
attempt journal 的已知最后事件连续递增，payload 位于同一 attempt
`journal/payloads/`；不得扫描 `latest`/mtime/最大序号，不得写 JSONL 或自由文本日志。
最终receipt必须由writer派生并验证
`accepted_head_sha=E01_ACCEPTED_HEAD`、`last_dispatch_base_sha=E01_BASE_SHA`、
`head_sha=current HEAD`与immutable `attempt_origin_sha`；git scope固定比较
`E01_ACCEPTED_HEAD..head_sha`，不能用恢复base截断。

任一检查失败即停止。fresh P14 attempt 在首次派发前不得存在任何 P14 task intent；若同一 attempt 是 crash/resume，已存在的 canonical intent 只能按第6节 attach/recover，不得删除、覆盖或据此创建第二个 Agent。存在不属于冻结 dispatch plan 的 intent 时停止。

`${E01_PRIOR_RECEIPT_INDEX}` 的每个 P01–P13 entry 必须恰含 `stage_id,attempt_id,acceptance_path,acceptance_sha256,receipt_path,receipt_sha256,handoff_manifest_path,handoff_manifest_sha256,accepted_head_sha`；路径与 SHA 逐项来自 controller accepted record，禁止按目录排序或 `latest` 推断。只有主控能创建 `.runtime/e01/${E01_BATCH_ID}/control/controller/accepted/P13.json`；执行者与 reviewer 无权创建、修改或补写 acceptance。

## 2.1 工具与 fork 决策

`tool_strategy` 是 P02 `contracts/tool_strategy.v1.json` 中按 `object_id` 锁定的
对象属性；`stage_action` 才是 P14 动作。P14 必须从 registry/handler row 读取并
逐字引用 object ID，禁止复制对象后重命名，也禁止把“本阶段复用”改写为
`REUSE_UNCHANGED`。stage-action ledger 固定如下：

| 冻结对象 | immutable `tool_strategy` | P14 `stage_action` |
| --- | --- | --- |
| P06 proxy packet/盲化/dispatch/validator/agreement/reporter harness | `NEW_IMPLEMENTATION` | `EXECUTE_FROZEN_IMPLEMENTATION` |
| P04 alignment/LTCR realization 与重算 harness | `NEW_IMPLEMENTATION` | `EXECUTE_FROZEN_IMPLEMENTATION` |
| P03 raster/PyMuPDF 固定依赖对象 | `PINNED_DEPENDENCY` | `CALL_UNCHANGED` |
| P07/P10/P12 冻结 universe、candidate、blind-map 对象 | `READ_ONLY_REFERENCE` | `CONSUME_READ_ONLY` |

每行写 `stage_id=P14,object_id,stage_action,evidence_refs[]`，不得在 action row
复制或覆写 strategy。旧 review、自动评分或功能项目 evaluator 对象保持 P02 的
`DO_NOT_FORK`，P14 不为它们写 action row；reviewer 的 `fork_turns=none` 只表示
协作运行时隔离新 Agent 上下文，不是 fork 代码或工具。不得修改被测产品、目标
PDF、translation tracking 或冻结 evaluator。

## 3. 必须重新哈希的前置输入

P14 从 P13 handoff 取得并重新哈希以下精确输入：

```text
evaluation/e01/contracts/status_contract.v1.json
evaluation/e01/contracts/metric_registry.v1.json
evaluation/e01/contracts/tool_strategy.v1.json
evaluation/e01/contracts/stage_action.v1.json
evaluation/e01/contracts/operand_universe_registry.v1.json
evaluation/e01/contracts/expected_result_predicate_matrix.v1.json
evaluation/e01/schemas/operand_state.schema.json
evaluation/e01/schemas/handler_item_result.schema.json
evaluation/e01/contracts/proxy_review_contract.v1.json
evaluation/e01/contracts/proxy_agreement_contract.v1.json
evaluation/e01/contracts/proxy_dispatch_contract.v1.json
evaluation/e01/contracts/blinding_contract.v1.json
evaluation/e01/schemas/review_packet.schema.json
evaluation/e01/schemas/review_response.schema.json
evaluation/e01/schemas/review_task.schema.json
evaluation/e01/contracts/build/P06/build_manifest.lock.json
evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json
evaluation/e01/frozen/source/positive_seam_universe.lock.jsonl
evaluation/e01/frozen/source/term_occurrence_universe.lock.jsonl
evaluation/e01/frozen/source/page_kind_universe.lock.json
evaluation/e01/frozen/source/drop_cap_keep_universe.lock.json
evaluation/e01/frozen/source/official_editorial_sites.lock.json
evaluation/e01/frozen/target/item_universes.lock.json
evaluation/e01/reports/${E01_BATCH_ID}/ledgers/P12_operand_states.jsonl
evaluation/e01/reports/${E01_BATCH_ID}/ledgers/P12_items.jsonl
evaluation/e01/reports/${E01_BATCH_ID}/ledgers/P12_metrics.jsonl
.runtime/e01/${E01_BATCH_ID}/candidates/alignment/**
.runtime/e01/${E01_BATCH_ID}/candidates/term_variant/**
.runtime/e01/${E01_BATCH_ID}/candidates/mid_unit/**
.runtime/e01/${E01_BATCH_ID}/intake/rasters/**
.runtime/e01/${E01_BATCH_ID}/blind/sealed_blind_map.json
```

P14 不得打开或重哈希 P13 自动 MQM item/metric/result artifacts；它只验证 P13 controller acceptance/receipt chain。P16 稍后从 P13 handoff 逐项定位并重哈希这些 owner artifacts。自动 MQM 内容不得进入任一 A/B/C packet，也不得在 P14 计算自动-vs-Agent 相关或一致性。

P14 不猜 prompt 文件名。它必须从 P06 `build_manifest.lock.json` 逐 family 读取并重哈希 `seam_mqm`、`term_alignment`、`term_variant_raw`、`term_variant_pdf`、`visual_page`、`visible_page_kind`、`visible_drop_cap`、`mid_unit`、`official_editorial` 的 A/B prompt、C prompt、rubric、packet schema 与 response schema refs，并确认这些 refs/hash 也逐项存在于 evaluator bundle。每个 family/role 缺 ref、重复 ref或 hash 不同即停止；运行时不得用 glob 选择“最新”prompt。

## 4. 固定评审族、全集和是否派发

| family ID | 固定 universe | 实际 A/B packet | 不派发但仍记账的项 |
| --- | ---: | ---: | --- |
| `seam_mqm` | 50 seam-arm slots | operand 完整的 slot | source unresolved、整臂不可用、臂存在但页缺失、页存在但预期 target item 缺失、mapping unresolved |
| `term_alignment` | P12 `needs_proxy` alignment count，记为 `M` | 全部 `M` | 0 |
| `term_variant_raw` | alignment C seal后，对新臂全部已锁 raw realizations按strict规则筛出的 mismatch，记为 `R_raw` | 全部可显示 raw span/context 的 mismatch | raw、整臂、预期 item 或 mapping 不可用时仍在新臂 N occurrence账本保留 |
| `term_variant_pdf` | alignment C seal后，对全部已锁 final-PDF realizations按strict规则筛出的 mismatch，记为 `R_pdf` | 全部可显示 PDF span/region 的 mismatch | PDF、整臂、预期 item 或 mapping 不可用时仍在2N occurrence账本保留 |
| `visual_page` | 170 page items | source/target raster 均可用的页 | 整臂不可用、页缺失、页存在但预期 raster item 缺失 |
| `visible_page_kind` | 106 decision-arm items | 可见 source/target page 均可用的项 | 整臂不可用、页缺失、页存在但预期 raster item 缺失 |
| `visible_drop_cap` | 8 keep decision-arm items | 可见 source/target crop 均可用的项 | 整臂不可用、页缺失、页存在但预期 crop item 缺失 |
| `mid_unit` | P12 `needs_proxy` boundary count，记为 `B` | 全部 `B` | 0 |
| `official_editorial` | P07 冻结 `N_official` 个 official sites × 2 arms，即 `2*N_official` site-arm items | source/official evidence 与该匿名 arm 窗口完整的 item | evidence/mapping 不完整 |

`term_variant_raw` 与 `term_variant_pdf` 是两个独立 family、两个 task universe、两套结果和两套 coverage；后者明确测 final PDF。`R_raw/R_pdf` 只是需代理复核的 strict-mismatch 数，不是 terminal compliance 分母，也不是看过代理答案后的抽样：在 immutable alignment ledger形成后，程序分别对固定新臂 N 个 raw occurrence-arm items、两臂 2N 个 final-PDF occurrence-arm items执行 P02 strict normalization，先原子冻结所有 strict match、strict mismatch、unavailable/unknown IDs 与 hash，再只为 mismatch 创建 reviewer packet。terminal compliance 必须将 deterministic strict matches 与 reviewed mismatches重新合回各自完整 eligible occurrence universe；不得用 raw 判断补 final PDF，也不得用 final PDF 命中反推 raw response 遵从。

## 5. Reviewer 角色与盲化

- 所有 A/B/C reviewer 的请求配置逐字冻结为 `model=gpt-5.6-sol`、`reasoning_effort=high`、`fork_turns=none`；P06 build manifest、dispatch plan和实际 `spawn_agent` 调用必须一致。provenance保存requested三值、spawn调用被runtime接受的事件与runtime Agent ID。当前协作runtime未承诺返回actual model/reasoning/fork字段，因此这些actual值统一披露为`NOT_RUNTIME_VERIFIABLE`，不得因字段缺失而把task判invalid或阶段写`BLOCKED_EXTERNAL`；只有runtime原始结果明确拒绝并证明没有创建Agent时，才可按拒绝原因形成外部阻塞，不能证明是否创建则必须走`SPAWN_AMBIGUOUS/ABORTED_PROTOCOL`。禁止临时换模型或降低reasoning effort。输入隔离级别另固定为`INSTRUCTION_AND_PACKET_ONLY`，不能写成工具/OS强制隔离。
- A：每个冻结 shard task 创建一个使用上述配置的独立 Agent；
- B：每个对应 shard task 另创建一个使用上述配置的 Agent，与 A 使用相同 rubric，但不共享上下文或结果；
- C：A/B 对应 family 全部锁定、agreement 计算完毕后，才按 disagreement shards 逐 task 创建使用上述配置的 Agent；只接收实质分歧 packet，不是第三票，不能代替缺失 A/B。

每个 reviewer 只接收一份自足 rubric、response schema 和匿名 packet。A/B 不得看到真实 arm、原文件名、产品路径、model、glossary 状态、历史/新标签、自动 MQM、另一个 reviewer 或 blind map。C 只看匿名 operand 与 A/B 结构化差异，不看真实 arm或自动 MQM。返回若声明访问了仓库其他文件、外部搜索、blind map 或未授权证据，整份 response invalid；唯一一次 schema repair后仍 invalid时，该 task `ordered_item_ids` 中每个 required handler item均为 `item_outcome=REVIEW_FAILED`，不得只丢坏字段或保留半份响应。若整臂 PDF 无法 intake，canonical operand row=`ARM_UNAVAILABLE`；若 arm PDF 存在但冻结页缺失，operand row=`PAGE_MISSING`；若页存在但冻结 universe 中预期 crop、span、窗口或其他页内 target item 缺失，operand row=`EXPECTED_TARGET_ITEM_MISSING`。三者不得互换；对应handler item一律为`NOT_SCORED_OPERAND_STATE`并引用operand path/hash，不得复制这些状态或使用旧的笼统“输出缺失”枚举。

令 `R=.runtime/e01/${E01_BATCH_ID}/proxy/target`；对 `visual_page`、`visible_page_kind`、`visible_drop_cap` 与含图的 `official_editorial` packet，P06 builder 在 `R/packets/{family}/ab/media/{packet_id}/{image_id}.png`（C用 `c_disagreement/media/...`）生成去 metadata、匿名化的 sRGB PNG，shard manifest 锁 canonical path、byte SHA-256、decoded-pixel hash、尺寸与用途。spawn message只给一个匿名packet path和封闭`allowed_crop_paths[]`；reviewer只可用`view_image`打开这些精确crop，禁止shell、web、search、目录枚举和其他文件。validator验证realpath containment、无symlink、hash和路径去泄漏。若所需crop缺失或hash漂移，该task在spawn前停止；不得凭文字猜图。

reviewer不写仓库。只有`e01_p14_executor`能将task provenance、raw response hash与validated JSON写入runtime和ledger。两个reviewer即便使用同一基础模型，也只能称“隔离的Agent代理复核”，不能称独立人类annotator。

## 6. Durable reviewer 派发与重复防护

P06 必须已实现并由 P06 receipt 锁定以下生产命令。P06 是当前 batch 已验收 owner stage；缺任一命令或hash不符时，P14 executor必须写`executor_outcome=ABORTED_PROTOCOL`的关闭receipt并停止，主控据此令当前batch=`PAUSED_PROTOCOL`并向用户报告，不能回退、重开或改写P06。只有用户明确授权全新batch后才能重建owner stage；P14不得临时写派发脚本：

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

每个逻辑program与generation task ID按P06固定公式计算：

```text
LP(x1,...,xn) = concat(uint64_big_endian(byte_length(x_i)) || raw_bytes(x_i))
review_program_id = sha256(LP("proxy-review-program-v1",E01_BATCH_ID,"target",family,packet_manifest_sha256))
reviewer_role = lower(role), role in A|B|C
generation = g0001 | g0002
review_task_id = sha256(LP("proxy-review-task-v2",review_program_id,reviewer_role,shard_id,generation))
task_name = e01_target_{family}_{shard_id}_{reviewer_role}_{generation}_{review_task_id前12位}
```

`shard_id`逐字匹配`s[0-9]{4}`，reviewer_role只为`a|b|c`，generation从
`g0001`开始且本批`max_generation=g0002`，绝无g0003；task_name整体匹配
`[a-z0-9_]+`。跨generation的packet/prompt/rubric/schema/reviewer-config hash必须不变。
派发顺序严格为：

每个 dispatch plan 的 root keys 必须恰为 `schema_version,batch_id,phase,family,role,reviewer_role,packet_manifest_path,packet_manifest_sha256,prompt_sha256,rubric_sha256,response_schema_sha256,runtime,max_generation,tasks,dispatch_plan_sha256`。`runtime` 必须恰为 `model=gpt-5.6-sol,reasoning_effort=high,fork_turns=none,isolation_level=INSTRUCTION_AND_PACKET_ONLY`，`max_generation=g0002`。每个 `tasks[]` g0001 entry 必须恰含 `review_program_id,reviewer_role,generation,review_task_id,task_name,shard_id,ordered_item_ids,prior_generation_terminal_ref,prior_generation_terminal_sha256,packet_sha256,prompt_sha256,rubric_sha256,response_schema_sha256,spawn_message_exact,spawn_message_sha256,repair_message_template_exact,repair_message_template_sha256,packet_path,packet_file_sha256,allowed_crop_paths,allowed_crop_hashes,isolation_level`；两个prior字段为null。g0002只由`next-generation`从g0001 terminal派生，不能覆写dispatch plan。repair实例hash只写repair intent/delivery。缺键、多键、hash不符、越界路径或runtime漂移均停止。

1. 对每个 family×role 运行 `dispatch-plan`，从固定 universe 生成不可变 task list、packet/prompt/schema hash 和 shell-safe `task_name`；
2. 对 task 执行 `dispatch-intent`，以独占写持久化 intent；
3. intent成功后，`e01_p14_executor`才按dispatch task精确调用`spawn_agent({task_name, message: spawn_message_exact, fork_turns:"none", model:"gpt-5.6-sol", reasoning_effort:"high"})`；不得添加`tools_allowed`、content blocks或其他未支持字段；message只授权对`allowed_crop_paths`使用`view_image`；
4. 立即执行 `attach-agent` 保存 runtime agent ID；
5. Agent 返回后执行 `ingest-response`，校验 task、packet、prompt、schema 和 response hash；
6. family×role 全部 terminal 后执行 `seal-role`，seal 后禁止增删或重派。

`review_task_id` 绑定固定 program×role×shard；每次实际 spawn 另写 P02
`review_task_generation.v1`，generation 从 `g0001` 连续。每个 generation 必须是
`intent -> 恰一次真实 spawn 调用 -> terminal spawn result`，并把 intent/result
分别写入 stage journal 的 `REVIEW_SPAWN_INTENT/REVIEW_SPAWN_RESULT`。真实调用结果
只允许以下三态：

- 返回明确 accepted 且恰有一个 runtime Agent ID：`SPAWN_ACCEPTED`，立即
  `attach-agent`，随后只可 `RESPONSE_PENDING -> RESPONSE_RECEIVED ->
  RESPONSE_VALIDATED|RESPONSE_SCHEMA_REJECTED|RESPONSE_TASK_FAILED`；
- runtime 返回结构化明确拒绝并以原调用结果 hash 证明未创建 Agent：
  `SPAWN_REJECTED_CONFIRMED_NO_AGENT`，同时保存 P02 封闭 `rejection_code`。只有
  先以`record-spawn-result`写generation terminal，再按code关闭本attempt：
  `CAPACITY_UNAVAILABLE|TOOL_UNAVAILABLE|OTHER_CONFIRMED_REJECTION -> BLOCKED_EXTERNAL`，
  `PERMISSION_DENIED -> BLOCKED_PERMISSION`，`INVALID_REQUEST -> ABORTED_PROTOCOL`，
  receipt next=null。只有主控写disposition并以`NEW_AFTER_DISPOSITION`打开新attempt
  后，才能由`next-generation`引用前代terminal派生g0002；不得在同attempt偷跑；
- timeout、异常、响应缺字段/不可解析、或任何不能证明“创建/未创建”的返回：
  `SPAWN_AMBIGUOUS`。先把原调用结果与 canonical runtime snapshot hash持久化，
  当前 reviewer task 和 P14 立即 `ABORTED_PROTOCOL`关闭；不得 respawn、seal role、
  猜作明确拒绝或把另一 Agent attach 到该 generation。

已 accepted 且 `RESPONSE_PENDING` 只能等待/attach/recover同一 Agent；不能消耗新
generation。所有 generation（包括拒绝/失败）都留在 terminal ledger，metric 只
消费唯一 `RESPONSE_VALIDATED` generation。g0001的`RESPONSE_SCHEMA_REJECTED`或
`RESPONSE_TASK_FAILED`也只可在cap内派生g0002；g0002仍失败则required item=
`REVIEW_FAILED`，绝无g0003。

示例生产命令使用已验证环境变量，不使用未解析占位符。每次调用前必须验证 `E01_REVIEW_FAMILY` 属于第4节封闭 family、`E01_REVIEW_ROLE` 属于 `A|B|C`，且三个路径 realpath 位于本批 proxy runtime：

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy dispatch-plan \
  --batch-id "${E01_BATCH_ID}" --phase target \
  --family "${E01_REVIEW_FAMILY}" --role "${E01_REVIEW_ROLE}" \
  --packets "${E01_REVIEW_PACKET_MANIFEST}" --out "${E01_REVIEW_DISPATCH_PLAN}"

uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy dispatch-intent \
  --batch-id "${E01_BATCH_ID}" --review-task-id "${E01_REVIEW_TASK_ID}"

# executor精确调用一次spawn并把脱敏完整result原子保存到已验证的E01_REVIEW_SPAWN_RESULT_FILE。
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
  --batch-id "${E01_BATCH_ID}" --review-task-id "${E01_REVIEW_TASK_ID}" \
  --runtime-agent-id "${E01_REVIEW_AGENT_ID}"

uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy ingest-response \
  --batch-id "${E01_BATCH_ID}" --review-task-id "${E01_REVIEW_TASK_ID}" \
  --raw-response "${E01_REVIEW_RESPONSE_FILE}"
```

`E01_REVIEW_TASK_ID`、`E01_REVIEW_AGENT_ID`、`E01_REVIEW_RESPONSE_FILE` 每次调用前都必须 `test -n`。canonical 根 `R=.runtime/e01/${E01_BATCH_ID}/proxy/target`；A/B manifest=`R/packets/${E01_REVIEW_FAMILY}/ab/packet_manifest.lock.json`，C disagreements=`R/packets/${E01_REVIEW_FAMILY}/c_disagreement/disagreements.lock.json`，C manifest=`R/packets/${E01_REVIEW_FAMILY}/c_disagreement/packet_manifest.lock.json`，dispatch=`R/dispatch_plans/${E01_REVIEW_FAMILY}/${E01_REVIEW_ROLE}.lock.json`。禁止非 `.lock.json` dispatch、`latest`、第二份 disagreement 树或调用者自选名称。

每个 task 的 canonical durable artifacts 只能是：dispatch intent=`R/intents/{task}.dispatch.json`；generation terminal=`R/review_generations/{review_program_id}/{reviewer_role}/{shard_id}/{generation}.lock.json`；repair payload intent=`R/intents/{task}.repair-001.json`；repair delivery intent/result=`R/intents/{task}.repair-001.{d0001|d0002}.delivery.json|result.json`；Agent link=`R/agent_links/{task}.dispatch.json|repair-001.{delivery_generation}.json`；recovery snapshot=`R/runtime_snapshots/{task}.dispatch.recovery.lock.json|repair-001.{delivery_generation}.recovery.lock.json`；raw/validation=`R/raw/{task}.base.response.json|repair-001.response.json`与对应`validated/`文件；terminal=`R/task_terminals/{task}.lock.json`；role seal=`R/role_seals/{family}.{role}.lock.json`。所有输入 path 必须realpath containment/hash校验；命令不得接受自选journal root。

恢复时先运行：

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy recover-task \
  --batch-id "${E01_BATCH_ID}" --review-task-id "${E01_REVIEW_TASK_ID}" \
  --runtime-agent-id "${E01_REVIEW_AGENT_ID}"

uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy recover-task \
  --batch-id "${E01_BATCH_ID}" --review-task-id "${E01_REVIEW_TASK_ID}" \
  --runtime-agent-snapshot "${E01_REVIEW_AGENT_SNAPSHOT}"
```

intent 已存在但未 attach 时，执行者先用协作运行时按冻结 `task_name` 列出 live/completed Agent，并把完整、时间戳化 snapshot exclusive-create到 `R/runtime_snapshots/{task}.dispatch.recovery.lock.json`。恰有一个匹配 Agent 时把该 ID 交给第一条`recover-task`并锁`SPAWN_ACCEPTED`；找不到或找到多个时，把该canonical snapshot交给第二条`recover-task`，由命令锁`SPAWN_AMBIGUOUS`与snapshot hash并使P14=`ABORTED_PROTOCOL`。不得使用repo外临时snapshot、respawn、删除intent或用新reviewer覆盖。不存在intent时才可首次派发。固定task ID、独占intent、唯一agent ID与sealed role共同阻止重复评审。

这里“找不到”不是 confirmed rejection：intent 后的零匹配 snapshot 仍不能证明
spawn 没发生，因此必须映射 `SPAWN_AMBIGUOUS -> ABORTED_PROTOCOL`；只有原始
spawn tool result 本身给出明确 rejection 且证明 no-agent，才可写
`SPAWN_REJECTED_CONFIRMED_NO_AGENT`。多匹配同理为 ambiguity。恢复不得再次调用
spawn；唯一匹配只恢复已存在 generation。

## 7. 各 family rubric 与主结果

### 7.1 Seam MQM

A/B 分别按 P05 `custom_gpt4o_seam_mqm_v1` 的同一封闭合同输出 accuracy 和 fluency error list。允许 category 只有 `accuracy/addition,accuracy/omission,accuracy/mistranslation,accuracy/untranslated,fluency/grammar,fluency/punctuation,fluency/spelling,fluency/typography_or_encoding,fluency/unintelligible,non_translation`；severity 只有 `major|minor|neutral`。权重固定为 `non_translation=25`、其他 `major=5`、`minor+fluency/punctuation=0.1`、其他 `minor=1`、`neutral=0`；`non_translation` 不再乘 major，`NO_ERROR` 是顶层 verdict而非 category。每个 reviewer 的 point score 独立计算；只有 A/B 均有效时，主 proxy point score 为：

```text
proxy_point_score = (score_A + score_B) / 2
```

arm/document/direction macro 从 point 主分逐级聚合，不能把同文档多个 point 当独立文档。C consensus error list与score单列，不替换 A/B 均值。任一必需 A/B response 无效使对应 metric `FAILED/REVIEW_FAILED`，C 不能补齐。

### 7.2 Term alignment

A/B reviewer verdict 只允许 P06 冻结的 `SPAN`、`OMITTED`、`MULTIPLE_PLAUSIBLE`、`NOT_ASSESSABLE`；`SPAN` 必须携带唯一 target code-point span。`ARM_UNAVAILABLE`、`PAGE_MISSING`、`EXPECTED_TARGET_ITEM_MISSING`、`SOURCE_POINT_UNRESOLVED`、`EXTRACTION_FAILED` 等是 P02 operand states，不得伪装成 reviewer verdict或handler item outcome。alignment packet 不含 prescribed target。span 或 verdict 不同即实质分歧，送 C；C 可把 adjudication outcome 留为 unresolved，但不能新增 reviewer verdict。

### 7.3 Raw 与 final-PDF term variant compliance

只在对应 alignment ledger hash 锁定后构造。packet 才可显示 prescribed target、已锁定 target span、对应 raw context 或 final-PDF region，以及 strict mismatch。A/B reviewer verdict 只允许 `ACCEPTABLE`、`NOT_ACCEPTABLE`、`NOT_ASSESSABLE`，不能改 alignment span。`term_variant_raw` 与 `term_variant_pdf` 分开聚合、分开报告 coverage。

### 7.4 Full-page visual

固定 170 页全集。A/B 对冻结的 10 类缺陷逐项给 `none/minor/major/critical/not_assessable`、归一化区域和可见证据：`untranslated_residual,fragment_cluster,text_image_overlap,text_text_collision,body_or_title_overflow,abnormal_whitespace,broken_glyph,visible_omission,visible_duplication,reading_or_column_discontinuity`。不得只评异常页。10 类只作为 `subtype_id`，不得再作 stratum。deterministic detector 不展示给 reviewer，也不能被 Agent 覆盖。

### 7.5 Page-kind 与 drop-cap

- page-kind：53 decisions × 2 arms = 106 items，按 11 类固定可观察断言评 `PRESERVED|NOT_PRESERVED|NOT_ASSESSABLE`；这是可见页面角色保持，不是正式 HITL delivery/priority。
- drop-cap：historical 与 new **各恰有4个** `keep-zh` decisions，共8个 arm operands，使用同一 `PRESERVED|NOT_PRESERVED|NOT_ASSESSABLE` verdict，评放大首字可见且首词无丢字/重复；每个 arm 的 `keep-en` 与 `flatten` universe 都恰为0，不创建假 packet。

11 类断言逐字如下，reviewer 不得自行发明“保持”标准：

| page label | `PRESERVED` 所需可见条件 |
| --- | --- |
| `front_cover` | masthead/刊名与主视觉占主导，未被正文流替代 |
| `toc` | 多条内容项及页码/引导关系仍可辨，未扁平化 |
| `article_opener` | 标题、导语/署名、开篇正文或主图层级清楚 |
| `article_body` | 主体段落/栏仍是连续阅读流 |
| `editorial` | 编辑导言的标题/署名/正文关系可辨 |
| `section_divider` | 分区标题保持主要层级，未成为普通正文页 |
| `masthead` | 出版信息/编辑人员/版权列表分组可辨 |
| `infographic` | 图形、数据标签、说明对应关系可辨 |
| `photo_spread` | 图片主导关系及必要 caption/credit 保留 |
| `sidebar_heavy` | 主文与 box/rail/sidebar 边界层级可分 |
| `advertisement` | 品牌/产品/活动主视觉占主导，未被当成文章正文 |

### 7.6 Mid-unit boundary

A/B 对 P12 全部 `needs_proxy` page/column boundary 评 `MID_UNIT|CLEAN|NOT_ASSESSABLE`。固定 boundary universe 和分母不可变；Agent 无权增删 boundary。

### 7.7 Official editorial diagnostic

只评 P07 冻结且 source evidence 成立的点，使用 `ACCEPTABLE|NOT_ACCEPTABLE|DIFFERENT_NOT_WORSE|NOT_ASSESSABLE` verdict 比较系统输出与官方编辑版在单元中断、术语和可见妥协上的现象。不得给 BLEU、句级 reference 分或把编辑改写当逐句 gold。

## 8. Schema repair、A/B 分布与 C 结果

同一 Agent 的首次 response schema invalid 时，执行者必须先调用 P06 冻结的 durable 命令：

```text
e01-eval proxy repair-intent --batch-id ID --review-task-id TASK_ID --invalid-response-sha256 SHA --validation-errors-sha256 SHA
```

该命令从canonical dispatch task、base raw/validation和agent link构造确定性payload，
复用相同packet/crop/schema并锁`repair_payload_sha256,repair_message_instance_sha256,
repair_request_id`；它同时exclusive-create payload intent与首个
`repair_delivery_generation=d0001` delivery intent。只有delivery intent durable后，
执行者才向同一Agent精确调用一次
`collaboration.followup_task({target: runtime_agent_id,message: repair_message_instance_exact})`。
调用后先原子保存脱敏完整result，再以`record-repair-followup-result`写三态：

- 明确accepted=`REPAIR_FOLLOWUP_ACCEPTED`，立即以同一Agent ID和同一delivery
  generation执行`attach-repair`；pending只wait/recover，禁止再投递；
- runtime明确证明既未排队也未投递=
  `REPAIR_FOLLOWUP_REJECTED_CONFIRMED_NO_DELIVERY`，保存封闭rejection code/result
  hash，按spawn相同映射关闭当前receipt；仅主控disposition后的
  `NEW_AFTER_DISPOSITION`可由`next-repair-delivery`从d0001派生d0002；
- timeout、异常、不可解析、零/多匹配或不能证明是否投递=
  `REPAIR_FOLLOWUP_AMBIGUOUS`，P14立即`ABORTED_PROTOCOL`且永久禁止再次follow-up。

delivery仅`d0001|d0002`，target/message/payload hashes必须相同，绝无d0003。
recovery snapshot路径含delivery generation；唯一同Agent repair turn才recover为accepted，
否则ambiguous。repair response仍invalid/Agent failed时，本reviewer generation终止为
`RESPONSE_SCHEMA_REJECTED|RESPONSE_TASK_FAILED`；若尚未耗尽g0002可派生下一reviewer
generation，否则handler item=`REVIEW_FAILED`。禁止repair-002、新Agent或部分发布。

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
  --raw-response ".runtime/e01/${E01_BATCH_ID}/proxy/target/raw/${E01_REVIEW_TASK_ID}.repair-001.response.json"
```

对每个 family `f` 和 reviewer `r∈{A,B}`，先保存 response-level accounting：

```text
review_expected_f = valid_response_f_r + review_failed_f_r
```

分布分母按 family 固定，不能套用会对多标签结果重复计数的通式：

```text
seam_mqm:
  valid_response = no_error_items + items_with_one_or_more_errors + valid_not_assessable
  error_category_distribution(c) = error_count(c) / total_error_count
  severity_distribution(s) = error_count(s) / total_error_count
  score_distribution 以 item score 为单位

term_alignment, term_variant_raw, term_variant_pdf,
visible_page_kind, visible_drop_cap, mid_unit:
  valid_response = sum(closed_single_label_count)
  label_distribution(c) = label_count(c) / valid_response

visual_page:
  10 * valid_page_responses = sum(dimension_severity_cell_count)
  severity_distribution(s) = cell_count(s) / (10 * valid_page_responses)
  page-level major_or_critical rate 另按 valid_page_responses 计算

official_editorial:
  task accounting按 valid_response；现象类别分母按P06冻结的单值/多值schema分别计算，
  禁止把多值 phenomenon count 当成 task count
```

A 与 B 的 category/severity/score 分布必须分别报告，不得先合并。实质分歧数：

```text
disagreements_f
  = c_adopt_A_f
  + c_adopt_B_f
  + c_new_resolution_f
  + c_unresolved_f
  + c_failed_f
```

C-adjudicated 结果另建视图：A/B 一致项保留共同结果；分歧项使用 C 的 `adopt_A|adopt_B|new_resolution`；`unresolved|c_failed` 保持 unknown；A/B 任一缺失也保持 review_failed。该视图不能覆盖 A/B 原始分布或 MQM A/B 均值。

P14产生的pathology候选`reason_codes[]`只允许P06封闭枚举的子集：valid A/B实质分歧=`review_disagreement`；合法`NOT_ASSESSABLE`或operand/mapping unknown=`operand_unknown`；task response/repair最终失败=`hard_failure`；模型或协作服务不可用=`external_block`；重复派发、hash、intent/attach/recovery或role-seal违规=`protocol_failure`。P14不得自行写`metric_extreme_low/high`、`expected_non_success`或`unexpected_non_success`；这些由相应deterministic selector或capability/P15拥有。quality gate发生在catalog seal之后，完全不属于本metric taxonomy。这里不是drop-cap的`decision_branch` stratum。

P06 冻结的 pre-adjudication agreement 必须在创建 C 前计算并锁 hash：MQM presence/span F1、category κ、severity weighted κ；alignment raw agreement/κ/unique-span agreement；term/page/drop-cap raw agreement/κ；visual weighted κ/defect F1；mid-unit confusion matrix/κ。类别不平衡时 raw agreement 与 κ 并列。

每个 registry stratum 的 κ 必须先把该 stratum 全部共同可评 item 汇成一张 pooled A×B confusion matrix，再从这张矩阵计算 `p_o`、`p_e` 和 κ。direction/overall 不得对各 document κ 作 macro 平均；page-label row 也只能汇总属于该 label 的 item。多标签页在每个所属 page-label row各出现一次，但在 document/direction/overall只按原 page item出现一次，不能因标签展开重复加权。document κ 可单列，但不能参与上级 κ 聚合。`NOT_ASSESSABLE` coverage 与 reviewer failure 独立报告，不用删除失败 item后重定义固定全集。

## 9. LTCR 重算

P12 deterministic 唯一 alignment 与 P14 proxy alignment 按 occurrence ID 合并，禁止改 source occurrence universe。P14 必须产生三个独立 realization ledger：

1. `alignment_A`：deterministic rows + A 的有效代理结果；
2. `alignment_B`：deterministic rows + B 的有效代理结果；
3. `alignment_C_adjudicated`：deterministic rows + A/B 一致结果 + C 解决的分歧；未解决项保持 unknown。

对每个 ledger 都从头重算：

- cross-page primary：alignment C seal后，`recompute-ltcr`必须先从 P07 occurrence
  universe与immutable C-adjudicated alignment ledger原子生成并锁
  `.runtime/e01/${E01_BATCH_ID}/proxy/target/final/term_alignment/reliable_cross_page_pairs.lock.jsonl`。
  每行只允许同一document×term、不同source page、两端均有可靠final-PDF realization
  的pair；pair ID、两端occurrence ID、source page IDs、equal/unequal与两个输入hash
  一经锁定不可改。primary只能消费该lock，不得在聚合时重做笛卡尔组合；
- document-wide secondary：才对同一 `document_id×term_id` 的冻结可靠 occurrences
  取全部无序 pairs，分母为 `C(k,2)`；
- cross-page primary 分母是该lock的冻结 reliable cross-page pair count，不是动态 `C(k,2)`；
  document-wide secondary 的 `k<2` 才是 `NOT_APPLICABLE/NO_DENOMINATOR`；
- 另以固定potential cross-page pair accounting保存因任一端unresolved而unknown的pair，
  用于 lower/upper bound 与 alignment coverage；unknown不混入reliable denominator，
  也不能被静默删除以美化coverage。

`ltcr.cross_page_agent_proxy` 的唯一主值来自 `alignment_C_adjudicated`：按冻结
reliable cross-page pair IDs一次性求 `equal_pairs/frozen_reliable_pairs` 的 pair-micro；
potential pair中任一端unknown只进入独立unknown accounting与bounds。A、B realization
的各自 LTCR 与差异只作 secondary
sensitivity，禁止取二者算术均值作为 terminal。final-PDF realization 用于 LTCR；
raw variant compliance 不得替代 final-PDF realization。P14 不复用 P12 旧数字后
改标签，必须保存 source pair-universe hash、C-adjudicated occurrence ledger和按
冻结 pair ID输出的 pair ledger。

## 10. 每 family accounting

对每个 family `f`：

```text
fixed_universe_f = upstream_not_reviewable_f + review_expected_f
review_expected_f = A_valid_f + A_failed_f
review_expected_f = B_valid_f + B_failed_f
disagreements_f = C_valid_f + C_unresolved_f + C_failed_f
agreed_f + disagreements_f = items_with_valid_A_and_B_f
```

另必须满足：

```text
50 seam slots = upstream_not_reviewable + seam_review_expected
M alignment candidates = alignment_review_expected
R_raw raw candidates = raw_not_reviewable + raw_review_expected
R_pdf PDF candidates = pdf_not_reviewable + pdf_review_expected
170 pages = page_not_reviewable + visual_review_expected
106 page-kind items = page_kind_not_reviewable + page_kind_review_expected
historical: 4 drop-cap keep-zh items = drop_cap_not_reviewable_historical + drop_cap_review_expected_historical
new: 4 drop-cap keep-zh items = drop_cap_not_reviewable_new + drop_cap_review_expected_new
batch total: 8 = historical 4 + new 4
historical/new keep-en membership = 0; historical/new flatten membership = 0
B mid-unit candidates = mid_unit_review_expected
2*N_official official site-arm items = official_not_reviewable + official_review_expected
```

每族保存 A/B distributions、pre-adjudication agreement、C resolution distribution、unresolved rate、review failure rate。任何等式不成立，P14 不能写 `READY_FOR_VALIDATION`。

### 10.1 P14 独占的 20 个 terminal metric IDs

P14 只能写下表 20 个 registry owner IDs；每项都必须按允许 arms/subtypes/strata 展开全部合法 row keys。family review 产物不是完成条件，只有这些 terminal rows 与固定分母全部闭合才算完成。

| family | exact metric IDs | arms / subtype | strata | 完整分母与合并规则 |
| --- | --- | --- | --- | --- |
| `seam_mqm` | `mqm.agent_proxy_accuracy`; `mqm.agent_proxy_fluency`; `agreement.mqm_agent_proxy` | `historical,new` / `all` | `document,direction,overall` | 50 seam-arm slots保持原始全集；分数只聚合共同有效 A/B，unknown/coverage 不缩掉 |
| `term_alignment` | `ltcr.cross_page_agent_proxy`; `alignment.agent_proxy_agreement` | `historical,new` / `all` | `document,direction,overall` | P07/P12 固定 occurrence、cross-page pairs 与 `M` proxy candidates；deterministic 与 A/B/C realization 按 occurrence ID 合并后重算 |
| `term_variant_raw` | `glossary.raw_variant_compliance` | `new` / `all` | `document,direction,overall` | 新臂固定 N occurrence items；strict matches + `R_raw` reviewed mismatches + unavailable/unknown 完整闭合 |
| `term_variant_pdf` | `glossary.final_pdf_variant_compliance` | `historical,new` / `all` | `document,direction,overall` | 两臂固定 2N occurrence-arm items；strict matches + `R_pdf` reviewed mismatches + unavailable/unknown 完整闭合 |
| `term_variant_raw` + `term_variant_pdf` | `agreement.term_compliance_agent_proxy` | `historical,new` / `all` | `document,direction,overall` | 按 P04 formula：historical 只用 final-PDF family；new 将 raw/PDF 两个独立 family 的共同有效 A/B `ACCEPTABLE|NOT_ACCEPTABLE` verdict池合并计算 pooled nominal kappa；各 family kappa/confusion matrix与 NOT_ASSESSABLE coverage单列 |
| `mid_unit` | `layout.mid_unit_column_break_rate`; `layout.mid_unit_page_break_rate` | `historical,new` / `all` | `document,direction,overall` | P10/P12冻结的full column-transition与146 page-boundary-arm universes；逐boundary严格按P04优先级合并：deterministic label优先，A/B一致取共同label，分歧取C已解决label，未解决为unknown，required review failure传播FAILED；禁止A/B数值平均 |
| `visual_page` | `defects.final_agent_proxy_census`; `agreement.visual_agent_proxy` | `historical,new` / `defect_taxonomy_10` | `document,direction,overall,page_label` | 170 page items × 冻结 defect dimensions；valid A/B cells、unknown、page/raster unavailable 全部保留 |
| `visible_page_kind` | `decision.visible_page_kind_preservation`; `agreement.page_kind_agent_proxy` | `historical,new` / `page_kind_11` | `document,direction,overall` | 106 decision-arm items完整闭合 |
| `visible_drop_cap` | `decision.visible_drop_cap_preservation`; `decision.drop_cap_keep_zh_branch`; `decision.drop_cap_keep_en_branch`; `decision.drop_cap_flatten_branch`; `agreement.drop_cap_agent_proxy` | `historical,new` / `all` | `document,direction,overall,decision_branch` | 8 keep-zh decision-arm items；keep-en 与 flatten 固定为零-case branch并逐合法 row写 typed status |
| `official_editorial` | `diagnostic.official_editorial_comparison` | `historical,new` / `all` | `document,direction,overall` | `2*N_official` 个冻结 official site-arm items；不完整 item 保留 unknown，不缩分母 |

P14 发现任何其他 `metric_id`、缺少上述合法 key、错误 arm（尤其给 raw variant 增加 historical）或把 `R_raw/R_pdf` 当正式分母，均为 protocol failure。

### 10.2 P14 terminal metric status

P14 按 registry 展开 `metric_id × arm_id × subtype_id × stratum_type × stratum_value`，两臂和 strata 分开写 row。required item 的 A/B 无效或所需 C 失败时，失败传播必须严格按冻结 item membership：只把包含该 item 的 `document`、对应 `direction`、`overall`，以及 visual metric 中该 item 每个所属的 `page_label` row 标为 `FAILED/REVIEW_FAILED`。不含该 item 的其他 document、另一 direction 和其他 page-label row 继续独立成功。受影响 row 仍保留所有已得到的局部分数、valid/failed/unknown counts、coverage 与 evidence，但必须 `publishable=false`，且 partial value 只能作 debug secondary，不能作为 terminal 可发布值。

每个 affected row 依次应用：

1. 该 row 的冻结 item membership 为零，例如 historical/new 各自的 keep-en 与 flatten：`NOT_APPLICABLE/NO_CASE`；零-case 判定先于 arm availability，空 branch 即使该 arm PDF 不可用也仍是 `NO_CASE`；
2. 非空 row 的冻结 item membership 中至少一个必需 A/B 失败，或实质分歧所需 C 失败：`FAILED/REVIEW_FAILED`；
3. 非空 row 的 whole-arm target 不可用（operand state=`ARM_UNAVAILABLE`）：`NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE`；
4. 非空 row 的 operand 全部无法可靠映射：`NOT_EVALUABLE/OPERAND_MAPPING_UNRESOLVED`；
5. 公式分母不足：`NOT_APPLICABLE/NO_DENOMINATOR`；
6. 否则为 `SUCCESS/NONE`。无论成功或非成功，`measurement_method` 与 `claim_scope` 都必须从 P02 已哈希锁定的 registry 对应 ID 逐字复制，禁止按结果类型临时推断。为消除实现选择，P14 的封闭映射是：
   - `DETERMINISTIC/DIAGNOSTIC`：`agreement.mqm_agent_proxy`、`alignment.agent_proxy_agreement`、`agreement.term_compliance_agent_proxy`、`agreement.visual_agent_proxy`、`agreement.page_kind_agent_proxy`、`agreement.drop_cap_agent_proxy`；
   - `AGENT_PROXY/UPSTREAM_ABSOLUTE`：`mqm.agent_proxy_accuracy`、`mqm.agent_proxy_fluency`、`ltcr.cross_page_agent_proxy`、`glossary.raw_variant_compliance`、`glossary.final_pdf_variant_compliance`、`layout.mid_unit_column_break_rate`、`layout.mid_unit_page_break_rate`、`defects.final_agent_proxy_census`；
   - `AGENT_PROXY/DIAGNOSTIC`：`decision.visible_page_kind_preservation`、`decision.visible_drop_cap_preservation`、`decision.drop_cap_keep_zh_branch`、`decision.drop_cap_keep_en_branch`、`decision.drop_cap_flatten_branch`、`diagnostic.official_editorial_comparison`。
   任何 ID 缺失、重复出现在两组或使用另一 pair 都是 protocol failure。

`PAGE_MISSING` 与 `EXPECTED_TARGET_ITEM_MISSING` operand仍留在固定 universe与coverage，不能升级成 whole-arm unavailable；对应handler item=`NOT_SCORED_OPERAND_STATE`。只要 handler/reviewer协议完成，row可为 SUCCESS并把缺失写入unknown/coverage secondary。发现 major/critical defect、术语 mismatch、低 MQM 或较差 LTCR 只影响 `quality_outcome`，不能把成功评审改成 evaluator `FAILED`。

## 11. 解盲与 P16 join-ready 限制

全部 family 的 A/B role seal、agreement hash、C task terminal 与 C seal 完成后，才运行 harness 解盲。主控不得持有或读取 blind map。解盲后 P14 只生成逐 arm 绝对 proxy metric 和 join-ready keyed evidence。

P14 严禁创建或终结以下 P16-owned rows：

```text
comparison.historical_vs_new_upstream_descriptive
agreement.automated_gpt4o_vs_agent_proxy
diagnostic.upstream_configuration_comparability
```

也不得在 P14 报告 correlation、paired delta 或自动 judge-vs-Agent 比较。全部proxy
结果seal并合法解盲后，P14 finalizer必须按 P02/P06 arm-neutral合同交付：25个唯一
`arm_neutral_seam_pair_key`，每个恰对应 historical/new 两个
`arm_seam_operand_key`，共50个operand。`P14_items.jsonl` 对每个operand交付neutral
pair key、arm-specific operand key、解盲arm、A/B均值accuracy/fluency、C
sensitivity、eligibility、evidence hash与join-contract hash。neutral key输入只能是
canonical source seam ID，严禁含arm、输出名、匿名ID或target text。不得交付或读取
automated匿名ID、创建两namespace crosswalk；P16只按 neutral pair key+显式arm连接。

## 12. 执行命令

必须分两波，不能先构造 variant packet：

1. 第一波只派发 `term_alignment`；A/B seal、pre-agreement、disagreement-only C 与 C seal 后，C seal artifact 同时锁定 immutable adjudicated alignment ledger hash；
2. 第二次调用 dependency-aware builder，它只能在该 hash 存在后物化 `term_variant_raw` 与 `term_variant_pdf`；再派发其余八个 family；
3. `agreement` 与 `build-adjudication` 第二次调用按 family append-only/idempotent，不能改第一波 alignment agreement/C结果；
4. 所有 family seal 完成后才 finalize、解盲和重算 LTCR。

```bash
# 第一波只物化 alignment packet。
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy build --batch-id "${E01_BATCH_ID}" --family term_alignment --frozen-only
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy verify-packets --batch-id "${E01_BATCH_ID}" --phase target --deny-leaks --strict

# 第一波：alignment A/B。
E01_REVIEW_FAMILY=term_alignment
E01_REVIEW_PACKET_MANIFEST=".runtime/e01/${E01_BATCH_ID}/proxy/target/packets/term_alignment/ab/packet_manifest.lock.json"
for E01_REVIEW_ROLE in A B; do
  E01_REVIEW_DISPATCH_PLAN=".runtime/e01/${E01_BATCH_ID}/proxy/target/dispatch_plans/term_alignment/${E01_REVIEW_ROLE}.lock.json"
  uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy dispatch-plan --batch-id "${E01_BATCH_ID}" --phase target --family term_alignment --role "${E01_REVIEW_ROLE}" --packets "${E01_REVIEW_PACKET_MANIFEST}" --out "${E01_REVIEW_DISPATCH_PLAN}"
done
# e01_p14_executor 按第6节协议完成alignment A/B；每个 task 先intent，再spawn、attach、ingest。
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy validate --batch-id "${E01_BATCH_ID}" --phase target --reviewer A --all
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy validate --batch-id "${E01_BATCH_ID}" --phase target --reviewer B --all
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy seal-role --batch-id "${E01_BATCH_ID}" --phase target --family term_alignment --role A
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy seal-role --batch-id "${E01_BATCH_ID}" --phase target --family term_alignment --role B
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy agreement --batch-id "${E01_BATCH_ID}" --phase target --family term_alignment --pre-adjudication
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy build-adjudication --batch-id "${E01_BATCH_ID}" --phase target --family term_alignment --disagreements-only
E01_REVIEW_DISAGREEMENTS=".runtime/e01/${E01_BATCH_ID}/proxy/target/packets/term_alignment/c_disagreement/disagreements.lock.json"
E01_REVIEW_PACKET_MANIFEST=".runtime/e01/${E01_BATCH_ID}/proxy/target/packets/term_alignment/c_disagreement/packet_manifest.lock.json"
test -f "${E01_REVIEW_DISAGREEMENTS}"
E01_REVIEW_DISPATCH_PLAN=".runtime/e01/${E01_BATCH_ID}/proxy/target/dispatch_plans/term_alignment/C.lock.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy dispatch-plan --batch-id "${E01_BATCH_ID}" --phase target --family term_alignment --role C --packets "${E01_REVIEW_PACKET_MANIFEST}" --out "${E01_REVIEW_DISPATCH_PLAN}"
# e01_p14_executor按durable协议完成alignment C。
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy validate --batch-id "${E01_BATCH_ID}" --phase target --reviewer C --all
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy seal-role --batch-id "${E01_BATCH_ID}" --phase target --family term_alignment --role C
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy finalize --batch-id "${E01_BATCH_ID}" --phase target --family term_alignment --keep-blind-locked

# 第二次build只能新增variant packets；既有packet/hash必须byte-identical。
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy build --batch-id "${E01_BATCH_ID}" --all-families --frozen-only
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy verify-packets --batch-id "${E01_BATCH_ID}" --phase target --deny-leaks --strict

E01_P14_REMAINING_FAMILIES=(seam_mqm term_variant_raw term_variant_pdf visual_page visible_page_kind visible_drop_cap mid_unit official_editorial)
for E01_REVIEW_FAMILY in "${E01_P14_REMAINING_FAMILIES[@]}"; do
  E01_REVIEW_PACKET_MANIFEST=".runtime/e01/${E01_BATCH_ID}/proxy/target/packets/${E01_REVIEW_FAMILY}/ab/packet_manifest.lock.json"
  for E01_REVIEW_ROLE in A B; do
    E01_REVIEW_DISPATCH_PLAN=".runtime/e01/${E01_BATCH_ID}/proxy/target/dispatch_plans/${E01_REVIEW_FAMILY}/${E01_REVIEW_ROLE}.lock.json"
    uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy dispatch-plan --batch-id "${E01_BATCH_ID}" --phase target --family "${E01_REVIEW_FAMILY}" --role "${E01_REVIEW_ROLE}" --packets "${E01_REVIEW_PACKET_MANIFEST}" --out "${E01_REVIEW_DISPATCH_PLAN}"
  done
done
# e01_p14_executor按durable协议完成第二波A/B。
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy validate --batch-id "${E01_BATCH_ID}" --phase target --reviewer A --all
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy validate --batch-id "${E01_BATCH_ID}" --phase target --reviewer B --all
for E01_REVIEW_FAMILY in "${E01_P14_REMAINING_FAMILIES[@]}"; do
  uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy seal-role --batch-id "${E01_BATCH_ID}" --phase target --family "${E01_REVIEW_FAMILY}" --role A
  uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy seal-role --batch-id "${E01_BATCH_ID}" --phase target --family "${E01_REVIEW_FAMILY}" --role B
done
for E01_REVIEW_FAMILY in "${E01_P14_REMAINING_FAMILIES[@]}"; do
  uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy agreement --batch-id "${E01_BATCH_ID}" --phase target --family "${E01_REVIEW_FAMILY}" --pre-adjudication
  uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy build-adjudication --batch-id "${E01_BATCH_ID}" --phase target --family "${E01_REVIEW_FAMILY}" --disagreements-only
done

# 第二波C只处理剩余family的结构化分歧。
for E01_REVIEW_FAMILY in "${E01_P14_REMAINING_FAMILIES[@]}"; do
  E01_REVIEW_DISAGREEMENTS=".runtime/e01/${E01_BATCH_ID}/proxy/target/packets/${E01_REVIEW_FAMILY}/c_disagreement/disagreements.lock.json"
  E01_REVIEW_PACKET_MANIFEST=".runtime/e01/${E01_BATCH_ID}/proxy/target/packets/${E01_REVIEW_FAMILY}/c_disagreement/packet_manifest.lock.json"
  test -f "${E01_REVIEW_DISAGREEMENTS}"
  E01_REVIEW_DISPATCH_PLAN=".runtime/e01/${E01_BATCH_ID}/proxy/target/dispatch_plans/${E01_REVIEW_FAMILY}/C.lock.json"
  uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy dispatch-plan --batch-id "${E01_BATCH_ID}" --phase target --family "${E01_REVIEW_FAMILY}" --role C --packets "${E01_REVIEW_PACKET_MANIFEST}" --out "${E01_REVIEW_DISPATCH_PLAN}"
done
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy validate --batch-id "${E01_BATCH_ID}" --phase target --reviewer C --all
for E01_REVIEW_FAMILY in "${E01_P14_REMAINING_FAMILIES[@]}"; do
  uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy seal-role --batch-id "${E01_BATCH_ID}" --phase target --family "${E01_REVIEW_FAMILY}" --role C
  uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy finalize --batch-id "${E01_BATCH_ID}" --phase target --family "${E01_REVIEW_FAMILY}" --keep-blind-locked
done
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy finalize --batch-id "${E01_BATCH_ID}" --phase target --all-families --unlock-blind-map-after-lock
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy recompute-ltcr --batch-id "${E01_BATCH_ID}" --from-locked-alignments
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy verify-run --batch-id "${E01_BATCH_ID}" --phase target --require-a-b-complete --require-c-all-disagreements
```

shard manifest 在 build 时按 P07 freeze 固定，之后不得改变。无 600 秒阶段超时；每个 task 结束立即 journal，turn 中断后按 `recover-task` 恢复。

## 13. 输出与允许写入

```text
.runtime/e01/${E01_BATCH_ID}/proxy/target/dispatch_plans/**
.runtime/e01/${E01_BATCH_ID}/proxy/target/packets/**
.runtime/e01/${E01_BATCH_ID}/proxy/target/intents/**
.runtime/e01/${E01_BATCH_ID}/proxy/target/agent_links/**
.runtime/e01/${E01_BATCH_ID}/proxy/target/runtime_snapshots/**
.runtime/e01/${E01_BATCH_ID}/proxy/target/review_generations/**
.runtime/e01/${E01_BATCH_ID}/proxy/target/raw/**
.runtime/e01/${E01_BATCH_ID}/proxy/target/validated/**
.runtime/e01/${E01_BATCH_ID}/proxy/target/task_terminals/**
.runtime/e01/${E01_BATCH_ID}/proxy/target/role_seals/**
.runtime/e01/${E01_BATCH_ID}/proxy/target/agreement/**
.runtime/e01/${E01_BATCH_ID}/proxy/target/final/**
evaluation/e01/reports/${E01_BATCH_ID}/ledgers/P14_items.jsonl
evaluation/e01/reports/${E01_BATCH_ID}/ledgers/P14_metrics.jsonl
evaluation/e01/reports/${E01_BATCH_ID}/agent_proxy_agreement.json
evaluation/e01/reports/${E01_BATCH_ID}/agent_proxy_results.json
evaluation/e01/reports/${E01_BATCH_ID}/agent_proxy_ltcr_recomputed.json
```

只允许 P14 runtime、ledger、report、join-ready 和 control artifact。禁止修改代码、contracts、freeze、source、target、产品、P12/P13 rows或自动 judge结果。raw reviewer responses和大图不提交 Git。

## 14. Receipt、handoff 与主控验收

完成所有 family terminal rows 后，先把允许的 tracked 小型 ledger/report 以提交主题
`eval(e01): complete blinded agent proxy review`提交；runtime raw、packet图和response
不提交。提交后追加 `HEAD_ADVANCED`，确认 current HEAD 是本阶段最终 HEAD。所有
verifier 都必须用 P02 `record-executor-test` 实际执行并原子写入
`${E01_STAGE_DIR}/tests/`，不能手写 exit code。

### 14.1 READY writer 分支

只有全部等式、review generations、role seals、ledger 与 provenance verifier通过，
才执行本分支。P14 finalizer必须先生成并锁
`.runtime/e01/${E01_BATCH_ID}/proxy/target/final/input_rehash_manifest.lock.json`，逐项列
第3节所有输入path/hash及P13 handoff artifact ID；`all_families.lock.json`逐项索引
dispatch generations、A/B/C seals、validated results和解盲事件。随后只用 canonical
producer创建artifact index与receipt input：

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-executor-test \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --command-id p14_proxy_run \
  --argv-redacted-json "$(jq -cn --arg b "${E01_BATCH_ID}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","proxy","verify-run","--batch-id",$b,"--phase","target","--require-a-b-complete","--require-c-all-disagreements"]')" \
  --out "${E01_STAGE_DIR}/tests/p14_proxy_run.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy verify-run --batch-id "${E01_BATCH_ID}" --phase target --require-a-b-complete --require-c-all-disagreements
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-executor-test \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --command-id p14_accounting \
  --argv-redacted-json "$(jq -cn --arg b "${E01_BATCH_ID}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","ledger","check-accounting","--batch-id",$b,"--stage","P14"]')" \
  --out "${E01_STAGE_DIR}/tests/p14_accounting.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval ledger check-accounting --batch-id "${E01_BATCH_ID}" --stage P14
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-executor-test \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --command-id p14_proxy_provenance \
  --argv-redacted-json "$(jq -cn --arg b "${E01_BATCH_ID}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","proxy","audit-provenance","--batch-id",$b,"--phase","target","--require-distinct-agent-ids","--reject-human-labels"]')" \
  --out "${E01_STAGE_DIR}/tests/p14_proxy_provenance.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy audit-provenance --batch-id "${E01_BATCH_ID}" --phase target --require-distinct-agent-ids --reject-human-labels
test -f "${E01_PRIOR_RECEIPT_INDEX}"
E01_EXECUTOR_AGENT_ID=e01_p14_executor
E01_EXECUTOR_OUTCOME=READY_FOR_VALIDATION
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-artifact-index \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" \
  --artifact-spec "input_rehash_manifest|.runtime/e01/${E01_BATCH_ID}/proxy/target/final/input_rehash_manifest.lock.json|e01.input_rehash_manifest.v1|INTERNAL|application/json" \
  --artifact-spec "proxy_final_lock|.runtime/e01/${E01_BATCH_ID}/proxy/target/final/all_families.lock.json|e01.proxy_final.v1|INTERNAL|application/json" \
  --artifact-spec "p14_items|evaluation/e01/reports/${E01_BATCH_ID}/ledgers/P14_items.jsonl|e01.handler_item_result.v1|INTERNAL|application/x-ndjson" \
  --artifact-spec "p14_metrics|evaluation/e01/reports/${E01_BATCH_ID}/ledgers/P14_metrics.jsonl|e01.metric_result.v1|INTERNAL|application/x-ndjson" \
  --artifact-spec "proxy_results|evaluation/e01/reports/${E01_BATCH_ID}/agent_proxy_results.json|e01.proxy_results.v1|INTERNAL|application/json" \
  --artifact-spec "proxy_agreement|evaluation/e01/reports/${E01_BATCH_ID}/agent_proxy_agreement.json|e01.proxy_agreement.v1|INTERNAL|application/json" \
  --artifact-spec "proxy_ltcr|evaluation/e01/reports/${E01_BATCH_ID}/agent_proxy_ltcr_recomputed.json|e01.proxy_ltcr.v1|INTERNAL|application/json" \
  --out "${E01_ARTIFACT_INDEX}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-receipt-input \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --executor-agent-id "${E01_EXECUTOR_AGENT_ID}" \
  --executor-outcome "${E01_EXECUTOR_OUTCOME}" \
  --test-result "${E01_STAGE_DIR}/tests/p14_proxy_run.json" \
  --test-result "${E01_STAGE_DIR}/tests/p14_accounting.json" \
  --test-result "${E01_STAGE_DIR}/tests/p14_proxy_provenance.json" \
  --invariant plan_hashes_unchanged=true --invariant branch_unchanged=true \
  --invariant worktree_unchanged=true --invariant protected_hashes_unchanged=true \
  --invariant stage_scope_respected=true --invariant next_stage_started=false \
  --input-artifact-id input_rehash_manifest \
  --output-artifact-id proxy_final_lock --output-artifact-id p14_items \
  --output-artifact-id p14_metrics --output-artifact-id proxy_results \
  --output-artifact-id proxy_agreement --output-artifact-id proxy_ltcr \
  --next-stage P15 --out "${E01_RECEIPT_INPUT}"
test "$(jq -r '.executor_outcome' "${E01_RECEIPT_INPUT}")" = "READY_FOR_VALIDATION"
test "$(jq -r '.next_stage_suggested' "${E01_RECEIPT_INPUT}")" = "P15"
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

### 14.2 BLOCKED/ABORTED writer 分支

preflight 之后且 attempt durable 后，只有不可继续的外部、authority、permission、
plan ambiguity 或 protocol failure 才关闭本分支；可恢复 turn interruption 保持 open
并由 `RESUME_OPEN`继续。`E01_EXECUTOR_OUTCOME` 只允许
`BLOCKED_EXTERNAL|BLOCKED_AUTHORITY|BLOCKED_PERMISSION|BLOCKED_PLAN_AMBIGUITY|ABORTED_PROTOCOL`。
检测该事实的 canonical verifier/dispatch command必须原子生成
`${E01_STAGE_DIR}/block_evidence.json`；禁止手写。随后运行：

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
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --executor-agent-id e01_p14_executor \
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
  --stage P14 --batch-id "${E01_BATCH_ID}" --attempt-id "${E01_ATTEMPT_ID}" \
  --artifact-index "${E01_ARTIFACT_INDEX}" --out "${E01_STAGE_HANDOFF}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-receipt \
  --stage P14 --batch-id "${E01_BATCH_ID}" --attempt-id "${E01_ATTEMPT_ID}" \
  --plan "${E01_STAGE_PLAN}" --accepted-head "${E01_ACCEPTED_HEAD}" \
  --receipt-input "${E01_RECEIPT_INPUT}" --handoff "${E01_STAGE_HANDOFF}" \
  --prior-receipt-index "${E01_PRIOR_RECEIPT_INDEX}" --out "${E01_STAGE_RECEIPT}"
```

所有 blocked/aborted receipt 的 JSON `next_stage_suggested=null`；主控只做 disposition
映射，不能运行 READY 验收或派发 P15。preflight 失败发生在 attempt 前时本分支也禁止运行。

receipt 必须列出每 family 的固定 universe、review expected、A/B valid/failed/distributions、agreement、C resolutions/unresolved/failed、task/agent IDs、blind unlock event hash、LTCR 三套重算和所有 output hashes。

主控不得裸跑验收命令后直接写acceptance。以下七个literal `command_id`是唯一验收集合；逐条必须由`record-controller-verifier`实际执行，全部exit 0后才能seal并写acceptance：

```bash
export PYTHONDONTWRITEBYTECODE=1
export UV_NO_SYNC=1
: "${E01_ACCEPTED_HEAD:?主控提供P13 accepted HEAD}"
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
E01_STAGE_ID=P14
E01_STAGE_PLAN=plan/E01_14_AGENT_PROXY_REVIEW_RUN.md
E01_STAGE_RECEIPT=".runtime/e01/${E01_BATCH_ID}/control/stages/P14/${E01_ATTEMPT_ID}/receipt.json"
E01_STAGE_HANDOFF=".runtime/e01/${E01_BATCH_ID}/control/stages/P14/${E01_ATTEMPT_ID}/handoff_manifest.json"
E01_ATTEMPT_IDENTITY=".runtime/e01/${E01_BATCH_ID}/control/stages/P14/${E01_ATTEMPT_ID}/attempt_identity.json"
E01_HEAD_SHA="$(jq -er '.head_sha' "${E01_STAGE_RECEIPT}")"
E01_VALIDATION_DIR=".runtime/e01/${E01_BATCH_ID}/control/controller/validation/P14/${E01_ATTEMPT_ID}"

uv run --frozen --no-sync --project evaluation/e01 e01-eval control begin-controller-validation \
  --batch-id "${E01_BATCH_ID}" --stage P14 --attempt-id "${E01_ATTEMPT_ID}" \
  --receipt "${E01_STAGE_RECEIPT}" --handoff "${E01_STAGE_HANDOFF}" \
  --expected-head "${E01_HEAD_SHA}" --plan "${E01_STAGE_PLAN}" \
  --expect-command p14_receipt_strict \
  --expect-command p14_handoff_rehash \
  --expect-command p14_git_scope \
  --expect-command p14_proxy_run \
  --expect-command p14_accounting \
  --expect-command p14_proxy_provenance \
  --expect-command p14_stage_journal \
  --out "${E01_VALIDATION_DIR}/validation_intent.json"

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p14_receipt_strict \
  --argv-redacted-json "$(jq -cn --arg r "${E01_STAGE_RECEIPT}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-receipt","--receipt",$r,"--strict"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p14_receipt_strict.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "${E01_STAGE_RECEIPT}" --strict

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p14_handoff_rehash \
  --argv-redacted-json "$(jq -cn --arg r "${E01_STAGE_RECEIPT}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-handoff","--receipt",$r,"--rehash-all"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p14_handoff_rehash.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "${E01_STAGE_RECEIPT}" --rehash-all

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p14_git_scope \
  --argv-redacted-json "$(jq -cn --arg b "${E01_SCOPE_ACCEPTED_HEAD}" --arg h "${E01_HEAD_SHA}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-git-scope","--stage","P14","--accepted-head",$b,"--head",$h]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p14_git_scope.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-git-scope --stage P14 --accepted-head "${E01_SCOPE_ACCEPTED_HEAD}" --head "${E01_HEAD_SHA}"

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p14_proxy_run \
  --argv-redacted-json "$(jq -cn --arg b "${E01_BATCH_ID}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","proxy","verify-run","--batch-id",$b,"--phase","target","--require-a-b-complete","--require-c-all-disagreements"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p14_proxy_run.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy verify-run --batch-id "${E01_BATCH_ID}" --phase target --require-a-b-complete --require-c-all-disagreements

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p14_accounting \
  --argv-redacted-json "$(jq -cn --arg b "${E01_BATCH_ID}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","ledger","check-accounting","--batch-id",$b,"--stage","P14"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p14_accounting.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval ledger check-accounting --batch-id "${E01_BATCH_ID}" --stage P14

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p14_proxy_provenance \
  --argv-redacted-json "$(jq -cn --arg b "${E01_BATCH_ID}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","proxy","audit-provenance","--batch-id",$b,"--phase","target","--require-distinct-agent-ids","--reject-human-labels"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p14_proxy_provenance.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy audit-provenance --batch-id "${E01_BATCH_ID}" --phase target --require-distinct-agent-ids --reject-human-labels

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p14_stage_journal \
  --argv-redacted-json "$(jq -cn --arg i "${E01_ATTEMPT_IDENTITY}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-stage-journal","--attempt-identity",$i,"--strict","--rehash-all"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p14_stage_journal.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-stage-journal --attempt-identity "${E01_ATTEMPT_IDENTITY}" --strict --rehash-all

uv run --frozen --no-sync --project evaluation/e01 e01-eval control seal-controller-verifier-index \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" \
  --results-dir "${E01_VALIDATION_DIR}/verifier_results" \
  --out "${E01_VALIDATION_DIR}/verifier_index.lock.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-controller-acceptance \
  --validation-intent "${E01_VALIDATION_DIR}/validation_intent.json" \
  --verifier-index "${E01_VALIDATION_DIR}/verifier_index.lock.json" \
  --acceptance-outcome "${E01_ACCEPTANCE_OUTCOME}" \
  --out ".runtime/e01/${E01_BATCH_ID}/control/controller/accepted/P14.json"
```

执行者只能报告`READY_FOR_VALIDATION`或明确阻塞，不能自称PASS。写完receipt后停止；只有sealed verifier index和controller acceptance成功后，主控才可派发P15。
