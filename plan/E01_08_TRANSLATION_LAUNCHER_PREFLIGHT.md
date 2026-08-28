# P08 执行计划：可恢复、at-most-once 的 BabelDOC launcher 与零付费预检

## 1. 执行者、目标和停止点

本计划只交给P08专用写入Agent `e01_p08_executor`。P08要实现P09直接使用的parent launcher、secure child bridge、durable intent/journal、attach/reconcile、两类resume、success acceptance和完整production CLI；随后只做零付费预检。P08不读取真实API key、不发真实请求、不创建正式launch intent、不生成新译文；写receipt后停止，不能执行P09。

主控只验收 P08 receipt，验收通过后才可开启 P09 的授权批次。

## 2. 前置变量与精确路径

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
: "${E01_BASE_SHA:?missing E01_BASE_SHA}"
: "${E01_ACCEPTED_HEAD:?missing E01_ACCEPTED_HEAD}"
: "${E01_PREV_ACCEPTANCE:?missing E01_PREV_ACCEPTANCE}"
: "${E01_PREV_ACCEPTANCE_SHA256:?missing E01_PREV_ACCEPTANCE_SHA256}"
: "${E01_PREV_RECEIPT:?missing E01_PREV_RECEIPT}"
: "${E01_PREV_RECEIPT_SHA256:?missing E01_PREV_RECEIPT_SHA256}"
: "${E01_PREV_HANDOFF:?missing E01_PREV_HANDOFF}"
: "${E01_PREV_HANDOFF_SHA256:?missing E01_PREV_HANDOFF_SHA256}"
: "${E01_PREV_ATTEMPT_ID:?missing E01_PREV_ATTEMPT_ID}"
: "${E01_STAGE_PLAN:?missing E01_STAGE_PLAN}"
: "${E01_EXECUTOR_AGENT_ID:?missing E01_EXECUTOR_AGENT_ID}"
test "${E01_STAGE_ID}" = P08
test "${E01_STAGE_PLAN}" = plan/E01_08_TRANSLATION_LAUNCHER_PREFLIGHT.md
case "${E01_BATCH_ID}" in e01-?*) ;; *) exit 64 ;; esac
case "${E01_BATCH_ID}" in *[!A-Za-z0-9._-]*|*..*) exit 64 ;; esac
case "${E01_ATTEMPT_ID}" in attempt-[0-9][0-9][0-9]) ;; *) exit 64 ;; esac
case "${E01_DISPATCH_GENERATION}" in [0-9][0-9][0-9][0-9][0-9][0-9]) ;; *) exit 64 ;; esac
case "${E01_PREV_ATTEMPT_ID}" in attempt-[0-9][0-9][0-9]) ;; *) exit 64 ;; esac
E01_STAGE_DIR=".runtime/e01/${E01_BATCH_ID}/control/stages/${E01_STAGE_ID}/${E01_ATTEMPT_ID}"
cd "${E01_REPO_ROOT}"
test "$(git rev-parse --show-toplevel)" = "${E01_REPO_ROOT}"
git cat-file -e "${E01_ACCEPTED_HEAD}^{commit}"
git cat-file -e "${E01_BASE_SHA}^{commit}"
test "$(git rev-parse HEAD)" = "${E01_BASE_SHA}"
git merge-base --is-ancestor "${E01_ACCEPTED_HEAD}" "${E01_BASE_SHA}"

# attempt 前唯一 predecessor preflight；失败时不创建 P08 attempt/receipt。
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-accepted-predecessor \
  --acceptance "${E01_PREV_ACCEPTANCE}" --acceptance-sha256 "${E01_PREV_ACCEPTANCE_SHA256}" \
  --receipt "${E01_PREV_RECEIPT}" --receipt-sha256 "${E01_PREV_RECEIPT_SHA256}" \
  --handoff "${E01_PREV_HANDOFF}" --handoff-sha256 "${E01_PREV_HANDOFF_SHA256}" \
  --attempt-id "${E01_PREV_ATTEMPT_ID}" --expected-stage P07 \
  --batch-id "${E01_BATCH_ID}" --accepted-head "${E01_ACCEPTED_HEAD}" --strict
test "$(uv run --frozen --no-sync --project evaluation/e01 e01-eval control accepted-head --acceptance "${E01_PREV_ACCEPTANCE}")" = "${E01_ACCEPTED_HEAD}"

uv run --frozen --no-sync --project evaluation/e01 e01-eval control init-stage-attempt \
  --batch-id "${E01_BATCH_ID}" --stage "${E01_STAGE_ID}" --attempt-id "${E01_ATTEMPT_ID}" \
  --mode "${E01_ATTEMPT_MODE}" --dispatch-generation "${E01_DISPATCH_GENERATION}" \
  --accepted-head "${E01_ACCEPTED_HEAD}" --working-base "${E01_BASE_SHA}" \
  --controller-disposition "${E01_CONTROLLER_DISPOSITION}" \
  --controller-disposition-sha256 "${E01_CONTROLLER_DISPOSITION_SHA256}" \
  --plan "${E01_STAGE_PLAN}" \
  --out "${E01_STAGE_DIR}/attempt_identity.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-stage-journal \
  --attempt-identity "${E01_STAGE_DIR}/attempt_identity.json" --strict --rehash-all
