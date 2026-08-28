# P13 执行计划：匿名固定接缝全集的自动 GPT-4o MQM

## 1. 执行者、测评目的与停止点

本计划只供P13专用写入Agent `e01_p13_executor`执行。主控只有在P12已验收后才可创建并派发本Agent；主控不运行judge、不读response、不解盲、不代替本Agent写ledger。P13写receipt后停止，不得执行P14。

本阶段测量：译文跨物理页界或栏界时，完整 source semantic unit 在 target window 中的**翻译准确性**与**语言流畅性**。固定全集是9个跨页正接缝加16个 scoped 栏间正接缝，共25个 source seam point；两臂匿名化后共50个 slot。它不测版面、术语遵从、ArticleIR、Repair或正式 HITL。

评价器合同 ID 固定为`custom_gpt4o_seam_mqm_v1`。这是项目自定义、使用 GPT-4o 的 MQM 风格自动 judge，`measurement_method=AUTOMATED_LLM_JUDGE`；不得称为人工真值、独立模型、公开 GEMBA-MQM 实现或 deterministic。翻译与 judge 都使用 GPT-4o alias 的同模型重叠必须进入 limitations。

网络 judge 的请求、响应、cache和锁定 ledger全程只使用 P10-origin anonymous packet ID。只有50个匿名结果全部进入不可变 terminal 状态并形成 pre-unblind Merkle/root hash 后，P05 冻结的隔离 finalizer才可一次读取 P10 sealed map，用于写 P13 自己负责的 historical/new 聚合行；finalizer不得改任何 item verdict。写完已验收 receipt 后停止，不得创建 P14 reviewer。

## 2. 主控提供的前置验收证据

### 2.1 必填变量与 P12 acceptance 验证

主控必须提供下列精确变量，执行 Agent不得扫描 attempt目录或按“最新”猜前置状态：

```text
E01_REPO_ROOT
E01_BATCH_ID
E01_STAGE_ID
E01_STAGE_PLAN
E01_ATTEMPT_ID
E01_ATTEMPT_MODE
E01_DISPATCH_GENERATION
E01_EXECUTOR_AGENT_ID
START_DISPATCH
E01_CONTROLLER_DISPOSITION
E01_CONTROLLER_DISPOSITION_SHA256
E01_ACCEPTED_HEAD
E01_BASE_SHA
E01_PREV_ACCEPTANCE
E01_PREV_ACCEPTANCE_SHA256
E01_PREV_RECEIPT
E01_PREV_RECEIPT_SHA256
E01_PREV_HANDOFF
E01_PREV_HANDOFF_SHA256
E01_PREV_ATTEMPT_ID
```

执行者先运行：

```bash
set -euo pipefail
: "${E01_REPO_ROOT:?missing E01_REPO_ROOT}"
: "${E01_BATCH_ID:?missing E01_BATCH_ID}"
: "${E01_STAGE_ID:?controller must pass literal P13}"
: "${E01_STAGE_PLAN:?controller must pass the exact P13 plan path}"
: "${E01_ATTEMPT_ID:?missing E01_ATTEMPT_ID}"
: "${E01_ATTEMPT_MODE:?NEW, RESUME_OPEN, or NEW_AFTER_DISPOSITION}"
: "${E01_DISPATCH_GENERATION:?missing E01_DISPATCH_GENERATION}"
: "${E01_EXECUTOR_AGENT_ID:?missing actual spawned executor agent id}"
: "${START_DISPATCH:?must be bound by controller followup}"
: "${E01_CONTROLLER_DISPOSITION:?canonical path or NONE}"
: "${E01_CONTROLLER_DISPOSITION_SHA256:?sha256 or NONE}"
: "${E01_ACCEPTED_HEAD:?controller must pass P12 accepted HEAD}"
: "${E01_BASE_SHA:?controller must pass this dispatch working base}"
: "${E01_PREV_ACCEPTANCE:?missing E01_PREV_ACCEPTANCE}"
: "${E01_PREV_ACCEPTANCE_SHA256:?missing E01_PREV_ACCEPTANCE_SHA256}"
: "${E01_PREV_RECEIPT:?missing E01_PREV_RECEIPT}"
: "${E01_PREV_RECEIPT_SHA256:?missing E01_PREV_RECEIPT_SHA256}"
: "${E01_PREV_HANDOFF:?missing E01_PREV_HANDOFF}"
: "${E01_PREV_HANDOFF_SHA256:?missing E01_PREV_HANDOFF_SHA256}"
: "${E01_PREV_ATTEMPT_ID:?missing E01_PREV_ATTEMPT_ID}"

case "$E01_BATCH_ID" in e01-?*) ;; *) exit 64;; esac
case "$E01_BATCH_ID" in *[!A-Za-z0-9._-]*|*..*) exit 64;; esac
test "$E01_STAGE_ID" = P13
test "$E01_STAGE_PLAN" = plan/E01_13_GEMBA_MQM_RUN.md
test "$START_DISPATCH" = true
test "$E01_EXECUTOR_AGENT_ID" != PENDING_BIND
case "$E01_ATTEMPT_ID" in attempt-[0-9][0-9][0-9]) ;; *) exit 64;; esac
case "$E01_PREV_ATTEMPT_ID" in attempt-[0-9][0-9][0-9]) ;; *) exit 64;; esac
case "$E01_DISPATCH_GENERATION" in [0-9][0-9][0-9][0-9][0-9][0-9]) ;; *) exit 64;; esac
cd "$E01_REPO_ROOT"
test "$(git rev-parse --show-toplevel)" = "$E01_REPO_ROOT"
export PYTHONDONTWRITEBYTECODE=1
export UV_NO_SYNC=1

git cat-file -e "${E01_ACCEPTED_HEAD}^{commit}"
git cat-file -e "${E01_BASE_SHA}^{commit}"
test "$(git rev-parse HEAD)" = "$E01_BASE_SHA"
git merge-base --is-ancestor "$E01_ACCEPTED_HEAD" "$E01_BASE_SHA"

# 前驱preflight必须先于attempt identity；失败时直接停，不创建attempt/receipt。
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-accepted-predecessor \
  --acceptance "$E01_PREV_ACCEPTANCE" \
  --acceptance-sha256 "$E01_PREV_ACCEPTANCE_SHA256" \
  --receipt "$E01_PREV_RECEIPT" \
  --receipt-sha256 "$E01_PREV_RECEIPT_SHA256" \
  --handoff "$E01_PREV_HANDOFF" \
  --handoff-sha256 "$E01_PREV_HANDOFF_SHA256" \
  --attempt-id "$E01_PREV_ATTEMPT_ID" \
  --expected-stage P12 --batch-id "$E01_BATCH_ID" \
  --accepted-head "$E01_ACCEPTED_HEAD" --strict
test "$(uv run --frozen --no-sync --project evaluation/e01 e01-eval control accepted-head --acceptance "$E01_PREV_ACCEPTANCE")" = "$E01_ACCEPTED_HEAD"

E01_STAGE_DIR=".runtime/e01/$E01_BATCH_ID/control/stages/$E01_STAGE_ID/$E01_ATTEMPT_ID"
E01_ATTEMPT_IDENTITY="$E01_STAGE_DIR/attempt_identity.json"
E01_STAGE_HANDOFF="$E01_STAGE_DIR/handoff_manifest.json"
E01_STAGE_RECEIPT="$E01_STAGE_DIR/receipt.json"
E01_ARTIFACT_INDEX="$E01_STAGE_DIR/artifact_index.json"
E01_RECEIPT_INPUT="$E01_STAGE_DIR/receipt_write_input.json"
E01_PRIOR_RECEIPT_INDEX="$E01_STAGE_DIR/prior_accepted_receipts.json"

# preflight后，这是第一条会写本批控制/业务状态的命令。
uv run --frozen --no-sync --project evaluation/e01 e01-eval control init-stage-attempt \
  --batch-id "$E01_BATCH_ID" --stage P13 --attempt-id "$E01_ATTEMPT_ID" \
  --mode "$E01_ATTEMPT_MODE" --dispatch-generation "$E01_DISPATCH_GENERATION" \
  --accepted-head "$E01_ACCEPTED_HEAD" --working-base "$E01_BASE_SHA" \
  --controller-disposition "$E01_CONTROLLER_DISPOSITION" \
  --controller-disposition-sha256 "$E01_CONTROLLER_DISPOSITION_SHA256" \
  --plan "$E01_STAGE_PLAN" \
  --out "$E01_ATTEMPT_IDENTITY"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-stage-journal \
  --attempt-identity "$E01_ATTEMPT_IDENTITY" --strict --rehash-all

# attempt identity durable后才允许读取业务lock或创建其他目录/文件。
test "$(jq -er '.batch_id' evaluation/e01/frozen/audit/batch_identity.lock.json)" = "$E01_BATCH_ID"
test "$(jq -er '.accepted_head_sha' "$E01_PREV_ACCEPTANCE")" = "$E01_ACCEPTED_HEAD"
test "$(jq -er '.head_sha' "$E01_PREV_RECEIPT")" = "$E01_ACCEPTED_HEAD"
test "$(git rev-parse HEAD)" = "$E01_BASE_SHA"

uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt-chain \
  --tip-acceptance "$E01_PREV_ACCEPTANCE" \
  --tip-acceptance-sha256 "$E01_PREV_ACCEPTANCE_SHA256" \
  --from P01 --through P12 --rehash-all \
  --out "$E01_PRIOR_RECEIPT_INDEX"
```

