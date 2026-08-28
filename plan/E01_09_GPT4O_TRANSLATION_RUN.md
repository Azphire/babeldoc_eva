# P09 执行计划：12 份语料的 GPT-4o 单批运行

## 1. 角色、授权与唯一目标

本计划只供P09专用写入Agent `e01_p09_executor`执行。主控已经验收P08后才可创建并派发本Agent；执行者写receipt后停止，不得自行进入P10。

本阶段只运行 P08 已冻结的 secure launcher 和当前 HEAD 的官方 BabelDOC CLI。用户已一次性授权：在零付费预检通过后，按冻结顺序连续处理 12 份语料，不逐文档请求批准。翻译模型固定为 `gpt-4o`。每份语料最多产生一次 BabelDOC **进程启动**；一个进程可能产生多个远程请求和上游内部重试，因此本计划绝不声称远程 API exactly-once。

本阶段不得开发、修补或改配 evaluator、launcher、BabelDOC 产品代码、prompt、translator、layout、cache 或 retry。若冻结工具有 bug，executor写`ABORTED_PROTOCOL`关闭receipt并停止；只有主控可映射为`PAUSED_PROTOCOL`并报告。同一 batch 不得回写或覆盖已经验收的 P08 acceptance；只有用户明确授权全新 batch 后，主控才能在新 batch 中派发 owner stage 修复。

## 2. 固定输入、前置 receipt 与启动环境

### 2.1 主控必须提供的环境变量

主控派发时传以下非密钥值；用户在进程环境中单独提供 `OPENAI_API_KEY`：

```text
E01_REPO_ROOT                 仓库绝对路径
E01_BATCH_ID                  主控冻结并派发的本批次 ID
E01_STAGE_ID                  固定 `P09`
E01_ATTEMPT_ID                主控派发的精确 `attempt-NNN`
E01_ATTEMPT_MODE              `NEW|RESUME_OPEN|NEW_AFTER_DISPOSITION`
E01_DISPATCH_GENERATION       主控派发的六位连续 generation
E01_CONTROLLER_DISPOSITION    canonical disposition 路径或 `NONE`
E01_CONTROLLER_DISPOSITION_SHA256  disposition SHA-256 或 `NONE`
E01_ACCEPTED_HEAD             P08 主控验收的逻辑前驱 HEAD SHA
E01_BASE_SHA                  本次dispatch瞬间的current HEAD；恢复时可晚于accepted head
E01_STAGE_PLAN                固定 `plan/E01_09_GPT4O_TRANSLATION_RUN.md`
E01_EXECUTOR_AGENT_ID         当前P09 executor真实Agent ID
E01_PREV_ACCEPTANCE           主控已验收 P08 acceptance 的精确路径
E01_PREV_ACCEPTANCE_SHA256    上述 acceptance 的主控重算 SHA-256
E01_PREV_RECEIPT              同一 P08 attempt receipt 的精确路径
E01_PREV_RECEIPT_SHA256       上述 receipt 的主控重算 SHA-256
E01_PREV_HANDOFF              同一 P08 attempt handoff 的精确路径
E01_PREV_HANDOFF_SHA256       上述 handoff 的主控重算 SHA-256
E01_PREV_ATTEMPT_ID           精确 `attempt-NNN`
```

执行者先在 Bash 中运行以下校验。命令不得打印 `OPENAI_API_KEY`：