E01_RECEIPT_PATH="${E01_STAGE_DIR}/receipt.json"
E01_HANDOFF_PATH="${E01_STAGE_DIR}/handoff_manifest.json"
E01_ARTIFACT_INDEX="${E01_STAGE_DIR}/artifact_index.json"
E01_RECEIPT_INPUT="${E01_STAGE_DIR}/receipt_write_input.json"
E01_PRIOR_RECEIPT_INDEX="${E01_STAGE_DIR}/prior_accepted_receipts.json"
E01_RUN_MANIFEST="evaluation/e01/frozen/run/run_manifest.lock.json"
```

上述attempt identity、dispatch generation、双HEAD、disposition和predecessor参数必须由主控显式派发。P07 preflight在identity前失败时直接停止，由主控报告`PAUSED_PROTOCOL`，不得写伪receipt。preflight通过后，`init-stage-attempt`才是业务写入的唯一入口。`NEW`要求accepted=base=current；`NEW_AFTER_DISPOSITION`要求base=current=关闭P08 receipt HEAD而accepted保持P07锚点；`RESUME_OPEN`要求同一未关闭attempt的下一generation、base=current并由journal绑定为origin descendant。执行者不得按目录、最大编号、mtime或latest发现任何值。

## 3. 开始前强制 rehash

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "${E01_PREV_RECEIPT}" --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "${E01_PREV_RECEIPT}" --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt-chain --tip-acceptance "${E01_PREV_ACCEPTANCE}" --tip-acceptance-sha256 "${E01_PREV_ACCEPTANCE_SHA256}" --from P01 --through P07 --rehash-all --out "${E01_PRIOR_RECEIPT_INDEX}"
test -f "${E01_PRIOR_RECEIPT_INDEX}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval contracts verify-evaluator-bundle --bundle evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json --rehash-all --expected-handlers 81
uv run --frozen --no-sync --project evaluation/e01 e01-eval source-freeze verify --repo-root . --batch-id "${E01_BATCH_ID}" --deny-target-access --rehash-all --strict
```

随后以P02 canonical journal写`PREDECESSOR_VERIFIED`，绑定P07三件套及prior-chain hash；里程碑、HEAD前进和`TERMINAL_PREPARED`也必须走同一journal。再重哈希P01 product/capability/source/historical locks及P07全部source universe locks。attempt建立后的漂移必须按第14节关闭receipt，不能留下半关闭attempt。P08允许之后只读打开P01/P07精确选择的12个historical PDFs做付费前存在性/唯一性/可打开性复核；不得glob替换。

## 4. 固定运行目标与每文档 spec

P09固定12行，按 P01 source manifest顺序。每行最多创建一个 BabelDOC process；方向来自 source lock；模型alias=`gpt-4o`；8个sample传 P07 CSV，4个不传；均关闭自动glossary、忽略旧翻译cache、输出monolingual无水印 PDF；每个source实际运行一次，不逐文档授权。

每行 canonical spec必须含：

```text
sample_id, source_path, source_sha256, source_pages
lang_in, lang_out
glossary_path|null, glossary_sha256|null, glossary_rows
model_alias=gpt-4o
qps=4, pool_max_workers=4
ignore_cache=true
auto_extract_glossary=false
dual_output=false
watermark_output_mode=no_watermark
output_dir=examples/ci/output_gpt4o_terms_once_v1/samples/{sample_id}/pdf
working_dir=examples/ci/output_gpt4o_terms_once_v1/samples/{sample_id}/working
expected_tracking_capability=SUPPORTED_REQUIRED | UNSUPPORTED_CAPABILITY_ABSENT
```

P08从 P01 `upstream_capabilities.lock.json` 的实际 parser signature解析等价 flags；不得假定不存在的flag。预期语义对应：files、lang-in/out、output、working-dir、OpenAI provider/model/API key、qps、workers、ignore-cache、no-auto-glossary、no-dual、no-watermark、可选glossary-files。运行语义必需flag不存在或无法唯一映射时写`BLOCKED_PLAN_AMBIGUITY`；不得patch/monkeypatch产品。

tracking不是产品运行flag，也不是PDF成功的无条件前提。P01双证据probe若证明当前HEAD存在并能在本配置产生受支持tracking，spec写`SUPPORTED_REQUIRED`，P09缺失/坏schema时单独记required-evidence failure；若probe明确证明上游没有该能力，写`UNSUPPORTED_CAPABILITY_ABSENT`，PDF仍可成功。只有`seam.upstream_capture_confusion`可直接据此得到`UNSUPPORTED/CAPABILITY_ABSENT`；prompt/raw/source-to-translation等其他handler仍逐项走P02各自的ordered predicate，不能从tracking能力状态传播unsupported。仅“本次文件没找到”不能证明能力缺失；P01证据未知或相互冲突时P08为`BLOCKED_PLAN_AMBIGUITY`，不得把unknown投影成任一合法值。

不传 pages、debug、show-char-box、custom prompt、base URL、OCR workaround或sample特例。

## 5. Parent/child结构与密钥

### 5.1 Outer parent argv

OS实际spawn只运行：evaluation Python、`secure_babeldoc_cli.py`、`--spec-file`、`--journal-dir`、`--boot-token`。outer argv不含API key或产品flags。

```text
outer_argv_sha256 = SHA256(NUL-joined exact outer argv bytes)
```

### 5.2 Canonical inner spec

persisted spec使用 JSON Canonicalization Scheme排序，包含第4节字段和 `api_key_source="OPENAI_API_KEY"`，绝不含值：

```text
redacted_inner_spec_sha256 = SHA256(canonical persisted spec bytes)
inner_argv_shape_sha256 = SHA256(NUL-joined product argv with secret value replaced by literal REDACTED_SECRET_VALUE)
```

实际 secret-bearing inner argv只在child memory存在，不落盘、不计算包含secret的digest、不输出。outer digest与redacted inner digest是两个独立字段，不能混称“argv digest”。

### 5.3 Child bridge

真实 P09 child：