双 HEAD/恢复规则不得简化：`NEW`仅`attempt-001/000001`且`ACCEPTED_HEAD=BASE_SHA=current HEAD`；`NEW_AFTER_DISPOSITION`仅连续新attempt的`000001`，`BASE_SHA=current HEAD=closed receipt.head_sha`、`ACCEPTED_HEAD`仍为P12锚点；`RESUME_OPEN`只续写无receipt的同一attempt，generation连续且journal验证current HEAD是origin descendant。`NEW|RESUME_OPEN` disposition必须为`NONE`，scope/diff始终以`E01_ACCEPTED_HEAD`为起点。

`init-stage-attempt`已绑定`DISPATCH_BOUND`。P13还必须按P02严格schema写`PREDECESSOR_VERIFIED`、网络前后的`MILESTONE_*`、每个付费base/repair请求的`PAID_REQUEST_INTENT/PAID_REQUEST_RESULT`、tracked commit后的`HEAD_ADVANCED`；恢复未绑定commit先写`RECOVERED_HEAD_ADVANCE`。receipt前最后一个事件必须是绑定artifact index、receipt input、prior index路径/hash的`TERMINAL_PREPARED`；receipt一旦发布本attempt永久关闭。

### 2.2 P05 合同 provenance 与 P10 blind provenance

P13 的 evaluator合同必须直接来自已验收 P05 handoff，不能声称由 P12 handoff提供。P12 handoff只提供已经锁定的**匿名 request-items及其manifest**。执行者从已验证 P12 receipt chain取得 P05/P10 receipt，并重新验证对应 handoff：

```bash
E01_P05_RECEIPT="$(jq -er '.prior_accepted_receipts[] | select(.stage_id == "P05") | .receipt_path' "$E01_PREV_RECEIPT")"
E01_P10_RECEIPT="$(jq -er '.prior_accepted_receipts[] | select(.stage_id == "P10") | .receipt_path' "$E01_PREV_RECEIPT")"
E01_P05_HANDOFF="$(dirname "$E01_P05_RECEIPT")/handoff_manifest.json"
E01_P10_HANDOFF="$(dirname "$E01_P10_RECEIPT")/handoff_manifest.json"
test -f "$E01_P05_RECEIPT" && test -f "$E01_P05_HANDOFF"
test -f "$E01_P10_RECEIPT" && test -f "$E01_P10_HANDOFF"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "$E01_P05_RECEIPT" --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "$E01_P05_RECEIPT" --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "$E01_P10_RECEIPT" --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "$E01_P10_RECEIPT" --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval contracts verify-evaluator-bundle \
  --bundle evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json \
  --rehash-all --expected-handlers 81
```

## 3. 精确合同、hash与工具/fork决策

### 3.1 P05 独占合同

网络前必须从 P05 handoff逐项取得并重新哈希：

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

本批 immutable budget/contract lock必须逐字段写入上述14项的 SHA-256、P05 handoff SHA-256、P12 anonymous request-items与manifest SHA-256、P10 public automated-MQM universe SHA-256、sealed automated-MQM map commitment/hash、model parameter digest和 exact request payload hashes。两个threshold合同都必须逐字为`DESCRIPTIVE_ONLY`，不能据此制造PASS gate。任何 hash 与 P05 handoff不等、任一 schema含未登记字段、或合同仍有 pending ref，均在网络前停止`ABORTED_PROTOCOL`。

### 3.2 本阶段工具策略

本阶段不开发也不fork工具。两个metric在P02 registry中的immutable object来源始终是`tool_strategy=NEW_IMPLEMENTATION`：它指P05新建并已验收的prompt、runner、parser、cache、budget和finalizer。P13只追加`stage_id=P13,stage_action=EXECUTE_FROZEN_IMPLEMENTATION,evidence_refs[]`，不得改写object registry，也不得把“本阶段执行冻结实现”改成`REUSE_UNCHANGED`。OpenAI SDK与tiktoken/tokenizer对象保持`tool_strategy=PINNED_DEPENDENCY`，P13 `stage_action`逐字为`CALL_UNCHANGED`。旧自动评审脚本、BabelDOC translator client和功能项目脚本均不调用、不复制；翻译请求与评价请求分账。

## 4. 真正盲化的50个 operand

P13 网络 runner唯一输入是：

```text
.runtime/e01/$E01_BATCH_ID/candidates/mqm_auto/anonymous_request_items.lock.jsonl
.runtime/e01/$E01_BATCH_ID/candidates/mqm_auto/manifest.lock.json
evaluation/e01/frozen/target/automated_mqm_anonymous_universe.lock.json
```

这些文件由P12从P10-origin anonymous IDs物化。P13网络runner不得读取`P12_operand_states.jsonl`、`P12_items.jsonl`、真实document ID、target根路径或sealed map来构造请求；只有全部匿名结果seal后的隔离finalizer可按合同读取canonical operand state path/hash。网络runner的文件系统allowlist只包含匿名manifest/packet、P05合同、自己的runtime目录和进程环境中的key；显式deny：

```text
.runtime/e01/$E01_BATCH_ID/blind/sealed_automated_mqm_map.json
evaluation/e01/reports/$E01_BATCH_ID/ledgers/P12_operand_states.jsonl
evaluation/e01/reports/$E01_BATCH_ID/ledgers/P12_items.jsonl
examples/ci/output_baseline/**
examples/ci/output_gpt4o_terms_once_v1/**
```

manifest必须恰好50个唯一`anonymous_packet_id`，且集合与 P10 的`automated_mqm_anonymous_universe.lock.json`完全相同。每个 request只含：匿名 ID、source/target language、完整 source unit、固定左右 source context、匿名 target window、source/target Unicode code-point offsets和 deterministic completeness status。禁止含 direction、arm、真实 document/item ID、路径、模型来源、glossary状态、历史/新标签、另一臂文本或评价结果；direction只在结果全锁后由 automated-MQM sealed map恢复用于聚合。

P05 request-item schema的`oneOf`必须在网络前逐行验证：

- eligible row恰含`schema_version,anonymous_packet_id,eligibility=ELIGIBLE,operand_state_commitment_sha256,source_language,target_language,complete_source_unit,source_left_context,source_right_context,target_window,source_character_offsets,target_character_offsets,deterministic_completeness_status,source_packet_sha256,target_packet_sha256`，只有该分支进入base queue；
- fixed non-submission row恰含`schema_version,anonymous_packet_id,eligibility=NOT_SUBMITTED_FIXED_REASON,operand_state_commitment_sha256,not_submitted_reason,source_packet_sha256,target_packet_sha256`，不得含text/offset；`not_submitted_reason`只能是`SOURCE_POINT_UNRESOLVED|ARM_UNAVAILABLE|PAGE_MISSING|EXPECTED_TARGET_ITEM_MISSING|MAPPING_UNRESOLVED|MULTIPLE_PLAUSIBLE|EXTRACTION_FAILED|NOT_ASSESSABLE`。它是匿名packet路由字段，不是handler item outcome；解盲后必须回到canonical operand state path/hash并生成`NOT_SCORED_OPERAND_STATE`。