```bash
set -euo pipefail
: "${E01_REPO_ROOT:?missing E01_REPO_ROOT}"
: "${E01_BATCH_ID:?missing E01_BATCH_ID}"
: "${E01_STAGE_ID:?missing E01_STAGE_ID}"
: "${E01_ATTEMPT_ID:?missing E01_ATTEMPT_ID}"
: "${E01_ATTEMPT_MODE:?missing E01_ATTEMPT_MODE}"
: "${E01_DISPATCH_GENERATION:?missing E01_DISPATCH_GENERATION}"
: "${E01_CONTROLLER_DISPOSITION:?missing E01_CONTROLLER_DISPOSITION}"
: "${E01_CONTROLLER_DISPOSITION_SHA256:?missing E01_CONTROLLER_DISPOSITION_SHA256}"
: "${E01_ACCEPTED_HEAD:?missing E01_ACCEPTED_HEAD}"
: "${E01_BASE_SHA:?missing E01_BASE_SHA}"
: "${E01_STAGE_PLAN:?missing E01_STAGE_PLAN}"
: "${E01_EXECUTOR_AGENT_ID:?missing E01_EXECUTOR_AGENT_ID}"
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
case "$E01_DISPATCH_GENERATION" in [0-9][0-9][0-9][0-9][0-9][0-9]) ;; *) exit 64;; esac
case "$E01_PREV_ATTEMPT_ID" in attempt-[0-9][0-9][0-9]) ;; *) exit 64;; esac
test "$E01_STAGE_ID" = "P09"
test "$E01_STAGE_PLAN" = "plan/E01_09_GPT4O_TRANSLATION_RUN.md"
E01_STAGE_DIR=".runtime/e01/$E01_BATCH_ID/control/stages/$E01_STAGE_ID/$E01_ATTEMPT_ID"
cd "$E01_REPO_ROOT"
test "$(git rev-parse --show-toplevel)" = "$E01_REPO_ROOT"
git cat-file -e "${E01_ACCEPTED_HEAD}^{commit}"
git cat-file -e "${E01_BASE_SHA}^{commit}"
test "$(git rev-parse HEAD)" = "$E01_BASE_SHA"
git merge-base --is-ancestor "$E01_ACCEPTED_HEAD" "$E01_BASE_SHA"

# attempt 创建前唯一 predecessor preflight；失败时直接停止且不写 P09 receipt。
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-accepted-predecessor \
  --acceptance "$E01_PREV_ACCEPTANCE" --acceptance-sha256 "$E01_PREV_ACCEPTANCE_SHA256" \
  --receipt "$E01_PREV_RECEIPT" --receipt-sha256 "$E01_PREV_RECEIPT_SHA256" \
  --handoff "$E01_PREV_HANDOFF" --handoff-sha256 "$E01_PREV_HANDOFF_SHA256" \
  --attempt-id "$E01_PREV_ATTEMPT_ID" --expected-stage P08 \
  --batch-id "$E01_BATCH_ID" --accepted-head "$E01_ACCEPTED_HEAD" --strict
test "$(uv run --frozen --no-sync --project evaluation/e01 e01-eval control accepted-head --acceptance "$E01_PREV_ACCEPTANCE")" = "$E01_ACCEPTED_HEAD"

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
if [ -z "${OPENAI_API_KEY+x}" ] || [ -z "${OPENAI_API_KEY}" ]; then
  # 不打印值、不创建launch intent、不写receipt；保持open attempt，按第11节等待RESUME_OPEN。
  exit 0
fi
E01_P09_DIR="$E01_STAGE_DIR"
E01_P08_RECEIPT="$E01_PREV_RECEIPT"
E01_P08_HANDOFF="$E01_PREV_HANDOFF"
E01_P09_RECEIPT="$E01_P09_DIR/receipt.json"
E01_P09_HANDOFF="$E01_P09_DIR/handoff_manifest.json"
E01_ARTIFACT_INDEX="$E01_STAGE_DIR/artifact_index.json"
E01_RECEIPT_INPUT="$E01_STAGE_DIR/receipt_write_input.json"
E01_PRIOR_RECEIPT_INDEX="$E01_STAGE_DIR/prior_accepted_receipts.json"
E01_BATCH_STATUS=".runtime/e01/$E01_BATCH_ID/translation/batch_status.json"
E01_LAUNCH_ACCOUNTING="evaluation/e01/reports/$E01_BATCH_ID/launch_accounting.lock.json"
E01_TRANSLATION_SUMMARY="evaluation/e01/reports/$E01_BATCH_ID/translation_run_summary.json"
test -f "$E01_P08_RECEIPT"
test -f "$E01_P08_HANDOFF"
```

acceptance/receipt/handoff三条路径、三个SHA-256与attempt ID必须绑定同一P08 attempt；所有控制变量只接受主控显式派发。P08 preflight失败发生在identity前，由主控报告`PAUSED_PROTOCOL`，不得建attempt/receipt。`NEW`要求accepted=base=current；`NEW_AFTER_DISPOSITION`要求base=current=关闭P09 receipt HEAD而accepted保持P08锚点；`RESUME_OPEN`要求同一未关闭attempt下一generation、base=current且journal证明origin descendant。禁止扫描目录、取最大编号、mtime或latest。API key缺失发生在identity后但任何launch intent之前，因此保持attempt open、不写receipt；用户补齐环境后主控向同一Agent派发`RESUME_OPEN`，不能由shell错误关闭或另起样本。

### 2.2 必须存在且只读的锁

```text
evaluation/e01/frozen/audit/batch_identity.lock.json
evaluation/e01/frozen/audit/product_tree.lock.json
evaluation/e01/frozen/audit/source_manifest.lock.json
evaluation/e01/frozen/audit/annotation_inventory.lock.json
evaluation/e01/frozen/audit/historical_artifacts.lock.json
evaluation/e01/frozen/audit/upstream_capabilities.lock.json
evaluation/e01/frozen/source/evaluation_freeze.lock.json
evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json
evaluation/e01/frozen/run/run_manifest.lock.json
evaluation/e01/contracts/translation_run_contract.v1.json
```