1. 读取 `OPENAI_API_KEY`，验证是非空单行字符串、无NUL/CR/LF、UTF-8长度在20–4096 bytes；
2. 立即从child environment删除该变量；
3. 写并fsync不含secret的child boot record；
4. 在内存构造受控 `sys.argv`，只调用一次实际 `babeldoc.main.cli()`；
5. stdout/stderr和exception先用exact secret及常见转义形式redact，再持久化；
6. CLI结束或捕获异常后先按5.4节 durable 写 `child_terminal.json`，完成后 child 才退出；不复用含 key 进程。

launcher不接受 `extra_args`。禁止 `set -x`、env dump、key file/TOML、key进入manifest/cache/exception。P08只使用随机sentinel key和fake transport测试，禁止读取环境中真实key。

### 5.4 Child 退出前的 canonical terminal record

每个真实 child 的唯一 terminal record 路径固定为：

```text
.runtime/e01/{batch_id}/translation/{sample_id}/child_terminal.json
```

schema 固定为 `e01.child_terminal.v1`，`additionalProperties=false`，对象有且仅有：`schema_version=e01.child_terminal.v1`、`batch_id`、`sample_id`、`run_manifest_sha256`、`redacted_inner_spec_sha256`、`boot_token_sha256`、`pid`、`process_create_time`、`process_spawn_count=1`、`terminal_kind`、`product_exit_code`、`signal`、`started_at_utc`、`terminated_at_utc`、`stdout_redacted_sha256`、`stderr_redacted_sha256`、`exception_class_redacted_sha256`、`exception_message_redacted_sha256`、`journal_tip_sha256`、`payload_sha256`。`terminal_kind` 封闭为 `CLI_RETURN|UNHANDLED_EXCEPTION|BRIDGE_INTERNAL_ERROR|SIGNAL_OBSERVED`；`pid` 为正整数，`process_create_time` 为 OS 原始精度的 canonical string，时间为 UTC RFC3339，所有非空 hash 均为64位小写 hex；`product_exit_code`/`signal` 与两个 exception hash 在不适用时为 `null`。`payload_sha256` 明确定义为删除该字段后其余对象的 JCS bytes SHA-256，避免自哈希循环。绝不保存 boot token 或 key 明文。

child 必须在 `babeldoc.main.cli()` 返回或捕获任一 `BaseException` 后，以同目录临时文件完整写入、flush+fsync、原子 rename，再 fsync parent dir；目标既有时只接受 byte-identical，不得覆盖。只有 terminal record 已 durable，child 才可执行最终进程退出。parent 是否存活不影响该动作。`attach-reconcile` 必须优先验证这个固定路径、schema、token/hash binding 和 fsync 完成证据；不能依赖 parent 内存、PID 仍存在或 stdout EOF 推断 child 已结束。

## 6. At-most-once process spawn 状态机

本合同只证明每sample最多一次 BabelDOC process spawn，不证明远程HTTP exactly-once，也不限制一个BabelDOC invocation内部的段落请求/retry。

状态封闭为：

```text
PLANNED
PREFLIGHT_PASSED
LAUNCH_INTENT_WRITTEN
STARTING
PROCESS_SPAWNED
PROCESS_ACTIVE
PROCESS_EXITED
SUCCEEDED
TERMINAL_FAILED
BLOCKED_EXTERNAL
START_AMBIGUOUS
```

合法主路径：

```text
PLANNED -> PREFLIGHT_PASSED -> LAUNCH_INTENT_WRITTEN -> STARTING
STARTING -> PROCESS_SPAWNED -> PROCESS_ACTIVE -> PROCESS_EXITED
PROCESS_EXITED -> SUCCEEDED | TERMINAL_FAILED | BLOCKED_EXTERNAL
LAUNCH_INTENT_WRITTEN | STARTING -> TERMINAL_FAILED | BLOCKED_EXTERNAL
```

最后一条只允许在Popen前有可验证、无歧义的validation/environment/external terminal error时使用，并固定`process_spawn_count=0`；无法证明未spawn则必须`START_AMBIGUOUS`，不能走该捷径。

intent token以不可覆盖exclusive create生成，内容固定且不再修改；metadata进其他append-only journal。POSIX使用 `O_CREAT|O_EXCL`、file fsync、parent directory fsync；Windows使用exclusive file handle、`FlushFileBuffers`、close后存在性复核。每行记录 PID、process create time、process group/session、boot token、outer argv SHA和redacted inner spec SHA。

intent 只能 JIT 创建：parent 完成该 sample 的全部无付费验证、确认 owner/manifest/paths/hash/key shape 合法、确认没有 shared external stop、并即将执行该 sample 唯一一次 `Popen` 时，才 exclusive-create 这一行 intent。唯一合法的有副作用序列固定为 `exclusive-create+fsync intent -> append+fsync STARTING journal record -> Popen`：intent 后不得再做验证、状态探测、读 key、创建其他文件或执行任何其他有副作用的语句；`STARTING` fsync 后下一项有副作用的语句必须就是 `Popen`。绝不在批次开始时预创建 12 个 intent，也绝不为尚未轮到的行预创建 intent。shared external stop 一旦成立，先停止循环，剩余行保持 `PLANNED|PREFLIGHT_PASSED` 且 intent 不存在。

Popen成功后尽快 fsync PID/create-time。fixture 必须分别覆盖 intent fsync 后、`STARTING` fsync 后、Popen 返回后但 durable spawn record 前的崩溃窗；若 intent 到 durable spawn record 间崩溃且不能证明未 spawn，转 `START_AMBIGUOUS`，绝不删除 intent 或再次 spawn。

## 7. Attach、reconcile 与两类 resume

### 7.1 `attach-reconcile`

对所有有intent的非终态行：