任何 custom missing reason、空target request、extra field或两个分支混字段都在网络前协议失败。

`manifest.lock.json`必须通过 P05 `mqm_auto_anonymous_manifest.v1.schema.json`且`additionalProperties=false`，字段恰为`schema_version,batch_id,producer_command_id,items_path,items_sha256,row_count,public_anonymous_universe_path,public_anonymous_universe_sha256,public_universe_commitment_sha256,continuity_term_contract_sha256,request_item_schema_sha256,manifest_schema_sha256,eligible_count,fixed_non_submission_count,ordered_anonymous_packet_ids_sha256,eligibility_partition_sha256,one_to_one_accounting_sha256,manifest_body_sha256`。常量必须是`mqm_auto_anonymous_manifest.v1`、`measure.seams.v1`、50且两类count和为50；path/hash必须绑定本batch canonical items、P10 public universe、P04 continuity contract和P05两种schema。按anonymous ID UTF-8 byte lexical排序后，三个集合hash分别对RFC8785 JCS编码的ID数组、`{anonymous_packet_id,eligibility,operand_state_commitment_sha256,not_submitted_reason_or_null,source_packet_sha256,target_packet_sha256}`数组、exact join的`{anonymous_packet_id,public_packet_commitment,request_row_sha256}`数组计算SHA-256。`manifest_body_sha256`对移除自身字段后的整个manifest RFC8785 JCS bytes计算；完整manifest文件SHA只取artifact index，不允许自引用或现场采用另一种canonicalization。

首次网络前必须运行 leak verifier；发现一个真实 ID/arm/path token即整批协议失败，不允许删字段后临时继续。

## 5. 固定模型、API 与 response合同

以下参数是本阶段完整生产合同，不得从环境或 SDK default推断：

```text
model alias=gpt-4o
temperature=0
API=OpenAI Responses API (`client.responses.create`)
structured output=text.format={type:json_schema,name:custom_gpt4o_seam_mqm_v1,strict:true,schema:RESPONSE_SCHEMA_OBJECT}
max_output_tokens=2400
one logical item per base request
request_timeout_seconds=90
max_pre_send_retries=2
pre_send_backoff_seconds=[1,4]
SDK=openai==1.68.2（精确distribution hash取P05 dependency lock）
tokenizer=tiktoken==0.9.0, encoding=o200k_base（精确distribution hash取P05 dependency lock）
```

endpoint/model不支持该 strict Responses API形态时为外部阻塞；禁止降级 Chat Completions、JSON mode、自由文本 parser或另一个模型。每个成功 base/repair response都保存 API返回的`actual_model`；同一批所有成功 response必须完全一致。出现第二个 actual model时停止未提交项并进入第10节外部阻塞，不得混合评分或选择性重跑。

response顶层恰含`schema_version,anonymous_packet_id,verdict,not_scorable_reason,errors[]`。`verdict`只允许`ERRORS|NO_ERROR|NOT_SCORABLE`，`not_scorable_reason`只允许`null|COMPLETENESS_FAILURE|INSUFFICIENT_SOURCE|INVALID_OFFSETS`：`NO_ERROR`要求空errors且reason=null；`NOT_SCORABLE`要求空errors且reason非空；`ERRORS`要求至少一个error且reason=null。每个error恰含：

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

允许的 error categories恰为：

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

所有offset都是相应packet字符串的0-based、end-exclusive Unicode code-point边界。`accuracy/omission`必须使用`target_span=null`和`0<=insertion_anchor<=len(target_window)`；其他error必须有`0<=start<end<=len(target_window)`的非空target span且anchor=null。每个source evidence span必须满足`0<=start<end<=len(complete_source_unit)`。`accuracy/*`只能配accuracy，`fluency/*`只能配fluency；`non_translation`必须是accuracy/major、target span恰覆盖完整target window且与其他errors互斥。error ID item内唯一，exact duplicate非法。完全缺 target member是 deterministic completeness failure，不发送空请求，也不是`non_translation`。任一跨字段/schema非法response都必须整体进入第8节一次repair，不能部分计分。一个 logical response同时产生 accuracy 与 fluency operand，禁止为两个 metric分别发请求。

## 6. 固定 penalty 与聚合

每个 error按以下唯一优先级赋权：

| 条件 | penalty |
| --- | ---: |
| `category == non_translation` | 25 |
| `severity == major` | 5 |
| `severity == minor && category == fluency/punctuation` | 0.1 |
| `severity == minor` | 1 |
| `severity == neutral` | 0 |

两个terminal metric都是penalty且越低越好。`non_translation`的最终权重就是25，不再乘 major=5。每个匿名 slot保存`accuracy_weighted_sum`、`fluency_weighted_sum`和total；`NO_ERROR`两维均为0；`non_translation`只进入accuracy；`NOT_SCORABLE`、缺 operand和最终 invalid response绝不补0。

50个anonymous terminal response hash-lock之后，隔离finalizer按sealed map恢复真实`canonical_source_seam_id`、document/direction与`operand_arm_id`，并逐字按P02/P06合同验证/输出两个key：

```text
arm_neutral_seam_pair_key = lowercase_hex(
  SHA256(LP("e01-arm-neutral-seam-pair-v1", canonical_source_seam_id))
)
arm_seam_operand_key = lowercase_hex(
  SHA256(LP("e01-arm-seam-operand-v1", arm_neutral_seam_pair_key, operand_arm_id))
)
```

neutral key输入严禁含arm、匿名ID、路径或target text；25个neutral key各恰好对应historical/new两个不同arm operand key。P13同臂identity用`arm_seam_operand_key`，P16跨臂配对只能用`arm_neutral_seam_pair_key`。随后执行以下不可变聚合：

```text
document value = sum(scored slot dimension penalties) / scored_slots_in_document
direction value = equal-weight macro of scored document values
arm/overall value = equal-weight macro of scored document values
```

每行同时保存`eligible_count,scored_count,unknown_count,coverage,total_penalty,not_scorable_rate`。不得改成所有 seam 的 micro-average、每词归一或 accuracy+fluency单一 terminal metric。两个 P13 owner IDs固定为：

```text
mqm.automated_gpt4o_accuracy
mqm.automated_gpt4o_fluency
```

## 7. 50-slot terminal、两层ledger与transient状态

P13不能改写P12-owned `arm_seam_operands_v1`。它是`automated_mqm_items_v1`的terminal-state producer：request-eligible匿名item在验证packet/commitment后写supporting operand=`AVAILABLE`；fixed non-submission item在解盲并验证承诺后写与其canonical arm-seam不可用事实一致的supporting operand state。judge response的`NOT_SCORABLE`或lifecycle失败不改已冻结input operand：前者形成`OMITTED_BY_CONTRACT`，后者形成handler `RUNTIME_FAILED`。全部匿名结果seal并合法解盲后，P13同时引用P12 canonical arm-seam path/hash与自己写的automated-item path/hash，再按`metric_id`分开写`handler_item_result.v1`。固定产物恰为50条supporting operand states与100条handler items：每个slot各有一条accuracy item和一条fluency item，两者共享logical request但键、score_fields与terminal row独立。每个slot只能进入一个请求/可评性主桶，然后映射为两条handler rows：