### 2.3 开始前的独立重哈希

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "$E01_P08_RECEIPT" --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "$E01_P08_RECEIPT" --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt-chain --tip-acceptance "$E01_PREV_ACCEPTANCE" --tip-acceptance-sha256 "$E01_PREV_ACCEPTANCE_SHA256" --from P01 --through P08 --rehash-all --out "$E01_PRIOR_RECEIPT_INDEX"
test -f "$E01_PRIOR_RECEIPT_INDEX"
uv run --frozen --no-sync --project evaluation/e01 e01-eval contracts verify-evaluator-bundle --bundle evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json --rehash-all --expected-handlers 81
uv run --frozen --no-sync --project evaluation/e01 e01-eval source-freeze verify --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" --deny-target-access --rehash-all --strict
PYTHONDONTWRITEBYTECODE=1 python -B evaluation/e01/bootstrap/verify_p01.py --repo-root "$E01_REPO_ROOT" --strict --rehash-all
```

先以P02 journal写`PREDECESSOR_VERIFIED`绑定P08三件套和prior-chain hash；每个真实启动必须在launcher durable launch intent之外，再用stage journal的`PAID_REQUEST_INTENT/PAID_REQUEST_RESULT`绑定sample request key及launcher intent/result hash，不复制密钥或自由文本。这组公共命令重哈希 evaluator bundle、source freeze、产品、语料、标注和历史产物，不检查 formal intent 数。P08 已执行并 sealed 唯一有写入的 offline preflight；P09 只运行只读 `verify-preflight`，不能重新生成/覆盖 preflight artifact，也不能用当下已有合法 intent 否定 P08 时点的 `formal_intents=0` 证据。

## 3. 固定运行表

| 顺序 | source | 方向 | 页数 | 人工 glossary 行数 |
| ---: | --- | --- | ---: | ---: |
| 1 | `Courier-en.pdf` | en→zh | 8 | 14 |
| 2 | `Vogue-en.pdf` | en→zh | 3 | 0 |
| 3 | `CERNCourier-en.pdf` | en→zh | 4 | 0 |
| 4 | `AramcoWorld-en-v2.pdf` | en→zh | 9 | 0 |
| 5 | `FD-en-v2.pdf` | en→zh | 9 | 5 |
| 6 | `Courier-zh.pdf` | zh→en | 8 | 0 |
| 7 | `HuaweiTech-zh.pdf` | zh→en | 6 | 9 |
| 8 | `ABB-zh.pdf` | zh→en | 9 | 1 |
| 9 | `bull-zh.pdf` | zh→en | 9 | 11 |
| 10 | `fd-zh.pdf` | zh→en | 6 | 46 |
| 11 | `ITU-zh.pdf` | zh→en | 8 | 11 |
| 12 | `WIPO-zh.pdf` | zh→en | 6 | 10 |

source SHA、方向、argv digest、glossary path/hash、output/working path只能取自 `evaluation/e01/frozen/run/run_manifest.lock.json`。表格仅用于核对，不得覆盖锁。

12份 source 均来自仓库内 `examples/ci`；人工术语的原始 authority 位于仓库根的 `reviews/`、`corpus/`，但本阶段只使用 P07 已冻结并由 run manifest引用的 glossary CSV/hash，不得临时重读原始标注后改写运行输入。

## 4. 首次启动与恢复状态机

### 4.1 先分类，不猜测

执行以下 P08 已验收命令：

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval translate status --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID"
jq -e '.schema_version == "e01.translation_batch_status.v1" and (.control_state | type == "string")' "$E01_BATCH_STATUS" >/dev/null
```

对 12 行分别读取持久 journal/intent/process evidence，不能以目录是否非空猜测。分成：

```text
NO_INTENT
INTENT_NO_PROVABLE_SPAWN
SPAWN_ACTIVE
SPAWN_TERMINATED
```

### 4.2 真正首次启动

仅当 12 行全部为 `NO_INTENT`，运行一次：

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval translate verify-preflight --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" --rehash-all --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval translate run --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" --allow-network
jq -er '.control_state' "$E01_BATCH_STATUS"
```

`run` 严格按 manifest 顺序循环，但只能在当前 sample 全部验证完成、确认 shared external stop 未成立后 JIT 创建当前 intent。intent 后必须严格执行 P08 冻结的唯一序列 `fsync intent -> append+fsync STARTING -> Popen`，期间不得插入其他验证或副作用。不能在入口预建 12 个 intent。`run` 对 `ACTIVE`、`PAUSED_EXTERNAL`、`PAUSED_NO_SPAWN` 或已 spawn data failure 这些预期状态返回 0，并把分支事实写入 `$E01_BATCH_STATUS`；非零只表示 usage/protocol/internal fault，因此 `set -e` 不会吞掉可恢复状态。

### 4.3 同批恢复

只要任一行已有合法 intent，就不得再次运行首次 `run`。恢复必须按以下次序：

1. 运行下列 P08 冻结命令，依据 PID、create time 和 start token 重新附着并协调所有 `SPAWN_ACTIVE` 行；持续观察原进程，不重启；

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval translate attach-reconcile --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID"
jq -er '.control_state' "$E01_BATCH_STATUS"
uv run --frozen --no-sync --project evaluation/e01 e01-eval translate resume-active --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID"
jq -er '.control_state' "$E01_BATCH_STATUS"
uv run --frozen --no-sync --project evaluation/e01 e01-eval translate status --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID"
jq -er '.control_state' "$E01_BATCH_STATUS"
```