- PID + create time + boot token唯一匹配live child：转/保持 `PROCESS_ACTIVE`并attach；
- canonical `child_terminal.json` 与 boot/spec/token hashes 唯一匹配：即使 parent 已崩溃或 PID 已消失，也转 `PROCESS_EXITED` 并做 acceptance；
- PID复用、多个候选、只有intent/STARTING且无可证明child事实：转 `START_AMBIGUOUS`；
- `START_AMBIGUOUS`后来发现唯一boot/PID或terminal record时，只能转 `PROCESS_ACTIVE`或`PROCESS_EXITED`；否则保持；永不回到PLANNED/PREFLIGHT。

### 7.2 `resume-active`

只处理 `PROCESS_SPAWNED|PROCESS_ACTIVE|PROCESS_EXITED|START_AMBIGUOUS`，运行reconcile/attach/acceptance；代码路径不得调用 `Popen`。

### 7.3 `resume-not-started`

只处理 `PLANNED|PREFLIGHT_PASSED` 且intent绝对不存在的行；可在共享外部阻塞解决后首次spawn。任何存在intent的行拒绝。

401/403、quota/billing、model unavailable使已 spawn 当前行按真实 terminal evidence 进入 `BLOCKED_EXTERNAL`，并在创建下一行 intent **之前**暂停；余下行必须仍无 intent 且不能标完成。若某行已 durable intent 但 `process_spawn_count=0`，无论 reason 是 external、environment 或 Popen failure，都固定为 no-spawn blocked attempt：P08/P09 不得把它计入 `attempt_complete`，P10 不得开启；不得删除 intent 或另起进程来绕过 at-most-once 账本。controller turn断开不kill child；30–60秒append heartbeat，静默只告警、不自动kill/relaunch。没有600秒document/batch wall timeout。

## 8. Success acceptance

`SUCCEEDED` 必须同时满足：

- process有可验证exit/terminal record且无terminal error；
- sample output恰有一个预期monolingual/no-watermark PDF；
- PDF可打开、未加密、页数匹配、MediaBox/CropBox/rotation符合 P03；
- 除P07 pure-image pages外，目标语言text layer非全空；
- glossary sample原生loader evidence count匹配 frozen rows；
- auto glossary未执行、ignore-cache启用；
- `expected_tracking_capability=SUPPORTED_REQUIRED`时，working-dir tracking可解析并绑定本run；`UNSUPPORTED_CAPABILITY_ABSENT`时PDF成功不因此失败，只有P02明确允许的seam-capture profile输出`UNSUPPORTED/CAPABILITY_ABSENT`，其他handler不得继承，且不能把该状态写成普通文件缺失；
- source/annotation/historical/product/evaluator bundle hash不变；
- persisted artifacts无sentinel/真实secret。

exit code 0不能单独判成功。损坏/多PDF/缺证据是 terminal data failure，不得再spawn。

### 8.1 `verify-batch` 的退出码与质量状态分离

`translate verify-batch` 同时验证 launch protocol/accounting 与进入 P10 的完成门禁。它必须输出独立布尔字段：

```text
attempt_complete
protocol_valid
run_valid
```

`attempt_complete=true` 当且仅当 12 行每行 `process_spawn_count==1`、没有 active/ambiguous/not-started/no-spawn，且每行到达一个无歧义 terminal state `SUCCEEDED|TERMINAL_FAILED|BLOCKED_EXTERNAL`。已 spawn 后的 output/process/external data failure可使 attempt complete；任何 durable intent 但 spawn count 0 的行、任何尚无 intent 的行都使其为 false。`protocol_valid=true` 要求 manifest/journal/child-terminal schema/at-most-once/protection/secret accounting 全合法。`run_valid=true` 只在 12 行均 `SUCCEEDED` 且 acceptance 通过。

`run`、`attach-reconcile`、`resume-active`、`resume-not-started` 和 `status` 必须把当前派生状态原子写入 canonical `.runtime/e01/{batch_id}/translation/batch_status.json`，字段至少含 `control_state=ACTIVE|PAUSED_EXTERNAL|PAUSED_NO_SPAWN|PAUSED_AMBIGUOUS|TERMINAL_WITH_DATA_FAILURES|TERMINAL_ALL_SUCCEEDED`、12 行 terminal/spawn/accounting 和 journal tip hashes。对预期的 active、paused 或 data-failure state，这五个命令均返回 0；只有 usage error、schema/protocol corruption、secret exposure 或 launcher internal fault 返回非零。因此 P09 在 `set -e` 下可安全执行命令后读取 `batch_status.json` 分支，不能用 exit code 猜业务状态。

`verify-batch` 在 protocol 合法时也返回 0 并输出上述 booleans，即使批次处于预期 paused/data-failure 状态；protocol/usage/internal fault才非零。是否可写 `next_stage_suggested=P10` 只由 `attempt_complete=true && protocol_valid=true && 12/12 process_spawn_count==1 && terminal_ambiguous_count==0` 决定，绝不能把命令返回 0 当作完成。

## 9. Run manifest 与付费前硬门禁

`E01_RUN_MANIFEST` 每行记录第4节spec、outer argv template SHA、redacted inner spec SHA、paths、contract SHA、expected tracking、intent path和固定顺序。manifest immutable；output root在首次真实run前必须不存在。P09创建root时写 `batch_owner.json`；任何恢复要求owner batch+manifest hash一致。

每个sample的runtime路径也由P08冻结，P09不得另命名：