| 条件 | base request | canonical operand / P13 handler / transient | metric语义 |
| --- | ---: | --- | --- |
| canonical operand=`SOURCE_POINT_UNRESOLVED` | 否 | handler=`NOT_SCORED_OPERAND_STATE` | unknown；无可靠source operand |
| canonical operand=`ARM_UNAVAILABLE` | 否 | handler=`NOT_SCORED_OPERAND_STATE` | document row=`NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE` |
| canonical operand=`PAGE_MISSING` | 否 | handler=`NOT_SCORED_OPERAND_STATE,quality_outcome=FAIL` | completeness quality failure；MQM无文本operand，不补0 |
| canonical operand=`EXPECTED_TARGET_ITEM_MISSING` | 否 | handler=`NOT_SCORED_OPERAND_STATE,quality_outcome=FAIL` | completeness quality failure；MQM无文本operand，不补0 |
| canonical operand=`MAPPING_UNRESOLVED|MULTIPLE_PLAUSIBLE|NOT_ASSESSABLE` | 否 | handler=`NOT_SCORED_OPERAND_STATE` | unknown；不能擅选或补0 |
| canonical operand=`EXTRACTION_FAILED` | 否 | handler=`NOT_SCORED_OPERAND_STATE`并保留P12 evidence | 无API；status只按P02 expected predicate，不把operand状态冒充P13 runtime failure |
| 首次合法response | 是 | operand=`AVAILABLE`；`ERRORS/NO_ERROR→`两条独立`SCORED`；`NOT_SCORABLE→`两条独立`OMITTED_BY_CONTRACT` | 按同一response分维度计分或not-scorable |
| schema-invalid base经一次durable repair后合法 | 是 | 同上 | base与repair各记一次请求 |
| schema-invalid base经一次durable repair后仍非法 | 是 | handler=`RUNTIME_FAILED` | `FAILED/EVALUATOR_RUNTIME_ERROR` |
| invalid item未获repair cap、payload超限或repair无法完成 | 视base而定 | handler=`RUNTIME_FAILED` | `FAILED/EVALUATOR_RUNTIME_ERROR`；保留原response与证据 |
| submission ambiguous或可能已送达的SDK/runtime异常 | 是 | handler=`RUNTIME_FAILED` | `FAILED/EVALUATOR_RUNTIME_ERROR`；禁止重发 |
| 可证明未送达且重试耗尽 | 否 | handler=`RUNTIME_FAILED` | `FAILED/EVALUATOR_RUNTIME_ERROR` |
| 共享认证、额度、billing、model access或 actual-model consistency阻塞导致尚未提交 | 否 | `NOT_SUBMITTED_EXTERNAL_BLOCK`（仅 transient accounting，不是P02 terminal item outcome） | stage=`BLOCKED_EXTERNAL`；恢复前不得物化terminal item/metric row |

`PAGE_MISSING`只用于**可用 arm artifact内**的 expected page不存在；`EXPECTED_TARGET_ITEM_MISSING`只可用于可用 arm/page内被证明缺失的其他 expected unit；`ARM_UNAVAILABLE`只可用于整个 document-arm target不可用。三者不得互换。

每个`SCORED` P13 handler item必须包含P02严格对象`automated_judge_provenance`：`model_id=gpt-4o`、实际response model/model snapshot、prompt hash、rubric hash、request generation、request/response hashes、parse status、token/finish metadata（供应商未返回的字段显式null）以及score/error spans。其他measurement method禁止该对象。任一必填字段缺失或非法触发`automated_judge_contract_fields_invalid`，metric=`FAILED/EVALUATOR_RUNTIME_ERROR`；不得保留分数并降级为warning。

## 8. 预算、请求顺序、retry与一次 repair

### 8.1 预算锁

令`n`为50个 anonymous slots中 operand完整且 request-eligible 的数量：

```text
base_request_cap = n
repair_request_cap = ceil(0.10 * n)，n=0时为0
total_request_cap = base_request_cap + repair_request_cap
base_input_token_cap = 所有exact base payload的o200k_base token数之和
repair_input_token_cap = repair_request_cap * 5000
output_token_cap = total_request_cap * 2400
```

P05只冻结公式；P13在任何网络前将真实 anonymous packet hashes、lexicographic order、exact payload token count与上述caps原子写入 immutable budget lock。美元价格不是方法合同；无法锁定可靠价目时只报告request/token cap与actual usage。

### 8.2 base、pre-send retry与schema repair

1. 所有首次 base机会按`anonymous_packet_id`的UTF-8 byte lexicographic顺序执行；先完成所有仍可提交的 base，再开始 repair queue。
2. 每次提交前先持久化 immutable intent。只有 transport明确证明 request未离开 client时才可重试同一 logical request；初次失败后最多再试2次，分别等待1秒、4秒，并把重试追加到全局队尾。任何可能已送达的 intent直接`SUBMISSION_AMBIGUOUS`，不得重发。
3. schema-invalid base response只允许一次**schema-only** repair：同一 model alias、temperature、strict response schema和 actual-model consistency规则；repair payload必须引用原response hash，不能加入新 corpus context，按`o200k_base`必须`<=5000` input tokens。
4. repair queue在所有base结束后建立，只含已确认收到且schema-invalid的items，按 anonymous ID字典序排列；只有前`repair_request_cap`项可提交一次repair。未获名额、payload超限、repair仍非法或repair runtime失败均终结为`RUNTIME_FAILED`，对应 metric=`FAILED/EVALUATOR_RUNTIME_ERROR`。不得使用 reviewer failure outcome或未登记 reason code，也不得把 invalid response记0分。
5. 任一实际 submission超过budget lock为`ABORTED_PROTOCOL`，不是可接受超支。

schema-only repair的 system prompt必须逐字等于 P05 hash锁定的下文，P13不得改写：

```text
The previous response failed the frozen response schema. Return exactly one corrected JSON object conforming to that schema. Preserve the original judgment, evidence, categories, severities, and spans except where a listed schema validation error makes that exact representation impossible. Correct structure only. Do not add evidence, reconsider translation quality, or discuss the correction. Return JSON only.
```

repair user payload只含以下字段并编码为RFC 8785 JCS UTF-8 bytes；所有object key递归按JCS排序，数组保持冻结顺序，禁止NaN/Infinity和额外字段。`validation_errors`先按`(json_pointer,validator,error_code)`的UTF-8 bytes三元组排序，再进入JCS：

```text
schema_version = custom_gpt4o_seam_mqm_repair.v1
anonymous_packet_id
base_request_id
original_anonymous_request
invalid_response_base64
base_response_sha256
validation_errors[] = 按(json_pointer,validator,error_code)排序
validation_errors_sha256
response_schema_sha256
repair_instruction_sha256
```

其中`original_anonymous_request`必须是完整冻结request object，`invalid_response_base64`必须是base response原始UTF-8 bytes的RFC4648 base64；`validation_errors[]`的每个元素必须且只能含`{json_pointer,validator,error_code,expected}`。`repair_instruction_sha256`是上方逐字 system prompt的SHA-256，禁止仅保存改写后的错误摘要。

identity固定为：

```text
repair_payload_sha256 = SHA256(canonical repair user payload bytes)
repair_request_id = SHA256("mqm-auto-repair-v1\0" || base_request_id || base_response_sha256 || validation_errors_sha256 || repair_payload_sha256)
repair_cache_key = SHA256(LP(repair_system_bytes,repair_payload_bytes,response_schema_bytes,contract_bytes,model_alias,canonical_parameter_json))
```

首次repair网络调用前，runner必须exclusive-create并fsync`.runtime/e01/$E01_BATCH_ID/mqm-auto/requests/{anonymous_packet_id}/repair.intent.lock.json`及parent目录；该文件恰含`schema_version,anonymous_packet_id,base_request_id,base_response_sha256,validation_errors_sha256,repair_payload_sha256,repair_request_id,repair_cache_key,response_schema_sha256,created_at`，不得增删字段。重复运行只允许byte-identical验证或对同一provider request做一次attach/reconcile。intent存在但仍无法证明未发送时为`SUBMISSION_AMBIGUOUS`，不能发第二次repair。

## 9. Durable journal、cache与恢复

每个 logical request在提交前持久化：`logical_request_id,anonymous_packet_id,prompt/schema/contract/model/parameter/input hashes,intent time,submission state,actual_model,usage,raw response hash,parse state,repair state,terminal outcome`。令`LP(x1,...,xn)`把每个UTF-8/bytes分量编码成`uint64 big-endian byte_length || raw_bytes`后顺序连接；禁止无边界字符串拼接。base identity必须逐字沿用 P05：