2. 每条命令后读取 `$E01_BATCH_STATUS`，不用 exit code 猜业务状态。对 `INTENT_NO_PROVABLE_SPAWN` 做 P08 协议裁定；无法证明未启动时固定为 `START_AMBIGUOUS`，暂停剩余批次；已经明确 `process_spawn_count=0` 的 durable-intent failure 固定为 `PAUSED_NO_SPAWN`，同样阻止 P10，不能删 intent 或 respawn；任何 ambiguity、no-spawn blocked 或 live active 未协调完毕时禁止运行下一条启动命令；
3. 已启动且已经终止的行只做验收，不重启；
4. 只有没有 ambiguity/no-spawn blocked、shared external stop 已解除，且状态仍为 `NO_INTENT` 的行才可由下列命令首次启动；该命令同样逐行 JIT intent，绝不预建剩余 intent：

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval translate resume-not-started --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" --allow-network
jq -er '.control_state' "$E01_BATCH_STATUS"
```

`resume-not-started` 必须复核 owner batch、run-manifest hash 与 output path，并跳过所有已有 intent 的行。有效的旧 intent 是恢复证据，不是批次拒绝理由。

## 5. 运行中规则

- 严格按冻结 manifest 顺序，一次只启动一个文档；
- 每个 sample 至多一个 durable intent 和一个 BabelDOC process spawn；intent 只能 JIT 创建，之后只允许一条 durable `STARTING` journal append，再立即 `Popen`，不能预建后续行；
- 不设置 600 秒或其他 document/batch wall-clock timeout；每 30–60 秒写 journal；
- controller 或 Agent turn 中断后 attach 原进程，不 kill/relaunch；
- sample-local exception 或非零退出记 started-terminal failure，然后继续尚无 intent 的后续行；
- 401/403、quota、billing、model access 等共享外部阻塞必须在下一行 intent 创建前停止循环，所有剩余行保持无 intent；已经启动的行仍按其真实终态记账；
- durable intent 后却明确 `process_spawn_count=0` 的行是 batch blocker，不是可进入 P10 的 data failure；
- intent 与 spawn 间无法消歧时停止所有新启动，绝不自动重跑该行；
- 不新增外层 API retry；上游内部 retry保持原样；
- 不复用历史翻译 cache，不覆盖 `examples/ci/output_baseline`；
- 不改变 qps、workers、prompt、temperature、fallback、layout、debug 或 endpoint；
- 密钥只存在于 P08 bridge 的受控进程内，不进入 argv、manifest、receipt、日志或 Git。

## 6. 每份语料的 output acceptance

每个已启动进程终止后，使用 P08 冻结 acceptance，记录：

```text
sample_id / intent_hash / spawn_count / pid_start_token
process_started_at / process_terminated_at / exit evidence
PDF state/path/hash/page count/boxes/text-layer summary
working/tracking state/path/hash/schema status
glossary loader count / auto-glossary state / cache state
native request/model usage evidence availability
secret scan result
process_spawn_outcome / output_acceptance_outcome / reason_code
```

`exit_code=0`不能替代PDF acceptance；历史PDF不能填补新臂缺失。run manifest中的`expected_tracking_capability`只能是`SUPPORTED_REQUIRED|UNSUPPORTED_CAPABILITY_ABSENT`：前者缺sidecar是独立required-evidence failure，后者无sidecar是合法capability-absent事实且不影响PDF成功；不能把单次文件缺失推断成能力缺失，也不能伪造成存在。

## 7. 12 行 process-spawn accounting 与批次状态

每行必须且只能有一个 `process_spawn_outcome`：

```text
NO_SPAWN_PREFLIGHT_REJECTED
NO_SPAWN_EXTERNAL_BLOCKED
NO_SPAWN_PROTOCOL_BLOCKED
SPAWN_AMBIGUOUS_AFTER_INTENT
SPAWN_ACTIVE_ATTACHED
SPAWN_TERMINATED_OUTPUT_VALID
SPAWN_TERMINATED_OUTPUT_INVALID
SPAWN_TERMINATED_PROCESS_FAILED
SPAWN_TERMINATED_EXTERNAL_BLOCKED
```

`process_spawn_outcome` 是不改写 P08 journal 的派生 summary 字段：`SUCCEEDED→SPAWN_TERMINATED_OUTPUT_VALID`；有 spawn 的 `TERMINAL_FAILED` 按 acceptance 分成 output-invalid/process-failed；有 spawn 的 `BLOCKED_EXTERNAL→SPAWN_TERMINATED_EXTERNAL_BLOCKED`；`spawn_count=0` 的明确 external state 为 `NO_SPAWN_EXTERNAL_BLOCKED`；`START_AMBIGUOUS→SPAWN_AMBIGUOUS_AFTER_INTENT`；live child→`SPAWN_ACTIVE_ATTACHED`。`NO_SPAWN_*`、`SPAWN_TERMINATED_*` 和三类终态 `SUCCEEDED|TERMINAL_FAILED|BLOCKED_EXTERNAL` 必须分别记账；不得把未启动写成已启动后失败。`SPAWN_ACTIVE_ATTACHED` 不是终态。定义：

```text
launch_accounting_complete:
  12 行都有非 active 的合法 process_spawn_outcome

attempt_complete:
  12 行均 process_spawn_count == 1
  12 行均处于无歧义 terminal state SUCCEEDED | TERMINAL_FAILED | BLOCKED_EXTERNAL
  不存在 no-spawn、START_AMBIGUOUS、active 或 unattempted row，且全批无重复启动