```text
.runtime/e01/{batch_id}/translation/{sample_id}/launch.intent
.runtime/e01/{batch_id}/translation/{sample_id}/state_journal.jsonl
.runtime/e01/{batch_id}/translation/{sample_id}/spawn_record.json
.runtime/e01/{batch_id}/translation/{sample_id}/child_boot.json
.runtime/e01/{batch_id}/translation/{sample_id}/child_terminal.json
.runtime/e01/{batch_id}/translation/{sample_id}/heartbeat.jsonl
.runtime/e01/{batch_id}/translation/{sample_id}/stdout.redacted.log
.runtime/e01/{batch_id}/translation/{sample_id}/stderr.redacted.log
.runtime/e01/{batch_id}/translation/{sample_id}/acceptance.json
.runtime/e01/{batch_id}/translation/batch_status.json
```

intent/boot/spawn/child-terminal/acceptance均不可覆盖；journal/heartbeat只append并逐record带previous-record SHA链。`translate status/attach-reconcile/verify-batch`只能读这些canonical路径。

P09 只有在 12 行都实际 spawn 一次并到无歧义 terminal 后，launcher才从上述 journal/terminal records 原子生成两个 immutable artifact：

```text
evaluation/e01/reports/{batch_id}/launch_accounting.lock.json
evaluation/e01/reports/{batch_id}/translation_run_summary.json
```

`launch_accounting.lock.json` schema固定为 `e01.launch_accounting.v1`：顶层保存 `attempt_complete`、`protocol_valid`、`run_valid`、manifest/owner/protected hash、ordered 12 sample IDs和三类 terminal counts；逐 12 行保存 intent/spawn/terminal/output acceptance、terminal record path/hash、journal tip、output hash或明确 missing、secret scan count和manifest hash。`translation_run_summary.json` 只保存聚合和去敏显示。两者都不改写 journal 事实，且都进入 P09 handoff；这些 launch booleans/counts不得复制到 stage receipt invariants。

付费前必须复核 P01/P07精确选定的12个historical PDFs：每sample恰一个、SHA匹配、可打开、未加密、page count匹配；任一缺失/ambiguous/invalid阻止新批启动。不能在P10才发现后继续。

## 10. 零付费 preflight

P08必须完成：

- 当前HEAD parser和12 exact specs逐flag语义；
- 8 CSV的107 rows原生loader round-trip与4 no-glossary specs；
- 12 historical PDF硬门禁；
- fake CLI success/error/crash/long-running/attach/PID reuse；
- intent到spawn每个crash window、START_AMBIGUOUS、late reconcile；尤其覆盖 parent 在 child 成功/失败并 fsync `child_terminal.json` 后、parent ingest 前崩溃，reconcile仍唯一恢复 terminal 且不 respawn；
- `resume-active`绝不spawn、`resume-not-started`拒绝intent；
- sentinel key在outer argv/spec/log/journal/error/output中0泄漏；
- output命名/multiple PDF rejection/tracking adapter；fixture必须分别覆盖`SUPPORTED_REQUIRED`且sidecar存在、`SUPPORTED_REQUIRED`但sidecar缺失，以及`UNSUPPORTED_CAPABILITY_ABSENT`且无sidecar三个分支；
- ignore-cache/no-auto-glossary/debug-off/mono/no-watermark；
- 12 intent/output/working paths无冲突；
- disk/write permission与仅本地assets warmup；warmup不得触发翻译API；
- P07 source locks、81/81 bundle与product hashes不漂移。
- JIT intent fixture：循环只在每个 `Popen` 紧前创建当前行 intent；shared external stop 后剩余行 intent 数为 0；绝不一次预建 12 个；
- 命令退出语义 fixture：active、预期 external pause、已spawn data failure均返回0并写 durable `batch_status.json`；usage/protocol/internal fault才非零；
- `verify-batch` fixture：12 success返回0且 attempt/run valid；11 success+1 **已spawn** terminal data failure返回0、attempt complete true/run valid false；11 success+1 durable-intent但 pre-Popen no-spawn返回0、attempt complete false且 P10 gate false；active/ambiguous/unattempted返回0但 gate false；duplicate/schema/protection/secret corruption非零。

P08不检查真实 `OPENAI_API_KEY` 值；只把required env名写合同。正式intent数量必须为0。

## 11. 必须实现并fixture-run的 production CLI

```text
e01-eval translate preflight --repo-root PATH --batch-id ID --offline --strict
e01-eval translate verify-preflight --repo-root PATH --batch-id ID --rehash-all --strict
e01-eval translate run --repo-root PATH --batch-id ID --allow-network
e01-eval translate attach-reconcile --repo-root PATH --batch-id ID
e01-eval translate resume-active --repo-root PATH --batch-id ID
e01-eval translate resume-not-started --repo-root PATH --batch-id ID --allow-network
e01-eval translate status --repo-root PATH --batch-id ID
e01-eval translate seal-accounting --repo-root PATH --batch-id ID --out-accounting evaluation/e01/reports/ID/launch_accounting.lock.json --out-summary evaluation/e01/reports/ID/translation_run_summary.json
e01-eval translate verify-batch --repo-root PATH --batch-id ID --expected-samples 12 --max-spawns-per-sample 1
e01-eval translate verify-launcher-fixtures --strict --deny-network
```

P08只对真实repo执行一次有写入的 `preflight --offline`；`verify-preflight` 只读重哈希其 sealed report/run manifest/historical gate。其余production命令用 isolated fake CLI fixture实际跑，不只检查help。`seal-accounting` 只在 12/12 `process_spawn_count==1` 且 terminal 无歧义时原子创建两个输出，已有输出只接受 byte-identical；no-spawn/active/ambiguous 时拒绝。P09只调用这些冻结命令，不得改launcher。

## 12. 工具/fork 决策、实现与写入