```text
canonical_parameter_json = JCS({max_output_tokens:2400,model:"gpt-4o",response_schema_sha256:lower_hex(SHA256(response_schema_bytes)),temperature:0})
base_cache_key = SHA256(LP(prompt_bytes,response_schema_bytes,contract_bytes,model_alias,canonical_parameter_json,source_packet_sha256,target_packet_sha256))
base_request_id = SHA256(LP("mqm-auto-base-v1",batch_id,anonymous_packet_id,base_cache_key))
```

所有`*_sha256`分量以64位小写ASCII hex进入LP。完整状态机只有两条成功路径：`PLANNED -> BASE_SUBMIT_INTENT -> BASE_SUBMITTED -> BASE_RESPONSE_RECEIVED -> BASE_VALIDATED -> TERMINAL_VALIDATED`；或从`BASE_RESPONSE_RECEIVED -> REPAIR_REQUIRED -> REPAIR_SUBMIT_INTENT -> REPAIR_SUBMITTED -> REPAIR_RESPONSE_RECEIVED -> REPAIR_VALIDATED -> TERMINAL_VALIDATED`。base/repair非法且不可再修、或ambiguous reconcile失败原子进入`TERMINAL_RUNTIME_FAILED`。另有durable intermediate`SUBMISSION_AMBIGUOUS`、`NOT_SUBMITTED_EXTERNAL_BLOCK`。base或repair intent后状态不明时，对同一provider request**恰好做一次**attach/reconcile；仍无法唯一识别response/submission就原子终结`RUNTIME_FAILED,ambiguous_submission=true`，绝不重发。只允许同一 batch、完全相同 key断点恢复；旧 batch response不能冒充本批请求。已有合法本批 response时attach，不重发；明确未送达才按第8节继续。

API key只从进程环境读取：

```bash
: "${OPENAI_API_KEY:?P13需要OPENAI_API_KEY}"
test -n "$OPENAI_API_KEY"
```

key不得写argv、文件、log、receipt、crash dump或cache。禁止600秒文档/批次总timeout；只有固定90秒request timeout。

## 10. 外部阻塞与50项 accounting

401/403、quota、billing、model access或 actual-model不一致发生时：完成已确定回包的持久化，停止所有尚未提交项；这些项写 transient`NOT_SUBMITTED_EXTERNAL_BLOCK`。此时：

- receipt的common `executor_outcome=BLOCKED_EXTERNAL`且`block`只写schema允许的block code/摘要；受影响anonymous IDs和可恢复状态由per-item immutable request journals证明，pending partition/root由hash-chained`run_status`证明，二者都经artifact index引用且不新增receipt字段；
- 不为pending slot写任何P02 terminal handler item；
- 不写两个 P13 metric的terminal rows；
- 不运行unblind finalizer；调用`build-receipt-input --next-stage NONE`，由producer派生JSON `next_stage_suggested=null`。任何blocked/aborted receipt出现`P14`都必须被拒绝；
- 按 P02 common writer原子写本 attempt 的 partial artifact index、handoff和receipt；主控只读验证后将该 attempt保留为`BLOCKED_EXTERNAL`，不写 P13 controller acceptance、不打开 P14；外部条件恢复后主控仍以已验收 P12 为前驱开启新的 P13 attempt，并复用同批 immutable journal/budget；
- blocked receipt一经发布即关闭当前attempt。恢复必须由主控先写canonical disposition，再以`NEW_AFTER_DISPOSITION`派发连续新attempt：`E01_ACCEPTED_HEAD`仍为P12锚点，`E01_BASE_SHA=current HEAD=closed P13 receipt.head_sha`，generation=`000001`；只处理无intent或已证明未提交的pending项，仍使用同一logical ID和budget lock。turn中断且尚无receipt才使用同attempt的`RESUME_OPEN`。

blocked attempt 必须使用§14的同一可执行writer block；其`BLOCKED_EXTERNAL`分支会先用`record-executor-test`验证partial run status，再把partial run-status、request-journal manifest与block evidence逐项传给`build-artifact-index`，传给`build-receipt-input --next-stage NONE`，追加`TERMINAL_PREPARED`，最后写handoff/receipt。`artifact_index.json`绝不能虚构缺失的results root或metric ledger；本节不再提供第二个、顺序相反的writer block。

attempt identity durable后发生的其他关闭性失败使用同一完整producer→`TERMINAL_PREPARED`→handoff→receipt顺序，`E01_EXECUTOR_OUTCOME`只能取`BLOCKED_AUTHORITY|BLOCKED_PERMISSION|BLOCKED_PLAN_AMBIGUITY|ABORTED_PROTOCOL`，必须有合法`block.code/evidence_refs`并调用`build-receipt-input --next-stage NONE`；JSON `next_stage_suggested`必须为null。不得写P13 terminal metric、不得运行finalizer、不得创建controller acceptance。主控分别映射到`PAUSED_AUTHORITY|PAUSED_PERMISSION|PAUSED_PLAN_AMBIGUITY|PAUSED_PROTOCOL`。若错误发生在pre-identity predecessor preflight，则本段禁止运行：直接停止且不创建attempt/receipt。

运行中的总守恒：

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
```

accepted finalization还必须验证`automated_mqm_items_v1`恰50个唯一supporting operand state：所有request-eligible item为`AVAILABLE`，所有fixed non-submission item与其P12 primary arm-seam state/commitment逐字一致；两类count之和为50。judge verdict或runtime不得回写这50个input operand state。

只有`NOT_SUBMITTED_EXTERNAL_BLOCK=0`且等式中的其他桶合计50，P13才可进入accepted-finalization。accepted stage必须证明50条`automated_mqm_items_v1` terminal states、50条accuracy handler items与50条fluency handler items全部唯一，即`50 states + 100 handler items`；每条handler分别引用同一slot的P12 primary state和P13 supporting state。任何pending、漏项、跨metric合并或重复项都使stage继续`BLOCKED_EXTERNAL`或`ABORTED_PROTOCOL`，不能以partial report推进。

请求计数另满足：

```text
base_requests_submitted = distinct logical IDs with base SUBMITTED_CONFIRMED or SUBMISSION_AMBIGUOUS
repair_requests_submitted = distinct logical IDs with repair SUBMITTED_CONFIRMED or SUBMISSION_AMBIGUOUS
base_requests_submitted <= base_request_cap
repair_requests_submitted <= repair_request_cap
total_requests_submitted = base_requests_submitted + repair_requests_submitted
```

accuracy与fluency共享同一 logical request ID；一次request绝不能双计。

## 11. 锁定匿名结果后才允许受控聚合

当且仅当50个slot均terminal、pending=0、request accounting通过时：

1. P12 已提供的`anonymous_request_items.lock.jsonl`保持只读；`mqm-auto run`只在50项全部 terminal 后原子、不可覆盖地物化唯一`anonymous_results.lock.jsonl`，覆盖每个 anonymous item的 validated response hash或 fixed-reason/runtime-failure terminal evidence。该文件完整 SHA-256固定为`pre_unblind_response_root_sha256`，并与 P05 contract hashes和budget lock hash一起锁定；
2. verifier确认网络 runner从未读取 sealed map/真实ledger，且匿名 packet无arm/real-ID leak；
3. 运行隔离finalizer。它可读取sealed map的精确路径和hash，仅做anonymous ID→真实canonical source seam/document/direction/arm恢复、验证25个`arm_neutral_seam_pair_key`与50个`arm_seam_operand_key`及第6节聚合；不接收网络权限，不能改item penalty/verdict/response，不能删不利项；
4. P13先构造immutable 50-slot exact join view：逐`arm_seam_operand_key`保存neutral key、arm、eligibility、P12 primary arm-seam state path/hash、P13 supporting automated-item state path/hash、evidence hash、key-contract hash，并分别保存accuracy/fluency两个`handler_item_key`引用；该view恰50个唯一arm key、25个neutral key且每个neutral key恰有historical/new各一。canonical `P13_items.jsonl`不能把两个metric合并：它必须恰100条`handler_item_result.v1`，每个arm key恰有accuracy/fluency各一条。final report/ledger同时记录pre-unblind response-root hash和sealed-map hash；P16只按neutral key验证跨臂配对，不重写P13 owner rows。

finalizer后每个handler按registry写`historical|new × document|direction|overall` terminal rows，`subtype_id=all`。每行的`measurement_method`始终独立固定为`AUTOMATED_LLM_JUDGE`，`claim_scope`始终独立固定为`UPSTREAM_ABSOLUTE`；无论成功或非成功都不得把二者改成`NONE`，也不得把它们拼进status字段。`execution_status/reason_code`只能由P02 `expected_result_predicate_matrix.v1.json`按顺序唯一选出：

1. 任何该stratum handler item为judge/runtime failure，或automated-judge provenance/contract字段非法：`FAILED/EVALUATOR_RUNTIME_ERROR`；canonical operand=`EXTRACTION_FAILED`本身不能冒充P13 runtime failure；
2. 某个 document-arm整体无 target operand：该document row=`NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE`；direction/overall仍只能对其他有值document做等权macro并报告coverage，若该聚合stratum没有任何可评分document，才同样写`NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE`；
3. 无可评分项且全因`MAPPING_UNRESOLVED/MULTIPLE_PLAUSIBLE/EXTRACTION_FAILED/NOT_ASSESSABLE`等canonical operand不可取得：按expected predicate写`NOT_EVALUABLE/OPERAND_MAPPING_UNRESOLVED`或更高优先级合法typed status，绝不能补0或自造reason；
4. 数值 denominator 为0，包括全部合法response为`NOT_SCORABLE`，或全部slot为`PAGE_MISSING/EXPECTED_TARGET_ITEM_MISSING`而没有自动 MQM operand：唯一合法终态为`NOT_APPLICABLE/NO_DENOMINATOR`；不得写0或另一个零分母reason；
5. 其余按第6节聚合：`execution_status=SUCCESS,reason_code=NONE,measurement_method=AUTOMATED_LLM_JUDGE,claim_scope=UPSTREAM_ABSOLUTE`。低分只写quality结果，不把metric改为FAILED。

特别地，成功行的reason必须是字面量`NONE`；不能写`SUCCESS/AUTOMATED_LLM_JUDGE/UPSTREAM_ABSOLUTE`这种混合三元字串。非成功行仍保留同一method/scope，只改变P02允许的status/reason。

## 12. 生产命令

```bash
E01_P13_ITEMS=".runtime/e01/$E01_BATCH_ID/candidates/mqm_auto/anonymous_request_items.lock.jsonl"
E01_P13_BUDGET=".runtime/e01/$E01_BATCH_ID/mqm-auto/evaluation_budget.lock.json"
E01_P13_ANON_RESULTS=".runtime/e01/$E01_BATCH_ID/mqm-auto/anonymous_results.lock.jsonl"
E01_P13_BLIND_MAP=".runtime/e01/$E01_BATCH_ID/blind/sealed_automated_mqm_map.json"