protocol_valid:
  run manifest、owner、journal链、schema、at-most-once、保护哈希与secret accounting全部合法
  不存在重复spawn、篡改、未登记路径或控制协议错误

run_valid:
  attempt_complete = true
  protocol_valid = true
  12 行均为 SPAWN_TERMINATED_OUTPUT_VALID
  12 份新 PDF 都通过 P08 acceptance
```

主控可接受的 P09 结论：

- `STAGE_ACCEPTED`：`attempt_complete=true`、`protocol_valid=true` 且 `run_valid=true`；
- `STAGE_ACCEPTED_WITH_DATA_FAILURES`：`attempt_complete=true`、`protocol_valid=true`，但存在**已经实际 spawn 一次**的 terminal output/process/external failure 或 output invalid；可进入 P10 对 missing 结果完整记账，最终不能是 experiment pass；
- `PAUSED_EXTERNAL`：shared external stop 后存在无 intent 的余下行，必须解除阻塞并恢复同批，直到这些行都各 spawn 一次并终止后再验收；
- 任一 durable intent 对应 `process_spawn_count=0` 时，禁止发明额外executor状态。若冻结reason明确为账户/额度/模型/网络等外部原因，executor outcome=`BLOCKED_EXTERNAL`、主控结论=`PAUSED_EXTERNAL`；若为文件/进程权限，outcome=`BLOCKED_PERMISSION`、结论=`PAUSED_PERMISSION`；其余Popen/environment/launcher原因或reason无法唯一分类时outcome=`ABORTED_PROTOCOL`、结论=`PAUSED_PROTOCOL`。三者都必须写关闭receipt，`attempt_complete=false`且不得开启P10；
- `PAUSED_PROTOCOL`：`protocol_valid=false`，或存在 `START_AMBIGUOUS`、重复 spawn、manifest/owner 漂移或未终止 active 行。

即使 12 行都有 summary outcome，`launch_accounting_complete` 也不能替代 `attempt_complete`；任何 `NO_SPAWN_*`、无 intent、active 或 ambiguity 都使 attempt 不完整。只有 12/12 各实际 spawn 一次且 terminal 无歧义才允许 P10；即使 `attempt_complete=true`，也不能替代 `run_valid`。

## 8. 工具与 fork 策略

- P08 secure launcher/journal/attach/acceptance的immutable object `tool_strategy=NEW_IMPLEMENTATION`保持不变；P09只记录`stage_action=EXECUTE_FROZEN_IMPLEMENTATION`并运行P08 handoff中哈希锁定的实现，不fork、不复制、不补丁；
- `babeldoc.main.cli()`及BabelDOC translator/prompt/cache/retry/layout的object `tool_strategy=REUSE_UNCHANGED`；P09 `stage_action=CALL_UNCHANGED`，不fork、不复制、不monkeypatch，且只由上述P08 launcher调用一次/文档；
- 不创建脚本、不替换 SDK、不临时增加 retry；
- 本阶段不创建任何 reviewer Agent，也不调用自动评价模型。

stage action必须引用P02 immutable object ID和evidence refs；“执行已冻结实现”不能被写成新的`REUSE_UNCHANGED` tool strategy。

## 9. 允许写入与保护边界

允许：

```text
examples/ci/output_gpt4o_terms_once_v1/**
.runtime/e01/$E01_BATCH_ID/translation/**
evaluation/e01/reports/$E01_BATCH_ID/launch_accounting.lock.json
evaluation/e01/reports/$E01_BATCH_ID/translation_run_summary.json
$E01_P09_RECEIPT
$E01_P09_HANDOFF
$E01_ARTIFACT_INDEX
$E01_RECEIPT_INPUT
$E01_PRIOR_RECEIPT_INDEX
```

这些含 `$E01_BATCH_ID` 的行表示前文已验证环境变量解析出的准确路径，不允许字面创建美元符号目录。

禁止修改任何 tracked 产品文件、evaluator/contract/plan、source、annotation、historical baseline、frozen manifest 或 root 配置。允许提交的 tracked 内容仅为去敏小型 run summary/ledger；PDF、working、raw logs、tracking 与 secret 相关内容不提交。

每份结束和全批结束都扫描 argv evidence、日志、errors、journal、summary、tracking 与 Git diff。报告只写命中计数和文件，不回显密钥。保护哈希变化时 `ABORTED_PROTOCOL`，执行者不自动 revert。

## 10. 执行者验收

执行者完成后运行：

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval translate status --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID"
uv run --frozen --no-sync --project evaluation/e01 e01-eval translate verify-batch --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" --expected-samples 12 --max-spawns-per-sample 1
uv run --frozen --no-sync --project evaluation/e01 e01-eval contracts verify-evaluator-bundle --bundle evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json --rehash-all --expected-handlers 81
uv run --frozen --no-sync --project evaluation/e01 e01-eval source-freeze verify --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" --deny-target-access --rehash-all --strict
PYTHONDONTWRITEBYTECODE=1 python -B evaluation/e01/bootstrap/verify_p01.py --repo-root "$E01_REPO_ROOT" --strict --rehash-all
```

P08 的 `verify-batch` 必须包含 persisted secret scan 和 product/source/annotation/historical acceptance；不得另调用未冻结的临时 scanner。

`status/run/attach/resume/verify-batch` 的退出语义固定为：预期 active、paused、no-spawn blocked 或已 spawn data failure 都返回 0 并写 durable `$E01_BATCH_STATUS`；只有 usage/protocol/internal fault 非零。executor 必须读取 JSON 分支：

- 若 `protocol_valid=false`、`START_AMBIGUOUS` 或 duplicate spawn，停止为 protocol blocker；
- 若存在 active，继续 attach/wait 原 child；
- 若 shared external stop 后仍有 no-intent 行，停止新 intent，保留同批恢复；
- 若任一 durable-intent row 的 `process_spawn_count=0`，按第7节冻结映射写`BLOCKED_EXTERNAL|BLOCKED_PERMISSION|ABORTED_PROTOCOL`之一，`next_stage_suggested=null`，不得写P10 suggestion；
- 只有 `attempt_complete=true`、12 行 `process_spawn_count==1`、12 行 terminal 无歧义时，才执行：

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval translate seal-accounting \
  --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" \
  --out-accounting "$E01_LAUNCH_ACCOUNTING" --out-summary "$E01_TRANSLATION_SUMMARY"
test -f "$E01_LAUNCH_ACCOUNTING" && test -f "$E01_TRANSLATION_SUMMARY"
```

`run_valid` 必须独立读取；它只区分 12份输出全通过与已 spawn 后 data failures，不影响上述 P10 进入门槛。

## 11. Receipt、handoff 与停止

只有`attempt_complete=true`时才seal `$E01_LAUNCH_ACCOUNTING` 与 `$E01_TRANSLATION_SUMMARY`，并以 `eval(e01): record GPT-4o upstream translation batch` 提交允许的去敏小型 summary/ledger；此后不得再改变 tracked HEAD。raw output与日志不提交。

receipt分支必须唯一：

- live child，或shared external stop发生在下一行intent创建前且所有未运行行仍无intent：保持当前attempt open，不写receipt，返回canonical `$E01_BATCH_STATUS` path/hash；主控只能对同一Agent派发`RESUME_OPEN`；
- durable intent且`process_spawn_count=0`：该batch因不可删除intent和at-most-once合同不能再达到12/12，按第7节映射写`BLOCKED_EXTERNAL`、`BLOCKED_PERMISSION`或`ABORTED_PROTOCOL`关闭receipt；handoff锁定`$E01_BATCH_STATUS`及其hash，`next_stage_suggested=null`。主控映射为对应`PAUSED_*`并向用户报告；解除原因后只能由用户授权全新batch，不能用同batchdisposition假装补跑；
- `START_AMBIGUOUS`、重复spawn、owner/manifest/journal漂移：写`ABORTED_PROTOCOL`关闭receipt，handoff锁定状态证据，主控映射`PAUSED_PROTOCOL`；
- 只有`attempt_complete=true && protocol_valid=true`才写`READY_FOR_VALIDATION` receipt并进入P09 acceptance流程。

`$E01_PRIOR_RECEIPT_INDEX`已由第2.3节receipt-chain verifier原子生成，包含P01–P08 receipt与controller acceptance path/hash，必须原样重哈希使用，禁止重写。所有canonical inputs只由P02 producer创建：

- READY：artifact index必须含`launch_accounting`和`translation_run_summary`；`build-receipt-input`固定`executor_outcome=READY_FOR_VALIDATION --next-stage P10`。
- durable-intent/no-spawn、`START_AMBIGUOUS`、duplicate或协议失败的关闭分支：artifact index至少含正式producer原子写出的`batch_status`及触发分支的`record-executor-test`结果；`build-receipt-input`固定第7节映射出的`BLOCKED_EXTERNAL|BLOCKED_PERMISSION|ABORTED_PROTOCOL`、`--next-stage NONE`、block code及evidence ref，JSON中必须是`next_stage_suggested=null`。

关闭分支的完整producer形状如下；不得手写artifact index、receipt input或所谓blocked summary：

下面五个`E01_*_UNCHANGED/RESPECTED`值必须由canonical test result投影为字面量`true|false`，不能为了闭环一律填true。

```bash
E01_BLOCK_EVIDENCE="$E01_BATCH_STATUS"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-artifact-index \
  --attempt-identity "$E01_STAGE_DIR/attempt_identity.json" \
  --artifact-spec "batch_status|${E01_BLOCK_EVIDENCE}|e01.translation_batch_status.v1|INTERNAL|application/json" \
  --out "$E01_ARTIFACT_INDEX"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-receipt-input \
  --attempt-identity "$E01_STAGE_DIR/attempt_identity.json" \
  --executor-agent-id "$E01_EXECUTOR_AGENT_ID" \
  --executor-outcome "$E01_EXECUTOR_OUTCOME" \
  --test-result "$E01_BLOCK_TEST_RESULT" \
  --invariant "plan_hashes_unchanged=${E01_PLAN_HASHES_UNCHANGED}" --invariant "branch_unchanged=${E01_BRANCH_UNCHANGED}" \
  --invariant "worktree_unchanged=${E01_WORKTREE_UNCHANGED}" --invariant "protected_hashes_unchanged=${E01_PROTECTED_HASHES_UNCHANGED}" \
  --invariant "stage_scope_respected=${E01_STAGE_SCOPE_RESPECTED}" --invariant next_stage_started=false \
  --output-artifact-id batch_status --next-stage NONE \
  --block-code "$E01_BLOCK_CODE" --block-evidence-ref "$E01_BLOCK_EVIDENCE" \
  --out "$E01_RECEIPT_INPUT"
```

每个sample launch前后已写`PAID_REQUEST_INTENT/PAID_REQUEST_RESULT`；commit若存在，用`HEAD_ADVANCED`绑定完整commit路径。READY或关闭分支在receipt前都必须以`TERMINAL_PREPARED`绑定artifact index、receipt input和prior index hash。只有live child、尚有无intent余项的shared external pause或其他明确可恢复的open状态不写terminal/receipt，等待`RESUME_OPEN`。完成后只用P02冻结writer：

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-handoff --stage "$E01_STAGE_ID" --batch-id "$E01_BATCH_ID" --attempt-id "$E01_ATTEMPT_ID" --artifact-index "$E01_ARTIFACT_INDEX" --out "$E01_STAGE_DIR/handoff_manifest.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-receipt --stage "$E01_STAGE_ID" --batch-id "$E01_BATCH_ID" --attempt-id "$E01_ATTEMPT_ID" --plan "$E01_STAGE_PLAN" --accepted-head "$E01_ACCEPTED_HEAD" --receipt-input "$E01_RECEIPT_INPUT" --handoff "$E01_STAGE_DIR/handoff_manifest.json" --prior-receipt-index "$E01_PRIOR_RECEIPT_INDEX" --out "$E01_STAGE_DIR/receipt.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "$E01_STAGE_DIR/receipt.json" --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "$E01_STAGE_DIR/receipt.json" --rehash-all
```

receipt精确写入`$E01_P09_RECEIPT`，handoff精确写入`$E01_P09_HANDOFF`。READY分支的逐行intent/spawn/terminal/output facts、counts、`attempt_complete`、`protocol_valid`、`run_valid`和reason codes只存在于handoff索引的immutable`$E01_LAUNCH_ACCOUNTING`；blocked/aborted分支不伪造sealed accounting，只引用canonical`$E01_BATCH_STATUS`。receipt六个invariants之外不得加入launch专用字段。executor写完任何receipt后立即停止，不得写`PAUSED_*`、向用户作控制结论或启动P10；只有READY且controller accepted的P09才可能开启P10。

## 12. 主控验收

主控只能在 canonical validation intent 中执行验收。`E01_ACCEPTANCE_OUTCOME` 由已封存的 launch accounting 唯一决定：12 行均为 `SUCCEEDED` 时取 `STAGE_ACCEPTED`；只要存在已启动后的 `TERMINAL_FAILED|BLOCKED_EXTERNAL` 且 protocol/accounting 仍完整，取 `STAGE_ACCEPTED_WITH_DATA_FAILURES`；其他状态不得创建 acceptance。以下八个 literal command ID 必须全部以 exit 0 封存：

```bash
E01_P09_ACCEPTED_HEAD_SHA="$(jq -er '.accepted_head_sha | select(test("^[0-9a-f]{40}$"))' "$E01_P09_RECEIPT")"
E01_P09_HEAD_SHA="$(jq -er '.head_sha | select(test("^[0-9a-f]{40}$"))' "$E01_P09_RECEIPT")"
test "$E01_P09_ACCEPTED_HEAD_SHA" = "$E01_ACCEPTED_HEAD"
E01_RECEIPT="$E01_P09_RECEIPT"
E01_HANDOFF="$E01_P09_HANDOFF"
E01_HEAD_SHA="$E01_P09_HEAD_SHA"
E01_VALIDATION_DIR=".runtime/e01/$E01_BATCH_ID/control/controller/validation/P09/$E01_ATTEMPT_ID"
if jq -e '[.rows[] | select(.terminal_state != "SUCCEEDED")] | length == 0' "$E01_LAUNCH_ACCOUNTING" >/dev/null; then
  E01_ACCEPTANCE_OUTCOME=STAGE_ACCEPTED
else
  E01_ACCEPTANCE_OUTCOME=STAGE_ACCEPTED_WITH_DATA_FAILURES
fi

uv run --frozen --no-sync --project evaluation/e01 e01-eval control begin-controller-validation \
  --batch-id "$E01_BATCH_ID" --stage P09 --attempt-id "$E01_ATTEMPT_ID" \
  --receipt "$E01_RECEIPT" --handoff "$E01_HANDOFF" \
  --expected-head "$E01_HEAD_SHA" --plan "$E01_STAGE_PLAN" \
  --expect-command p09.verify_stage_journal \
  --expect-command p09.verify_receipt \
  --expect-command p09.verify_handoff \
  --expect-command p09.verify_git_scope \
  --expect-command p09.verify_batch \
  --expect-command p09.verify_contract_bundle \
  --expect-command p09.verify_source_freeze \
  --expect-command p09.verify_p01 \
  --out "$E01_VALIDATION_DIR/validation_intent.json"

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p09.verify_stage_journal \
  --argv-redacted-json "$(jq -cn --arg p "$E01_STAGE_DIR/attempt_identity.json" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-stage-journal","--attempt-identity",$p,"--strict","--rehash-all"]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p09.verify_stage_journal.json" \
  -- uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-stage-journal --attempt-identity "$E01_STAGE_DIR/attempt_identity.json" --strict --rehash-all

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p09.verify_receipt \
  --argv-redacted-json "$(jq -cn --arg p "$E01_RECEIPT" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-receipt","--receipt",$p,"--strict"]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p09.verify_receipt.json" \
  -- uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "$E01_RECEIPT" --strict

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p09.verify_handoff \
  --argv-redacted-json "$(jq -cn --arg p "$E01_RECEIPT" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-handoff","--receipt",$p,"--rehash-all"]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p09.verify_handoff.json" \
  -- uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "$E01_RECEIPT" --rehash-all

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p09.verify_git_scope \
  --argv-redacted-json "$(jq -cn --arg b "$E01_P09_ACCEPTED_HEAD_SHA" --arg h "$E01_P09_HEAD_SHA" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-git-scope","--stage","P09","--accepted-head",$b,"--head",$h]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p09.verify_git_scope.json" \
  -- uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-git-scope --stage P09 --accepted-head "$E01_P09_ACCEPTED_HEAD_SHA" --head "$E01_P09_HEAD_SHA"

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p09.verify_batch \
  --argv-redacted-json "$(jq -cn --arg r "$E01_REPO_ROOT" --arg b "$E01_BATCH_ID" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","translate","verify-batch","--repo-root",$r,"--batch-id",$b,"--expected-samples","12","--max-spawns-per-sample","1"]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p09.verify_batch.json" \
  -- uv run --frozen --no-sync --project evaluation/e01 e01-eval translate verify-batch --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" --expected-samples 12 --max-spawns-per-sample 1

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p09.verify_contract_bundle \
  --argv-redacted-json '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","contracts","verify-evaluator-bundle","--bundle","evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json","--rehash-all","--expected-handlers","81"]' \
  --out "$E01_VALIDATION_DIR/verifier_results/p09.verify_contract_bundle.json" \
  -- uv run --frozen --no-sync --project evaluation/e01 e01-eval contracts verify-evaluator-bundle --bundle evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json --rehash-all --expected-handlers 81

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p09.verify_source_freeze \
  --argv-redacted-json "$(jq -cn --arg r "$E01_REPO_ROOT" --arg b "$E01_BATCH_ID" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","source-freeze","verify","--repo-root",$r,"--batch-id",$b,"--deny-target-access","--rehash-all","--strict"]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p09.verify_source_freeze.json" \
  -- uv run --frozen --no-sync --project evaluation/e01 e01-eval source-freeze verify --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" --deny-target-access --rehash-all --strict

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p09.verify_p01 \
  --argv-redacted-json "$(jq -cn --arg r "$E01_REPO_ROOT" '["env","PYTHONDONTWRITEBYTECODE=1","python","-B","evaluation/e01/bootstrap/verify_p01.py","--repo-root",$r,"--strict","--rehash-all"]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p09.verify_p01.json" \
  -- env PYTHONDONTWRITEBYTECODE=1 python -B evaluation/e01/bootstrap/verify_p01.py --repo-root "$E01_REPO_ROOT" --strict --rehash-all

uv run --frozen --no-sync --project evaluation/e01 e01-eval control seal-controller-verifier-index \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" \
  --results-dir "$E01_VALIDATION_DIR/verifier_results" \
  --out "$E01_VALIDATION_DIR/verifier_index.lock.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-controller-acceptance \
  --validation-intent "$E01_VALIDATION_DIR/validation_intent.json" \
  --verifier-index "$E01_VALIDATION_DIR/verifier_index.lock.json" \
  --acceptance-outcome "$E01_ACCEPTANCE_OUTCOME" \
  --out ".runtime/e01/$E01_BATCH_ID/control/controller/accepted/P09.json"
```

`p09.verify_batch` 必须只读地从 P09 handoff 定位并重哈希 `$E01_LAUNCH_ACCOUNTING`，验证 artifact 顶层 `attempt_complete=true`、`protocol_valid=true`、恰好12行、每行 `process_spawn_count==1`、terminal state恰好一个且仅为 `SUCCEEDED|TERMINAL_FAILED|BLOCKED_EXTERNAL`、ambiguity/no-spawn/unattempted/active均为0；它不得改变 batch status。receipt 只验证共同六个 invariants。所有 verifier 都是 frozen/no-sync/no-write；除 canonical `validation/P09/$E01_ATTEMPT_ID` 与 `accepted/P09.json` 外不得写任何 controller 文件。acceptance 写成后主控才可开启 P10；否则停止，且不得读取历史臂或开始 intake。