| object | immutable `tool_strategy` | P08 `stage_action` |
| --- | --- | --- |
| BabelDOC CLI | `REUSE_UNCHANGED`；不fork产品 | `CALL_UNCHANGED`，只在隔离fixture中验证一次调用形状 |
| translator/prompt/cache/retry/layout | `REUSE_UNCHANGED`；不import内部、不monkeypatch | `VALIDATE_FROZEN_IMPLEMENTATION` |
| `Glossary.from_csv()` | `REUSE_UNCHANGED` | `CALL_UNCHANGED`做loader preflight |
| launcher/bridge/journal/child-terminal/attach/acceptance/status/verify-preflight/seal-accounting | `NEW_IMPLEMENTATION` | `CREATE_IMPLEMENTATION` |
| translation cache | `REUSE_UNCHANGED`，官方ignore-cache；不删/替换用户全局cache | `VALIDATE_FROZEN_IMPLEMENTATION` |

每行另写P02格式的stage-action evidence并引用immutable object ID；不能用“本阶段复用”覆写object strategy。

```text
evaluation/e01/bridge/secure_babeldoc_cli.py
evaluation/e01/src/e01_eval/run/launcher.py
evaluation/e01/src/e01_eval/run/journal.py
evaluation/e01/src/e01_eval/run/process_attach.py
evaluation/e01/src/e01_eval/run/acceptance.py
evaluation/e01/src/e01_eval/run/preflight.py
evaluation/e01/src/e01_eval/cli.py
evaluation/e01/pyproject.toml
evaluation/e01/uv.lock
evaluation/e01/contracts/translation_run_contract.v1.json
evaluation/e01/schemas/translation_run_spec.schema.json
evaluation/e01/schemas/translation_journal.schema.json
evaluation/e01/schemas/child_terminal.schema.json
evaluation/e01/frozen/run/run_manifest.lock.json
evaluation/e01/tests/fixtures/fake_cli/**
evaluation/e01/reports/${E01_BATCH_ID}/build/P08_launcher_preflight_report.json
${E01_HANDOFF_PATH}
${E01_RECEIPT_PATH}
```

共享 `cli.py`、`pyproject.toml`、`uv.lock` 只允许追加launcher command registration及确有需要的evaluation-only pinned dependency，禁止重排或升级无关依赖。只允许上述P08代码/locks/tests和runtime offline preflight。禁止正式output root、正式intent、真实network/key、产品/data/source freeze/evaluator contract修改。

## 13. 测试与P08实际预检

```bash
PYTHONDONTWRITEBYTECODE=1 uv run --frozen --no-sync --project evaluation/e01 pytest -q -p no:cacheprovider evaluation/e01/tests/test_secure_bridge.py
PYTHONDONTWRITEBYTECODE=1 uv run --frozen --no-sync --project evaluation/e01 pytest -q -p no:cacheprovider evaluation/e01/tests/test_child_terminal_record.py
PYTHONDONTWRITEBYTECODE=1 uv run --frozen --no-sync --project evaluation/e01 pytest -q -p no:cacheprovider evaluation/e01/tests/test_launch_journal.py
PYTHONDONTWRITEBYTECODE=1 uv run --frozen --no-sync --project evaluation/e01 pytest -q -p no:cacheprovider evaluation/e01/tests/test_process_attach_reconcile.py
PYTHONDONTWRITEBYTECODE=1 uv run --frozen --no-sync --project evaluation/e01 pytest -q -p no:cacheprovider evaluation/e01/tests/test_translation_resume.py
PYTHONDONTWRITEBYTECODE=1 uv run --frozen --no-sync --project evaluation/e01 pytest -q -p no:cacheprovider evaluation/e01/tests/test_translation_acceptance.py
PYTHONDONTWRITEBYTECODE=1 uv run --frozen --no-sync --project evaluation/e01 pytest -q -p no:cacheprovider evaluation/e01/tests/test_run_manifest.py
PYTHONDONTWRITEBYTECODE=1 uv run --frozen --no-sync --project evaluation/e01 pytest -q -p no:cacheprovider evaluation/e01/tests/test_translation_production_cli.py
uv run --frozen --no-sync --project evaluation/e01 e01-eval translate verify-launcher-fixtures --strict --deny-network
uv run --frozen --no-sync --project evaluation/e01 e01-eval translate preflight --repo-root . --batch-id "${E01_BATCH_ID}" --offline --strict
```

preflight report必须写：12 specs pass、12 historical valid、real network=0、real key reads=0、formal intents=0、sentinel leaks=0、spawn fixture accounting、START_AMBIGUOUS fixture outcomes、bundle/product hashes。

## 14. Executor receipt 与停止

先以 `eval(e01): freeze recoverable translation launcher` 提交本阶段允许的 launcher/contracts/tests/run-manifest和预检报告；提交后 current HEAD固定，禁止再改 tracked bytes。随后才准备 receipt 输入并调用 writer。

每个实现/fixture/preflight里程碑必须用P02 journal记录；commit用`HEAD_ADVANCED`，RESUME发现上次已提交但未封receipt的commit用`RECOVERED_HEAD_ADVANCE`，两者都绑定从`E01_ACCEPTED_HEAD`起的完整连续commit与changed-path digest。全阶段diff/scope始终从`E01_ACCEPTED_HEAD`计算。发布receipt前最后一条event必须是`TERMINAL_PREPARED`并绑定artifact index、receipt input和prior index hash。