uv run --frozen --no-sync --project evaluation/e01 e01-eval mqm-auto plan \
  --items "$E01_P13_ITEMS" --out "$E01_P13_BUDGET"
uv run --frozen --no-sync --project evaluation/e01 e01-eval mqm-auto run \
  --batch-id "$E01_BATCH_ID" --items "$E01_P13_ITEMS" \
  --budget-lock "$E01_P13_BUDGET" --allow-network
uv run --frozen --no-sync --project evaluation/e01 e01-eval mqm-auto verify-run \
  --batch-id "$E01_BATCH_ID" --items "$E01_P13_ITEMS" \
  --budget-lock "$E01_P13_BUDGET" --require-fixed-universe
```

此处必须先按`verify-run`验证的canonical run status分支。`run_state=BLOCKED_EXTERNAL`时立即走第10节，绝不执行下一个代码块；只有`run_state=COMPLETE,pending=active=0,terminal=50`才执行：

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval mqm-auto finalize \
  --batch-id "$E01_BATCH_ID" --items "$E01_P13_ITEMS" \
  --budget-lock "$E01_P13_BUDGET" --unblind-map "$E01_P13_BLIND_MAP" \
  --require-all-anonymous-locked
```

以上四个 command names、参数和implementation hashes必须已经在 P05 handoff冻结。P05 已经是当前 batch 的已验收 owner stage；P13若发现命令缺失或hash不符，executor必须写`executor_outcome=ABORTED_PROTOCOL`的关闭receipt并停止，主控据此把当前batch标为`PAUSED_PROTOCOL`并向用户报告；不能回退、重开或改写P05，也不能现场补实现。只有用户明确授权全新 batch 后，才能从相应 owner stage重新构建。`plan`和`verify-run`负责50项exact join、request-schema验证与identity leak拒绝，P13不得再发明第五个生产命令。

## 13. 允许输出与禁止写入

```text
.runtime/e01/$E01_BATCH_ID/mqm-auto/raw/**
.runtime/e01/$E01_BATCH_ID/mqm-auto/cache/**
.runtime/e01/$E01_BATCH_ID/mqm-auto/requests/{anonymous_packet_id}/**
.runtime/e01/$E01_BATCH_ID/mqm-auto/run_status/{sequence_6_digit}.lock.json
.runtime/e01/$E01_BATCH_ID/mqm-auto/anonymous_results.lock.jsonl
.runtime/e01/$E01_BATCH_ID/mqm-auto/evaluation_budget.lock.json
evaluation/e01/reports/$E01_BATCH_ID/ledgers/P13_items.jsonl  # schema=handler_item_result.v1，恰100条（50 accuracy + 50 fluency）
evaluation/e01/reports/$E01_BATCH_ID/ledgers/P13_operand_states.jsonl  # automated_mqm_items_v1，恰50条
evaluation/e01/reports/$E01_BATCH_ID/ledgers/P13_metrics.jsonl
evaluation/e01/reports/$E01_BATCH_ID/automated_gpt4o_seam_mqm.json
$E01_ARTIFACT_INDEX
$E01_RECEIPT_INPUT
$E01_PRIOR_RECEIPT_INDEX
$E01_STAGE_HANDOFF
$E01_STAGE_RECEIPT
```

raw/cache/journal不提交 Git。只允许提交去敏的 final ledgers/report；禁止修改 P05合同、P10/P12 locks、sealed map、translation output、产品、prompt、schema、依赖或plan。final ledger不得包含API key、raw prompt/response全文或可逆的 blind secret。

## 14. 完成验收、handoff与receipt

只有以下全部成立才走accepted branch：50个anonymous slots terminal且pending=0；50条P13 supporting operand states与100条handler items均唯一terminal；两个P13 owner handler全部registry row keys均terminal；pre-unblind response root与map hash已锁；finalizer只做join/aggregation；request/token accounting通过；secret scan通过。随后提交去敏小型ledger/report，提交主题固定为`eval(e01): run anonymous automated GPT-4o seam MQM`，并以P02 journal producer绑定`HEAD_ADVANCED`。tracked HEAD固定后，必须使用`record-executor-test`实际运行下列检查，使用`build-artifact-index`逐项登记§13允许且实际存在的canonical outputs，使用`build-receipt-input --executor-outcome READY_FOR_VALIDATION --next-stage P14`生成input，再写绑定artifact index、receipt input与prior index路径/hash的`TERMINAL_PREPARED`；不得手写这三份JSON。然后执行：

READY、`BLOCKED_EXTERNAL`与其他blocked/aborted都必须执行下列同一producer闭环；第10节的语义分支不能替代这些命令。