按P02 §11只用canonical producer准备`artifact_index.json`、`receipt_write_input.json`、`prior_accepted_receipts.json`；prior index精确列P01–P07 receipt及controller acceptance path/hash。READY固定`executor_outcome=READY_FOR_VALIDATION`与`--next-stage P09`。attempt建立后若authority漂移、写权限、运行语义歧义或实现/fixture/protocol错误，分别选`BLOCKED_AUTHORITY|BLOCKED_PERMISSION|BLOCKED_PLAN_AMBIGUITY|ABORTED_PROTOCOL`；不得留下既不可恢复又无receipt的attempt。blocked/aborted固定`--next-stage NONE`并使JSON的`next_stage_suggested=null`。

关闭分支中的`E01_BLOCK_EVIDENCE`必须是正式producer已经原子封存的preflight report、fixture result或`record-executor-test`结果，不能由executor手写。完整关闭命令是：

下面五个`E01_*_UNCHANGED/RESPECTED`值必须由canonical test result投影为字面量`true|false`，不能硬编码成有利值。

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-artifact-index \
  --attempt-identity "${E01_STAGE_DIR}/attempt_identity.json" \
  --artifact-spec "block_evidence|${E01_BLOCK_EVIDENCE}|null|INTERNAL|application/json" \
  --out "${E01_ARTIFACT_INDEX}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-receipt-input \
  --attempt-identity "${E01_STAGE_DIR}/attempt_identity.json" \
  --executor-agent-id "${E01_EXECUTOR_AGENT_ID}" \
  --executor-outcome "${E01_EXECUTOR_OUTCOME}" \
  --test-result "${E01_BLOCK_TEST_RESULT}" \
  --invariant "plan_hashes_unchanged=${E01_PLAN_HASHES_UNCHANGED}" --invariant "branch_unchanged=${E01_BRANCH_UNCHANGED}" \
  --invariant "worktree_unchanged=${E01_WORKTREE_UNCHANGED}" --invariant "protected_hashes_unchanged=${E01_PROTECTED_HASHES_UNCHANGED}" \
  --invariant "stage_scope_respected=${E01_STAGE_SCOPE_RESPECTED}" --invariant next_stage_started=false \
  --output-artifact-id block_evidence --next-stage NONE \
  --block-code "${E01_BLOCK_CODE}" --block-evidence-ref "${E01_BLOCK_EVIDENCE}" \
  --out "${E01_RECEIPT_INPUT}"
```

若仅是Agent turn中断且journal证明工作可继续，则保持attempt open、不写receipt，由主控派发同attempt下一`RESUME_OPEN` generation。predecessor preflight失败发生在identity前，也不得调用关闭writer。receipt `invariants`只允许共同六个boolean；launcher fixture/count事实只进入handoff artifact。READY或关闭分支写`TERMINAL_PREPARED`后统一执行：

```bash
test -d "${E01_STAGE_DIR}" && test -f "${E01_ARTIFACT_INDEX}" && test -f "${E01_RECEIPT_INPUT}" && test -f "${E01_PRIOR_RECEIPT_INDEX}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-handoff --stage "${E01_STAGE_ID}" --batch-id "${E01_BATCH_ID}" --attempt-id "${E01_ATTEMPT_ID}" --artifact-index "${E01_ARTIFACT_INDEX}" --out "${E01_HANDOFF_PATH}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-receipt --stage "${E01_STAGE_ID}" --batch-id "${E01_BATCH_ID}" --attempt-id "${E01_ATTEMPT_ID}" --plan "${E01_STAGE_PLAN}" --accepted-head "${E01_ACCEPTED_HEAD}" --receipt-input "${E01_RECEIPT_INPUT}" --handoff "${E01_HANDOFF_PATH}" --prior-receipt-index "${E01_PRIOR_RECEIPT_INDEX}" --out "${E01_RECEIPT_PATH}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "${E01_RECEIPT_PATH}" --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "${E01_RECEIPT_PATH}" --rehash-all
```

executor不得写PASS或`PAUSED_*`、不得向用户作控制结论；receipt/handoff写完后立即停止，不得再commit、改HEAD或开启P09。主控只对READY分支运行acceptance；blocked/aborted receipt只映射底层暂停并决定是否产生disposition。

## 15. 主控只读验收

主控必须先把 executor 的 receipt、handoff、attempt identity 和本计划的精确路径绑定到 canonical validation intent；不得在 intent 之外临时执行验收命令再概括为 PASS。以下七个 command ID 是本阶段完整且有序的 verifier 集合：

```bash
E01_RECEIPT="${E01_RECEIPT_PATH}"
E01_HANDOFF="${E01_HANDOFF_PATH}"
E01_HEAD_SHA="$(jq -er '.head_sha | select(test("^[0-9a-f]{40}$"))' "${E01_RECEIPT}")"
E01_RECEIPT_ACCEPTED_HEAD="$(jq -er '.accepted_head_sha | select(test("^[0-9a-f]{40}$"))' "${E01_RECEIPT}")"
test "${E01_RECEIPT_ACCEPTED_HEAD}" = "${E01_ACCEPTED_HEAD}"
E01_VALIDATION_DIR=".runtime/e01/${E01_BATCH_ID}/control/controller/validation/${E01_STAGE_ID}/${E01_ATTEMPT_ID}"
E01_ACCEPTANCE_OUTCOME=STAGE_ACCEPTED