```bash
: "${E01_EXECUTOR_OUTCOME:?}"; : "${E01_TERMINAL_SEQUENCE:?next six-digit journal sequence}"
E01_ATTEMPT_IDENTITY="$E01_STAGE_DIR/attempt_identity.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt-chain --tip-acceptance "$E01_PREV_ACCEPTANCE" --tip-acceptance-sha256 "$E01_PREV_ACCEPTANCE_SHA256" --from P01 --through P12 --rehash-all --out "$E01_PRIOR_RECEIPT_INDEX"
E01_ARTIFACT_SPECS=(--artifact-spec "p13_p05_contract|evaluation/e01/contracts/build/P05/build_manifest.lock.json|null|INTERNAL|application/json" --artifact-spec "p13_request_manifest|.runtime/e01/$E01_BATCH_ID/candidates/mqm_auto/manifest.lock.json|null|INTERNAL|application/json")
E01_INPUT_IDS=(--input-artifact-id p13_p05_contract --input-artifact-id p13_request_manifest); E01_OUTPUT_IDS=(); E01_TEST_ARGS=()
case "$E01_EXECUTOR_OUTCOME" in
  READY_FOR_VALIDATION)
    uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-executor-test --attempt-identity "$E01_ATTEMPT_IDENTITY" --command-id p13_accounting --argv-redacted-json "$(jq -cn --arg b "$E01_BATCH_ID" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","ledger","check-accounting","--batch-id",$b,"--stage","P13","--require-50-terminal"]')" --out "$E01_STAGE_DIR/tests/p13_accounting.json" -- uv run --frozen --no-sync --project evaluation/e01 e01-eval ledger check-accounting --batch-id "$E01_BATCH_ID" --stage P13 --require-50-terminal
    uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-executor-test --attempt-identity "$E01_ATTEMPT_IDENTITY" --command-id p13_secret_scan --argv-redacted-json "$(jq -cn --arg b "$E01_BATCH_ID" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","scan-secrets","--repo-root",".","--batch-id",$b,"--scope","mqm-auto","--include-runtime","--strict"]')" --out "$E01_STAGE_DIR/tests/p13_secret_scan.json" -- uv run --frozen --no-sync --project evaluation/e01 e01-eval control scan-secrets --repo-root . --batch-id "$E01_BATCH_ID" --scope mqm-auto --include-runtime --strict
    E01_TEST_ARGS=(--test-result "$E01_STAGE_DIR/tests/p13_accounting.json" --test-result "$E01_STAGE_DIR/tests/p13_secret_scan.json")
    E01_ARTIFACT_SPECS+=(--artifact-spec "p13_operand_states|evaluation/e01/reports/$E01_BATCH_ID/ledgers/P13_operand_states.jsonl|null|INTERNAL|application/x-ndjson" --artifact-spec "p13_items|evaluation/e01/reports/$E01_BATCH_ID/ledgers/P13_items.jsonl|null|INTERNAL|application/x-ndjson" --artifact-spec "p13_metrics|evaluation/e01/reports/$E01_BATCH_ID/ledgers/P13_metrics.jsonl|null|INTERNAL|application/x-ndjson" --artifact-spec "p13_report|evaluation/e01/reports/$E01_BATCH_ID/automated_gpt4o_seam_mqm.json|null|INTERNAL|application/json" --artifact-spec "p13_results_lock|.runtime/e01/$E01_BATCH_ID/mqm-auto/anonymous_results.lock.jsonl|null|RESTRICTED|application/x-ndjson")
    E01_OUTPUT_IDS=(--output-artifact-id p13_operand_states --output-artifact-id p13_items --output-artifact-id p13_metrics --output-artifact-id p13_report --output-artifact-id p13_results_lock); E01_RECEIPT_BRANCH=(--next-stage P14) ;;
  BLOCKED_EXTERNAL)
    : "${E01_BLOCK_CODE:?}"; : "${E01_BLOCK_EVIDENCE_REF:?}"; : "${E01_P13_RUN_STATUS:?canonical partial run-status path}"; : "${E01_P13_REQUEST_JOURNAL_MANIFEST:?canonical request-journal manifest path}"
    uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-executor-test --attempt-identity "$E01_ATTEMPT_IDENTITY" --command-id p13_block_state --argv-redacted-json "$(jq -cn --arg p "$E01_P13_RUN_STATUS" '["test","-f",$p]')" --out "$E01_STAGE_DIR/tests/p13_block_state.json" -- test -f "$E01_P13_RUN_STATUS"
    E01_TEST_ARGS=(--test-result "$E01_STAGE_DIR/tests/p13_block_state.json"); E01_ARTIFACT_SPECS+=(--artifact-spec "p13_run_status|$E01_P13_RUN_STATUS|null|INTERNAL|application/json" --artifact-spec "p13_request_journal|$E01_P13_REQUEST_JOURNAL_MANIFEST|null|RESTRICTED|application/json" --artifact-spec "p13_block_evidence|$E01_BLOCK_EVIDENCE_REF|null|INTERNAL|application/json"); E01_OUTPUT_IDS=(--output-artifact-id p13_run_status --output-artifact-id p13_request_journal --output-artifact-id p13_block_evidence); E01_RECEIPT_BRANCH=(--next-stage NONE --block-code "$E01_BLOCK_CODE" --block-evidence-ref "$E01_BLOCK_EVIDENCE_REF") ;;
  BLOCKED_AUTHORITY|BLOCKED_PERMISSION|BLOCKED_PLAN_AMBIGUITY|ABORTED_PROTOCOL)
    : "${E01_BLOCK_CODE:?}"; : "${E01_BLOCK_EVIDENCE_REF:?}"
    uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-executor-test --attempt-identity "$E01_ATTEMPT_IDENTITY" --command-id p13_block_evidence --argv-redacted-json "$(jq -cn --arg p "$E01_BLOCK_EVIDENCE_REF" '["test","-f",$p]')" --out "$E01_STAGE_DIR/tests/p13_block_evidence.json" -- test -f "$E01_BLOCK_EVIDENCE_REF"
    E01_TEST_ARGS=(--test-result "$E01_STAGE_DIR/tests/p13_block_evidence.json"); E01_ARTIFACT_SPECS+=(--artifact-spec "p13_block_evidence|$E01_BLOCK_EVIDENCE_REF|null|INTERNAL|application/json"); E01_OUTPUT_IDS=(--output-artifact-id p13_block_evidence); E01_RECEIPT_BRANCH=(--next-stage NONE --block-code "$E01_BLOCK_CODE" --block-evidence-ref "$E01_BLOCK_EVIDENCE_REF") ;;
  *) exit 64 ;;
esac
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-artifact-index --attempt-identity "$E01_ATTEMPT_IDENTITY" "${E01_ARTIFACT_SPECS[@]}" --out "$E01_ARTIFACT_INDEX"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-receipt-input --attempt-identity "$E01_ATTEMPT_IDENTITY" --executor-agent-id "$E01_EXECUTOR_AGENT_ID" --executor-outcome "$E01_EXECUTOR_OUTCOME" "${E01_TEST_ARGS[@]}" --invariant plan_hashes_unchanged=true --invariant branch_unchanged=true --invariant worktree_unchanged=true --invariant protected_hashes_unchanged=true --invariant stage_scope_respected=true --invariant next_stage_started=false "${E01_INPUT_IDS[@]}" "${E01_OUTPUT_IDS[@]}" "${E01_RECEIPT_BRANCH[@]}" --out "$E01_RECEIPT_INPUT"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-journal-payload --attempt-identity "$E01_ATTEMPT_IDENTITY" --event-type TERMINAL_PREPARED --evidence-ref "artifact_index=$E01_ARTIFACT_INDEX" --evidence-ref "receipt_input=$E01_RECEIPT_INPUT" --evidence-ref "prior_index=$E01_PRIOR_RECEIPT_INDEX" --out "$E01_STAGE_DIR/journal/payloads/terminal_prepared.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control append-stage-journal --attempt-identity "$E01_ATTEMPT_IDENTITY" --sequence "$E01_TERMINAL_SEQUENCE" --event-type TERMINAL_PREPARED --payload "$E01_STAGE_DIR/journal/payloads/terminal_prepared.json" --out "$E01_STAGE_DIR/journal/events/$E01_TERMINAL_SEQUENCE.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-handoff --stage P13 --batch-id "$E01_BATCH_ID" --attempt-id "$E01_ATTEMPT_ID" --artifact-index "$E01_ARTIFACT_INDEX" --out "$E01_STAGE_HANDOFF"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-receipt --stage P13 --batch-id "$E01_BATCH_ID" --attempt-id "$E01_ATTEMPT_ID" --plan "$E01_STAGE_PLAN" --accepted-head "$E01_ACCEPTED_HEAD" --receipt-input "$E01_RECEIPT_INPUT" --handoff "$E01_STAGE_HANDOFF" --prior-receipt-index "$E01_PRIOR_RECEIPT_INDEX" --out "$E01_STAGE_RECEIPT"
test "$(jq -e '.next_stage_suggested == null' "$E01_RECEIPT_INPUT")" = true || test "$E01_EXECUTOR_OUTCOME" = READY_FOR_VALIDATION
```