uv run --frozen --no-sync --project evaluation/e01 e01-eval control begin-controller-validation \
  --batch-id "${E01_BATCH_ID}" --stage P08 --attempt-id "${E01_ATTEMPT_ID}" \
  --receipt "${E01_RECEIPT}" --handoff "${E01_HANDOFF}" \
  --expected-head "${E01_HEAD_SHA}" --plan "${E01_STAGE_PLAN}" \
  --expect-command p08.verify_stage_journal \
  --expect-command p08.verify_receipt \
  --expect-command p08.verify_handoff \
  --expect-command p08.verify_git_scope \
  --expect-command p08.verify_launcher_fixtures \
  --expect-command p08.verify_preflight \
  --expect-command p08.pytest_launcher \
  --out "${E01_VALIDATION_DIR}/validation_intent.json"

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" \
  --command-id p08.verify_stage_journal \
  --argv-redacted-json "$(jq -cn --arg p "${E01_STAGE_DIR}/attempt_identity.json" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-stage-journal","--attempt-identity",$p,"--strict","--rehash-all"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p08.verify_stage_journal.json" \
  -- uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-stage-journal --attempt-identity "${E01_STAGE_DIR}/attempt_identity.json" --strict --rehash-all

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" \
  --command-id p08.verify_receipt \
  --argv-redacted-json "$(jq -cn --arg p "${E01_RECEIPT}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-receipt","--receipt",$p,"--strict"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p08.verify_receipt.json" \
  -- uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "${E01_RECEIPT}" --strict

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" \
  --command-id p08.verify_handoff \
  --argv-redacted-json "$(jq -cn --arg p "${E01_RECEIPT}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-handoff","--receipt",$p,"--rehash-all"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p08.verify_handoff.json" \
  -- uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "${E01_RECEIPT}" --rehash-all

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" \
  --command-id p08.verify_git_scope \
  --argv-redacted-json "$(jq -cn --arg b "${E01_ACCEPTED_HEAD}" --arg h "${E01_HEAD_SHA}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-git-scope","--stage","P08","--accepted-head",$b,"--head",$h]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p08.verify_git_scope.json" \
  -- uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-git-scope --stage P08 --accepted-head "${E01_ACCEPTED_HEAD}" --head "${E01_HEAD_SHA}"

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" \
  --command-id p08.verify_launcher_fixtures \
  --argv-redacted-json '["env","PYTHONDONTWRITEBYTECODE=1","uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","translate","verify-launcher-fixtures","--strict","--deny-network"]' \
  --out "${E01_VALIDATION_DIR}/verifier_results/p08.verify_launcher_fixtures.json" \
  -- env PYTHONDONTWRITEBYTECODE=1 uv run --frozen --no-sync --project evaluation/e01 e01-eval translate verify-launcher-fixtures --strict --deny-network

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" \
  --command-id p08.verify_preflight \
  --argv-redacted-json "$(jq -cn --arg b "${E01_BATCH_ID}" '["env","PYTHONDONTWRITEBYTECODE=1","uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","translate","verify-preflight","--repo-root",".","--batch-id",$b,"--rehash-all","--strict"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p08.verify_preflight.json" \
  -- env PYTHONDONTWRITEBYTECODE=1 uv run --frozen --no-sync --project evaluation/e01 e01-eval translate verify-preflight --repo-root . --batch-id "${E01_BATCH_ID}" --rehash-all --strict

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" \
  --command-id p08.pytest_launcher \
  --argv-redacted-json '["env","PYTHONDONTWRITEBYTECODE=1","uv","run","--frozen","--no-sync","--project","evaluation/e01","pytest","-q","-p","no:cacheprovider","evaluation/e01/tests/test_secure_bridge.py","evaluation/e01/tests/test_child_terminal_record.py","evaluation/e01/tests/test_launch_journal.py","evaluation/e01/tests/test_process_attach_reconcile.py","evaluation/e01/tests/test_translation_resume.py","evaluation/e01/tests/test_translation_acceptance.py","evaluation/e01/tests/test_run_manifest.py","evaluation/e01/tests/test_translation_production_cli.py"]' \
  --out "${E01_VALIDATION_DIR}/verifier_results/p08.pytest_launcher.json" \
  -- env PYTHONDONTWRITEBYTECODE=1 uv run --frozen --no-sync --project evaluation/e01 pytest -q -p no:cacheprovider evaluation/e01/tests/test_secure_bridge.py evaluation/e01/tests/test_child_terminal_record.py evaluation/e01/tests/test_launch_journal.py evaluation/e01/tests/test_process_attach_reconcile.py evaluation/e01/tests/test_translation_resume.py evaluation/e01/tests/test_translation_acceptance.py evaluation/e01/tests/test_run_manifest.py evaluation/e01/tests/test_translation_production_cli.py

uv run --frozen --no-sync --project evaluation/e01 e01-eval control seal-controller-verifier-index \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" \
  --results-dir "${E01_VALIDATION_DIR}/verifier_results" \
  --out "${E01_VALIDATION_DIR}/verifier_index.lock.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-controller-acceptance \
  --validation-intent "${E01_VALIDATION_DIR}/validation_intent.json" \
  --verifier-index "${E01_VALIDATION_DIR}/verifier_index.lock.json" \
  --acceptance-outcome "${E01_ACCEPTANCE_OUTCOME}" \
  --out ".runtime/e01/${E01_BATCH_ID}/control/controller/accepted/P08.json"
```

主控命令中的 fixture/pytest 只能使用 OS temporary directories；`PYTHONDONTWRITEBYTECODE=1`、`-p no:cacheprovider` 和 `--frozen --no-sync` 后，repo/runtime 除 canonical controller `validation/P08/$E01_ATTEMPT_ID` 与 `accepted/P08.json` 外不得产生新文件或改变字节。所有 `record-controller-verifier` 后的实际命令必须只读；`verify-preflight` 不得重跑有写入的 `preflight`。

主控另核对正式 output root/intent不存在、12 historical硬门禁、outer/inner digest区分、JIT intent不预建、`child_terminal.json` schema/fsync及 parent-crash-after-child-exit fixture、expected paused状态返回0且写durable status、resume-active无spawn path、12/12 spawn gate和P01–P07保护hash不变。全部通过才开启P09。