上述P05已冻结CLI的`--require-50-terminal`逐字表示50个anonymous/arm-seam **slots** terminal，不表示50条handler rows；该verifier必须同时断言`P13_operand_states.jsonl=50`、`P13_items.jsonl=100`、accuracy=50、fluency=50，并拒绝将两个metric合并为同一handler row。

`automated_gpt4o_seam_mqm.json`及其immutable runtime evidence必须记录：50-slot terminal partition、pending=0、两个handler全部row status、P05 contract hashes、P12 anonymous request-items/manifest hashes、`anonymous_results.lock.jsonl`的pre-unblind response-root SHA-256、sealed automated-MQM map hash、base/repair caps与actual counts、usage、actual-model集合和全部output hashes；artifact index/handoff逐项哈希绑定。`$E01_RECEIPT_INPUT`只能含P02 common schema字段，`invariants`恰为六个sealed booleans，禁止把前述事实扩展为receipt keys。执行 Agent只报告`READY_FOR_VALIDATION`，不能自称PASS。

## 15. 主控 durable 只读验收与 acceptance

主控不得裸跑验收命令后凭终端印象写acceptance。以下七个`command_id`是本计划唯一、顺序固定的验收集合；每条都必须由`record-controller-verifier`实际执行。executor不得调用本节四个controller writer。

```bash
export PYTHONDONTWRITEBYTECODE=1
export UV_NO_SYNC=1
: "${E01_ACCEPTED_HEAD:?主控提供P12 accepted HEAD}"
: "${E01_VERIFY_TMP:?主控提供repo外已存在临时目录}"
: "${E01_ACCEPTANCE_OUTCOME:?STAGE_ACCEPTED or STAGE_ACCEPTED_WITH_DATA_FAILURES}"
case "$E01_ACCEPTANCE_OUTCOME" in STAGE_ACCEPTED|STAGE_ACCEPTED_WITH_DATA_FAILURES) ;; *) exit 64;; esac
E01_REPO_ROOT="$(git rev-parse --show-toplevel)"
cd "$E01_REPO_ROOT"
E01_VERIFY_TMP="$(realpath "$E01_VERIFY_TMP")"
case "$E01_VERIFY_TMP" in "$E01_REPO_ROOT"|"$E01_REPO_ROOT"/*) exit 64;; esac
export TMPDIR="$E01_VERIFY_TMP"
export XDG_CACHE_HOME="$E01_VERIFY_TMP/xdg-cache"
export UV_CACHE_DIR="$E01_VERIFY_TMP/uv-cache"
E01_SCOPE_BASE_SHA="$E01_ACCEPTED_HEAD"
E01_STAGE_ID=P13
E01_STAGE_PLAN=plan/E01_13_GEMBA_MQM_RUN.md
E01_STAGE_RECEIPT=".runtime/e01/$E01_BATCH_ID/control/stages/P13/$E01_ATTEMPT_ID/receipt.json"
E01_STAGE_HANDOFF=".runtime/e01/$E01_BATCH_ID/control/stages/P13/$E01_ATTEMPT_ID/handoff_manifest.json"
E01_ATTEMPT_IDENTITY=".runtime/e01/$E01_BATCH_ID/control/stages/P13/$E01_ATTEMPT_ID/attempt_identity.json"
E01_HEAD_SHA="$(jq -er '.head_sha' "$E01_STAGE_RECEIPT")"
E01_P13_ITEMS=".runtime/e01/$E01_BATCH_ID/candidates/mqm_auto/anonymous_request_items.lock.jsonl"
E01_P13_BUDGET=".runtime/e01/$E01_BATCH_ID/mqm-auto/evaluation_budget.lock.json"
E01_VALIDATION_DIR=".runtime/e01/$E01_BATCH_ID/control/controller/validation/P13/$E01_ATTEMPT_ID"

uv run --frozen --no-sync --project evaluation/e01 e01-eval control begin-controller-validation \
  --batch-id "$E01_BATCH_ID" --stage P13 --attempt-id "$E01_ATTEMPT_ID" \
  --receipt "$E01_STAGE_RECEIPT" --handoff "$E01_STAGE_HANDOFF" \
  --expected-head "$E01_HEAD_SHA" --plan "$E01_STAGE_PLAN" \
  --expect-command p13_receipt_strict \
  --expect-command p13_handoff_rehash \
  --expect-command p13_git_scope \
  --expect-command p13_mqm_run \
  --expect-command p13_accounting \
  --expect-command p13_secret_scan \
  --expect-command p13_stage_journal \
  --out "$E01_VALIDATION_DIR/validation_intent.json"

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p13_receipt_strict \
  --argv-redacted-json "$(jq -cn --arg r "$E01_STAGE_RECEIPT" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-receipt","--receipt",$r,"--strict"]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p13_receipt_strict.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "$E01_STAGE_RECEIPT" --strict

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p13_handoff_rehash \
  --argv-redacted-json "$(jq -cn --arg r "$E01_STAGE_RECEIPT" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-handoff","--receipt",$r,"--rehash-all"]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p13_handoff_rehash.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "$E01_STAGE_RECEIPT" --rehash-all

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p13_git_scope \
  --argv-redacted-json "$(jq -cn --arg b "$E01_SCOPE_BASE_SHA" --arg h "$E01_HEAD_SHA" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-git-scope","--stage","P13","--base",$b,"--head",$h]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p13_git_scope.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-git-scope --stage P13 --base "$E01_SCOPE_BASE_SHA" --head "$E01_HEAD_SHA"

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p13_mqm_run \
  --argv-redacted-json "$(jq -cn --arg b "$E01_BATCH_ID" --arg i "$E01_P13_ITEMS" --arg l "$E01_P13_BUDGET" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","mqm-auto","verify-run","--batch-id",$b,"--items",$i,"--budget-lock",$l,"--require-fixed-universe"]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p13_mqm_run.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval mqm-auto verify-run --batch-id "$E01_BATCH_ID" --items "$E01_P13_ITEMS" --budget-lock "$E01_P13_BUDGET" --require-fixed-universe

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p13_accounting \
  --argv-redacted-json "$(jq -cn --arg b "$E01_BATCH_ID" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","ledger","check-accounting","--batch-id",$b,"--stage","P13","--require-50-terminal"]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p13_accounting.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval ledger check-accounting --batch-id "$E01_BATCH_ID" --stage P13 --require-50-terminal

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p13_secret_scan \
  --argv-redacted-json "$(jq -cn --arg b "$E01_BATCH_ID" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","scan-secrets","--repo-root",".","--batch-id",$b,"--scope","mqm-auto","--include-runtime","--strict"]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p13_secret_scan.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control scan-secrets --repo-root . --batch-id "$E01_BATCH_ID" --scope mqm-auto --include-runtime --strict

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p13_stage_journal \
  --argv-redacted-json "$(jq -cn --arg i "$E01_ATTEMPT_IDENTITY" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-stage-journal","--attempt-identity",$i,"--strict","--rehash-all"]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p13_stage_journal.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-stage-journal --attempt-identity "$E01_ATTEMPT_IDENTITY" --strict --rehash-all

uv run --frozen --no-sync --project evaluation/e01 e01-eval control seal-controller-verifier-index \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" \
  --results-dir "$E01_VALIDATION_DIR/verifier_results" \
  --out "$E01_VALIDATION_DIR/verifier_index.lock.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-controller-acceptance \
  --validation-intent "$E01_VALIDATION_DIR/validation_intent.json" \
  --verifier-index "$E01_VALIDATION_DIR/verifier_index.lock.json" \
  --acceptance-outcome "$E01_ACCEPTANCE_OUTCOME" \
  --out ".runtime/e01/$E01_BATCH_ID/control/controller/accepted/P13.json"
```

任一 pending external、缺terminal item、hash漂移、盲化泄漏、重复请求、超预算、非法response被计0、finalizer改写item verdict或非零verifier都拒绝seal。只有sealed index和acceptance writer成功后，主控才可开启P14。
