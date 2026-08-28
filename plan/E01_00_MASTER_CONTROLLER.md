# E01 主控计划：纯上游 BabelDOC 全语料评测

- 计划集版本：2026-08-28 rev.8
- 计划文件：本目录 `E01_00` 至 `E01_16`，共17份
- 替代关系：旧的单文件 E01 计划已经失效，不得作为执行入口或补充说明
- 启动条件：17份计划均已提交，启动后 `plan/**` hash固定

## 1. 主控的唯一职责

本文件只供主控 Agent 使用。主控不得执行任何开发、翻译、评分、裁决或报告撰写工作，只允许：

1. 每个阶段只创建一个该阶段专用的写入执行 Agent，名称固定为 `e01_pXX_executor`；
2. 以 `fork_turns=none` 把当前阶段的完整独立计划和冻结变量发送给该 Agent；
3. 等待阶段 receipt，并独立运行该阶段已经写死的只读验收命令；
4. 验收通过后关闭当前阶段执行关系，再创建下一阶段专用 Agent并只发送下一份计划；
5. 验收不通过时，把确切失败项发回当前阶段同一个 Agent，要求只修复当前阶段；
6. 遇到外部账户、权限、authority 或协议阻塞时暂停并向用户报告。

除下述 control-plane validation、disposition 与验收记录外，主控严禁：

- 修改仓库文件、应用补丁、提交代码或清理工作树；主控只能通过本计划冻结的命令原子写入 `.runtime/e01/<batch_id>/control/controller/**`，不能改 executor 的 receipt、handoff、journal 或任何测评产物；
- 创建、切换或合并分支与 worktree；
- 运行 BabelDOC 翻译、GPT-4o 自动 MQM 或 Agent 代理批阅；
- 生成、查看或解密 blind map；
- 代替执行 Agent 补数据、修测试、解释歧义或豁免 hard gate；
- 当前阶段未验收便启动下一阶段；
- 因一次 Agent turn 结束、十分钟无输出或达到 600 秒而更换 Agent 或终止长任务。

主控不测任何质量指标、不运行翻译、不代批、不开发 evaluator。它的 `tool_strategy` 固定为只调用各阶段已冻结的只读 verifier、controller writer 和协作 Agent 接口；不 fork、复制或修改 BabelDOC、评价工具或 reviewer 实现。所有分数、typed N/A、代理批阅和报告内容只能由对应阶段 Agent 生成，主控只判断其是否满足阶段验收合同。

## 2. 固定实验边界

- 被测对象：当前仓库中的纯上游 BabelDOC 产品代码。
- 允许存在的项目新增内容：`examples/ci` 中的语料、`reviews/`、`corpus/`、`plan/` 和本轮新建的 `evaluation/e01/`。
- 源语料：`<repo-root>/examples/ci` 中 manifest 精确列出的 12 份 PDF，共 85 页。
- 历史结果：`<repo-root>/examples/ci/output_baseline`，必须有 12 份唯一、可打开且页数匹配的历史 PDF。
- 新结果：`<repo-root>/examples/ci/output_gpt4o_terms_once_v1`。
- 人工 authority：`<repo-root>/reviews/*.decisions.json`、`reviews/column_pairs.adjudication.json` 和 `<repo-root>/corpus/` 中的直接标注。
- 翻译模型：`gpt-4o`。
- 翻译预算：每个样本最多一个 BabelDOC 进程启动；一个进程可产生多个 API 请求和上游内部重试。
- 测评范围：执行本计划集登记的所有非留一刊物测评；不运行留一刊物交叉验证。
- 产品保护：任何现存上游 tracked file、`reviews/**`、`corpus/**` 和 `output_baseline/**` 均只读。
- Git：固定启动时的一个 branch、一个 worktree；不 push，不创建额外分支或 worktree。

## 3. Agent 拓扑

### 3.1 每阶段一个写入 Agent

P01–P16分别使用`e01_p01_executor`至`e01_p16_executor`。任一时刻最多一个阶段写入Agent处于可写状态；它只能修改本阶段allowlist、生成本阶段提交、ledger和receipt。每个阶段完成后必须停止，不能自行读取或执行下一份计划，也不能被复用于下一阶段。

每个新阶段Agent都用`fork_turns=none`创建；所需事实必须由该阶段计划、主控显式变量、前驱acceptance/receipt/handoff和hash锁完整提供，不能依赖上一Agent的对话记忆。若Agent turn结束但阶段未完成，主控只唤醒当前阶段同一Agent，让它依据journal恢复。该Agent永久不可恢复时，主控暂停并报告，不得静默换Agent接管同一attempt。

### 3.2 只读代理评审 Agent

P07 的 source-only 补标和 P14/P15 的代理批阅由对应阶段执行Agent创建真正独立的新 reviewer Agent：A、B 使用 `fork_turns=none`；C 在 A/B 锁定后创建，只看结构化分歧。

这些 reviewer：

- 不修改仓库，不提交，不接触 blind map；
- 只读取净化后的匿名 packet；
- 只把结构化结果返回给当前阶段执行Agent；
- 不得由当前阶段执行Agent自己生成三份 JSON 冒充独立评审。

主控只验收 reviewer/task ID、packet hash、响应 hash和 schema，不参与评分。
reviewer 每次 spawn 先有 durable generation intent；明确 `SPAWN_REJECTED_CONFIRMED_NO_AGENT` 才可按阶段上限开下一 generation，`RESPONSE_PENDING` 继续等待同一 task，`SPAWN_AMBIGUOUS` 立即协议暂停且不得重试。精确状态机由 P02 冻结，主控不得替 executor 猜测 spawn 是否成功。

## 4. 顺序与阶段入口

| 阶段 | 独立计划 | 执行者 | 唯一完成目标 |
| --- | --- | --- | --- |
| P01 | `plan/E01_01_REPOSITORY_AUTHORITY_AUDIT.md` | `e01_p01_executor` | 锁定产品、语料、标注、历史结果和上游能力 |
| P02 | `plan/E01_02_CONTROL_CONTRACTS_SCHEMAS.md` | `e01_p02_executor` | 建立状态、ledger、receipt、metric registry 和 verifier |
| P03 | `plan/E01_03_PDF_METRIC_CORE.md` | `e01_p03_executor` | 实现并冻结 PDF 抽取、几何与结构核心 |
| P04 | `plan/E01_04_CONTINUITY_TERMINOLOGY_CORE.md` | `e01_p04_executor` | 实现并冻结接缝、LTCR、术语和 mid-unit 核心 |
| P05 | `plan/E01_05_GEMBA_EVALUATOR_BUILD.md` | `e01_p05_executor` | 实现并离线冻结自定义 GPT-4o 自动 MQM evaluator |
| P06 | `plan/E01_06_PROXY_CAPABILITY_REPORT_BUILD.md` | `e01_p06_executor` | 实现代理评审、能力探针、pathology 和报告骨架 |
| P07 | `plan/E01_07_SOURCE_ONLY_FREEZE.md` | `e01_p07_executor`，内部创建只读 A/B/C | 冻结所有 source-only operand、glossary 和分母 |
| P08 | `plan/E01_08_TRANSLATION_LAUNCHER_PREFLIGHT.md` | `e01_p08_executor` | 实现并零付费验收安全 launcher 和一次启动协议 |
| P09 | `plan/E01_09_GPT4O_TRANSLATION_RUN.md` | `e01_p09_executor` | 12 份语料分别进行一次已授权的 BabelDOC 启动 |
| P10 | `plan/E01_10_TWO_ARM_INTAKE_BLINDING.md` | `e01_p10_executor` | 锁定两臂产物、固定 item universe 和盲化映射 |
| P11 | `plan/E01_11_PDF_LAYOUT_COMPLETENESS_RUN.md` | `e01_p11_executor` | 实跑 PDF 几何、结构、硬守恒与确定性缺陷指标 |
| P12 | `plan/E01_12_CONTINUITY_TERMINOLOGY_RUN.md` | `e01_p12_executor` | 实跑接缝捕获、LTCR、术语和 mid-unit 指标 |
| P13 | `plan/E01_13_GEMBA_MQM_RUN.md` | `e01_p13_executor` | 对固定接缝全集实跑自定义 GPT-4o 自动 MQM |
| P14 | `plan/E01_14_AGENT_PROXY_REVIEW_RUN.md` | `e01_p14_executor`，内部创建只读 A/B/C | 全量代理批阅、裁决与一致性统计 |
| P15 | `plan/E01_15_CAPABILITY_PATHOLOGY_RUN.md` | `e01_p15_executor`，内部创建只读 A/B/C | 执行缺失机制探针、消融可用性和病理失败分析 |
| P16 | `plan/E01_16_FINAL_AGGREGATION_QA.md` | `e01_p16_executor` | 聚合、完整性核对、产品树复核和最终报告 |

必须严格顺序执行。P07 之后所有评测定义与分母已冻结；P09 之后不得为迎合结果修改 metric、prompt、rubric、launcher 或 run manifest。

## 5. 首次派发模板

主控为P01创建专用executor；调用必须使用`fork_turns=none`：

```text
collaboration.spawn_agent({
  task_name: "e01_p01_executor",
  message: exact_P01_dispatch_message,
  fork_turns: "none"
})
```

若协作接口只在 `spawn_agent` 返回后才给真实 agent ID，初始 message 中该变量必须写字面量 `PENDING_BIND`，并明确“不得读业务输入或写文件”。主控拿到返回 ID 后立即用一次 `followup_task` 只发送 `E01_EXECUTOR_AGENT_ID=<returned id>` 与 `START_DISPATCH=true`；executor 验证 task name/ID 后才执行变量检查和 preflight。不得用自造 UUID、计划内 task name 或 receipt 写入者猜测值代替真实返回 ID。这个绑定动作属于“开启本阶段”，不是开发或验收。

P02–P16逐阶段使用同一调用形状，只替换`task_name=e01_pXX_executor`与完整stage message。当前阶段修复或恢复使用`followup_task`发给当前stage Agent；阶段验收通过后不得再向它派发下一计划。
P01 的 `NEW_AFTER_DISPOSITION`/`RESUME_OPEN` followup 还必须显式传回 seed 已锁定的 `E01_BATCH_ID`；初始 NEW 不预造 batch ID，由 P01 pre-identity bootstrap唯一生成。

```text
你是 E01 P01 专用写入执行者 e01_p01_executor。
完整读取 plan/E01_01_REPOSITORY_AUTHORITY_AUDIT.md，只执行 P01。
固定使用当前 repo、branch 和 worktree；不得创建 branch/worktree，不得 push。
本次主控显式派发以下值；不得自行发现、替换或递增：
E01_REPO_ROOT=<主控以 git rev-parse --show-toplevel 得到的 canonical absolute path>
E01_STAGE_PLAN=plan/E01_01_REPOSITORY_AUTHORITY_AUDIT.md
E01_ACCEPTED_HEAD=<派发瞬间的 git rev-parse HEAD；P01 的逻辑前驱锚点也是 batch initial HEAD>
E01_BASE_SHA=<派发瞬间的 git rev-parse HEAD；NEW 时必须等于 E01_ACCEPTED_HEAD>
E01_STAGE_ID=P01
E01_ATTEMPT_ID=attempt-001
E01_ATTEMPT_MODE=NEW
E01_DISPATCH_GENERATION=000001
E01_EXECUTOR_AGENT_ID=<返回 ID；若初始调用尚未知则 PENDING_BIND，等待绑定 followup>
E01_CONTROLLER_DISPOSITION=NONE
E01_CONTROLLER_DISPOSITION_SHA256=NONE
完成允许的 tracked changes和提交，写 stage receipt，然后停止。
不得执行 P02。不得把自检写成 PASS；只可报告 READY_FOR_VALIDATION 或明确的 BLOCKED_*。
长任务不设 600 秒总超时；turn 结束后依据 journal 恢复。
```

后续每一阶段都创建新的`e01_pXX_executor`，并把下列完整冻结变量与该阶段独立计划一并放入首次message；不得只发“继续”：

```text
直接前驱 Pxx 已由主控验收。固定 batch_id=$E01_BATCH_ID、逻辑前驱 accepted HEAD=$E01_ACCEPTED_HEAD。
本次派发同时给出且只允许使用以下主控冻结值：
E01_REPO_ROOT=$E01_REPO_ROOT
E01_BATCH_ID=$E01_BATCH_ID
E01_ACCEPTED_HEAD=$E01_ACCEPTED_HEAD
E01_STAGE_PLAN=$E01_STAGE_PLAN
E01_BASE_SHA=$E01_BASE_SHA
E01_STAGE_ID=$E01_STAGE_ID
E01_ATTEMPT_ID=$E01_ATTEMPT_ID
E01_ATTEMPT_MODE=$E01_ATTEMPT_MODE
E01_DISPATCH_GENERATION=$E01_DISPATCH_GENERATION
E01_EXECUTOR_AGENT_ID=$E01_EXECUTOR_AGENT_ID  # 返回 ID；初始未知时按上文两步绑定
E01_CONTROLLER_DISPOSITION=$E01_CONTROLLER_DISPOSITION
E01_CONTROLLER_DISPOSITION_SHA256=$E01_CONTROLLER_DISPOSITION_SHA256
E01_PREV_ACCEPTANCE=$E01_PREV_ACCEPTANCE
E01_PREV_ACCEPTANCE_SHA256=$E01_PREV_ACCEPTANCE_SHA256
E01_PREV_RECEIPT=$E01_PREV_RECEIPT
E01_PREV_RECEIPT_SHA256=$E01_PREV_RECEIPT_SHA256
E01_PREV_HANDOFF=$E01_PREV_HANDOFF
E01_PREV_HANDOFF_SHA256=$E01_PREV_HANDOFF_SHA256
E01_PREV_ATTEMPT_ID=$E01_PREV_ATTEMPT_ID
完整读取主控本次附带的唯一下一阶段计划文件，只执行其中的 Pxx+1。
任何工作前先按计划中的精确只读 preflight 复核 controller acceptance、receipt、handoff 与 accepted HEAD 一致；preflight 失败时在 attempt 建立前停止，不写伪 receipt。preflight 通过后才建立 attempt dispatch identity。禁止扫描目录、解析 latest、按最大 attempt 号或 mtime 自行发现前置证据。
完成后写新 receipt 并停止，不得启动再下一阶段。
```

## 6. Receipt 与 handoff 合同

每次 attempt 的 receipt 固定写入：

```text
.runtime/e01/<batch_id>/control/stages/<stage_id>/attempt-<NNN>/receipt.json
```

字段至少包括：

```json
{
  "schema_version": "e01.stage_receipt.v1",
  "batch_id": "e01-...",
  "stage_id": "P01",
  "attempt_id": "attempt-001",
  "stage_plan_path": "plan/E01_01_REPOSITORY_AUTHORITY_AUDIT.md",
  "stage_plan_sha256": "...",
  "executor_agent_id": "...",
  "executor_name": "e01_p01_executor",
  "attempt": 1,
  "repo_realpath": "...",
  "branch": "...",
  "worktree_realpath": "...",
  "accepted_head_sha": "...",
  "attempt_origin_sha": "...",
  "last_dispatch_base_sha": "...",
  "head_sha": "...",
  "commits": [],
  "prior_accepted_receipts": [],
  "executor_outcome": "READY_FOR_VALIDATION",
  "input_artifacts": [],
  "output_artifacts": [],
  "tests": [],
  "invariants": {},
  "data_failures": [],
  "handoff_manifest_path": ".runtime/e01/e01-.../control/stages/P01/attempt-001/handoff_manifest.json",
  "handoff_manifest_sha256": "...",
  "block": null,
  "next_stage_suggested": "P02"
}
```

`executor_outcome` 只能为：

```text
READY_FOR_VALIDATION
BLOCKED_EXTERNAL
BLOCKED_AUTHORITY
BLOCKED_PERMISSION
BLOCKED_PLAN_AMBIGUITY
ABORTED_PROTOCOL
```

executor 不得写 `PASS`。只有 `READY_FOR_VALIDATION` receipt 的 `next_stage_suggested` 可为下一阶段；任何 `BLOCKED_*` 或 `ABORTED_PROTOCOL` 必须为 JSON `null`，P16 始终为 `null`。每阶段另生成 `handoff_manifest.json`，逐项包含 artifact ID、路径、SHA-256、字节数、producer stage、schema version 和 sensitivity。后续阶段开始时必须重新哈希全部输入。

`prior_accepted_receipts` 是按阶段号排序的对象数组，每项固定为 `stage_id`、`attempt_id`、`acceptance_path`、`acceptance_sha256`、`receipt_path`、`receipt_sha256`、`handoff_manifest_path`、`handoff_manifest_sha256`、`accepted_head_sha`。P01 必须为空；P02 必须只含 P01；依此递增。P16 receipt 必须含 P01--P15 全部 15 个已验收 predecessor 三件套及 controller acceptance hash，但不能包含自己的 hash。主控验收每阶段后，在以下 canonical 路径写只含验收事实的记录：

```text
.runtime/e01/<batch_id>/control/controller/accepted/<stage_id>.json
```

该记录固定包含 `schema_version=e01.controller_acceptance.v1`、`batch_id`、`stage_id`、`attempt_id`、`receipt_path`、主控重算的 `receipt_sha256`、`handoff_manifest_path`、主控重算的 `handoff_manifest_sha256`、`accepted_head_sha`、`acceptance_outcome`、`validation_intent_path/hash`、`verifier_index_path/hash`、`verifier_command_ids` 和 `created_at_utc`，拒绝未知字段。它是下一阶段唯一权威的“前阶段已验收”证据；receipt 或 executor 自述不能替代它。

主控只能按 6.2 的 validation intent → command results → sealed verifier index → acceptance 状态机调用 P01 bootstrap writer（仅 P01）或 P02 冻结的共同命令（P02--P16）。canonical 目标已存在时只允许 byte-identical idempotent success，任何不同字节均 `PAUSED_PROTOCOL`。主控随后重算 acceptance SHA-256，并在下一次派发中逐字传入上一节列出的 `E01_PREV_*` 值和 `E01_ACCEPTED_HEAD`。下一阶段的 verifier 必须同时重哈希这三个文件，验证 acceptance 内的 path/hash/attempt/head 与派发值完全一致，并验证 acceptance outcome 只能是 `STAGE_ACCEPTED` 或 `STAGE_ACCEPTED_WITH_DATA_FAILURES`。

receipt-chain verifier 必须逐阶段重哈希并验证每一个 controller acceptance record及其引用的 validation intent/sealed verifier index/result hashes，再由 record 验证对应 receipt 与 handoff；禁止从 receipt 单独推断 accepted、禁止“找最新”、禁止只验证链 tip。P01 无 predecessor，因此不接收任何 `E01_PREV_*`，其 `prior_accepted_receipts=[]`。

### 6.1 双 HEAD、Attempt 与恢复合同

主控每次派发都必须显式给出 `E01_STAGE_ID`、`E01_ATTEMPT_ID`、`E01_ATTEMPT_MODE`、`E01_DISPATCH_GENERATION`、`E01_ACCEPTED_HEAD` 和 `E01_BASE_SHA`。两个 HEAD 不得混用：

- `E01_ACCEPTED_HEAD` 是当前 stage 的逻辑前驱验收锚点；P01 为 batch initial HEAD，P02--P16 为直接前驱 controller acceptance 的 `accepted_head_sha`。同一 stage 的所有修复 attempt 和恢复 generation 均保持不变；allowlist、保护树、全阶段 diff 和最终连续 HEAD 链都从它计算。
- `E01_BASE_SHA` 是本次派发时当前 attempt 的工作基点，且必须等于派发瞬间的 current HEAD。它只用于证明本次恢复从哪一提交继续，绝不能替代逻辑前驱锚点做全阶段 scope diff。

mode 的封闭语义如下：

- `NEW` 只用于该 stage 的 `attempt-001`、`E01_DISPATCH_GENERATION=000001`；必须满足 `E01_BASE_SHA=E01_ACCEPTED_HEAD=current HEAD`，disposition 两变量为 `NONE`。
- `NEW_AFTER_DISPOSITION` 只用于连续的新 attempt、generation `000001`；必须重哈希 canonical disposition，并满足 `E01_BASE_SHA=current HEAD=closed receipt.head_sha`，而 `E01_ACCEPTED_HEAD` 仍等于该 stage 原逻辑前驱。disposition 必须绑定 closed receipt path/hash、底层 controller conclusion、获准 next attempt 和同一 logical accepted head。
- `RESUME_OPEN` 只允许恢复一个尚无 `receipt.json` 的同一 attempt；主控把 generation 递增一，`E01_BASE_SHA=current HEAD`。共同 init writer 必须验证该 HEAD 等于 attempt origin 或是其 descendant，并由已知 attempt 的 append-only dispatch/journal chain 绑定；若上一次 turn 已 commit 但未写 receipt，新 generation 可把这些尚未绑定的 descendant commits 作为 `RECOVERED_HEAD_ADVANCE` 记录后继续。不得丢弃、重写或仅因缺 receipt 否认这些 commits。
- 任意 `receipt.json` 一经 exclusive-create，不论 outcome 是 READY、blocked 还是 aborted，该 attempt 都永久关闭；修复或解除阻塞后必须由主控写 disposition，再派发 `NEW_AFTER_DISPOSITION`。
- `NEW`/`RESUME_OPEN` 的 disposition 两变量固定为字面量 `NONE`。executor 不得自行创建 disposition、递增 attempt/generation、复用已关闭 attempt 或发现所谓 latest。

每次 dispatch 在 attempt 内形成不可变 `dispatches/<generation>.json`；字段至少含 stage/attempt/generation、mode、accepted head、dispatched working base、current HEAD、disposition path/hash 和前一 generation hash。`init-stage-attempt` 对已有 identity 只读，不能为 RESUME 改写它；它只可 exclusive-create 下一份连续 dispatch record并把同一 record 以 `DISPATCH_BOUND` journal event绑定。共同 journal 的 canonical 位置、event enum、payload schema 和 writer/validator 由 P02 冻结；P01 使用等价 bootstrap。agent turn 结束不等于 attempt 关闭，只有 receipt 存在才关闭。

直接前驱 acceptance/receipt/handoff 的只读 preflight 必须发生在新 attempt identity 之前。若显式传入的 hash、path、accepted head 或完整 predecessor chain 漂移，executor 立即停止并把失败事实回报主控；因为 attempt 尚未创建，所以不生成 receipt、handoff、disposition或假 `ABORTED_PROTOCOL`。主控以 `PAUSED_PROTOCOL` 报告。只有 preflight 已通过、attempt 已 durable 后发生的阻塞，才按 receipt 合同闭环。

### 6.2 主控 validation 与 acceptance 的 durable 生产协议

每个待验收 attempt 的主控记录固定在：

```text
.runtime/e01/<batch_id>/control/controller/validation/<stage_id>/<attempt_id>/
  validation_intent.json
  verifier_results/<command_id>.json
  verifier_index.lock.json
```

禁止临时拼 verifier-index 环境变量或未落盘的命令清单。主控只能按以下状态机生产 acceptance：

1. 调用 `begin-controller-validation` exclusive-create `validation_intent.json`。它固定 `schema_version=e01.controller_validation_intent.v1`、batch/stage/attempt、receipt 与 handoff path/hash、expected HEAD、plan hash、按顺序且唯一的 `expected_command_ids[]`、`created_at_utc`；首次创建时生成一次 RFC 3339 UTC，恢复时读取并复用现有 bytes，不重新取时间。
2. 每条冻结只读验收命令都通过 `record-controller-verifier` 执行或登记，在 `verifier_results/<command_id>.json` exclusive-create 一份结果。结果只能含 intent hash、command ID、脱敏 `argv_redacted[]`、exit code、stdout/stderr SHA-256 和 byte counts；不得落密钥或原始输出。相同结果可 byte-identical idempotent success，不同结果必须启动新的 attempt，不能覆盖。
3. 全部 expected command 恰有一份 `exit_code=0` 结果后，调用 `seal-controller-verifier-index` exclusive-create `verifier_index.lock.json`。sealed index 按 intent 中顺序逐项保存 result path/hash，并重哈希 intent、receipt、handoff；缺项、extra、重复、非零退出或 hash 漂移都拒绝 seal。
4. acceptance writer 的合法参数恰为 `--validation-intent <canonical path>`、`--verifier-index <canonical sealed path>`、`--acceptance-outcome <STAGE_ACCEPTED|STAGE_ACCEPTED_WITH_DATA_FAILURES>` 和 `--out <canonical acceptance path>`。所有证据输入只来自前两个文件；writer自行重哈希并验证二者，从intent取得稳定`created_at_utc`和verifier command IDs，再exclusive-create `--out`。它不接受调用方另传timestamp、receipt、handoff、HEAD或command IDs；未sealed、outcome不合法、out路径非canonical或存在未列命令均拒绝。

P01 bootstrap 与 P02 后共同 CLI 都必须实现完全相同的四步语义；P02 可以用共同 schema 验证 P01 记录，但不得重写它们。

## 7. 主控验收循环

收到 receipt 后，主控按以下顺序验收：

1. receipt 存在、schema 合法、plan SHA 与当前文件一致；
2. `accepted_head_sha` 等于逻辑前驱 accepted HEAD；`attempt_origin_sha` 与各 dispatch record 合法，`last_dispatch_base_sha` 等于最后派发的 `E01_BASE_SHA`，`head_sha` 等于当前 HEAD；
3. 当前 branch/worktree 未改变，没有新 worktree；
4. tracked/staged 状态干净；允许的 runtime 与新输出可保持 untracked；
5. `git diff --check "$E01_ACCEPTED_HEAD..$E01_HEAD_SHA"` 通过；
6. 从逻辑前驱 `E01_ACCEPTED_HEAD` 到 `E01_HEAD_SHA` 的全部 changed paths 均落在该阶段 allowlist；不能只检查最后一次 resume 的工作基点；
7. 产品、标注和历史输出保护哈希不变；
8. 独立重跑该阶段列出的 controller 验收命令；
9. 重新计算 handoff 中每个 artifact hash；
10. 检查当前阶段没有启动下一阶段的产物或付费请求。

写 acceptance record 是验收成功后的独立 control-plane 动作，不属于 verifier。所有 verifier 进程必须满足第 8 节的 no-write 环境；主控须在 verifier 前后比较 tracked、staged 和 repo 内 untracked 清单，除预期已存在的 runtime 产物外不得新增任何 cache、lock 或 bytecode。

验收结论只能为：

- `STAGE_ACCEPTED`：实现与数据门禁均通过；
- `STAGE_ACCEPTED_WITH_DATA_FAILURES`：仅该阶段计划明确允许的上游数据失败，协议和记账完整；继续执行，但最终不能成为 `EXPERIMENT_PASS`；
- `REPAIR_REQUIRED`：实现、测试、范围或证据不符合计划；只发回当前阶段同一 Agent；
- `PAUSED_EXTERNAL`、`PAUSED_AUTHORITY`、`PAUSED_PERMISSION`、`PAUSED_PLAN_AMBIGUITY` 或 `PAUSED_PROTOCOL`：暂停并向用户报告。
- `PAUSED_NO_PROGRESS`：仅是主控防空转报告标签，必须同时保存并报告一个上述底层结论；不能写入 executor receipt、stage acceptance 或 batch `completion_outcome`。

executor outcome 到主控结论的映射是封闭的：`BLOCKED_EXTERNAL -> PAUSED_EXTERNAL`、`BLOCKED_AUTHORITY -> PAUSED_AUTHORITY`、`BLOCKED_PERMISSION -> PAUSED_PERMISSION`、`BLOCKED_PLAN_AMBIGUITY -> PAUSED_PLAN_AMBIGUITY`、`ABORTED_PROTOCOL -> PAUSED_PROTOCOL`。`READY_FOR_VALIDATION` 只能经 verifier 得出 accepted 或 `REPAIR_REQUIRED`，不能直接映射为 PASS。同一失败 fingerprint 连续两次且 HEAD、artifact hash 和日志均无变化时，停止空转并报告 `PAUSED_NO_PROGRESS`，但记录中还必须带上述实际底层结论；它不是 executor/completion outcome。

若一个已关闭 attempt 需要修复或解除阻塞，主控只能调用冻结 writer，不能手写 JSON。P01 使用 bootstrap 入口，P02--P16 使用共同入口；除命令前缀外，参数完全相同：

```bash
# P01:
E01_DISPOSITION_WRITER=(python -B evaluation/e01/bootstrap/write_p01_control.py write-controller-disposition)
# P02--P16:
# E01_DISPOSITION_WRITER=(uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-controller-disposition)

"${E01_DISPOSITION_WRITER[@]}" \
  --batch-id "$E01_BATCH_ID" --stage "$E01_STAGE_ID" \
  --closed-attempt-id "$E01_CLOSED_ATTEMPT_ID" \
  --receipt "$E01_CLOSED_RECEIPT" \
  --receipt-sha256 "$E01_CLOSED_RECEIPT_SHA256" \
  --controller-conclusion "$E01_CONTROLLER_CONCLUSION" \
  --authorized-next-attempt-id "$E01_AUTHORIZED_NEXT_ATTEMPT_ID" \
  --resolution-evidence-ref "$E01_RESOLUTION_EVIDENCE_REF" \
  --out ".runtime/e01/$E01_BATCH_ID/control/controller/dispositions/$E01_STAGE_ID/$E01_CLOSED_ATTEMPT_ID.json"
```

`--resolution-evidence-ref` 必须至少出现一次；有多项时重复该参数，不能传调用方自建的 index。每个 ref 必须是 repo-relative canonical path，且已经由该关闭 attempt 的 receipt/handoff、主控 canonical verifier result 或明确的外部阻塞解除凭证锁定；writer 做 containment 检查、重算 SHA-256、排序去重后写 `resolution_evidence_refs[] = [{path,sha256}]`。输出字段固定为 batch/stage、closed attempt、receipt path/hash、从 closed receipt 派生的 `logical_accepted_head_sha` 与 `closed_head_sha`、controller conclusion、`authorized_next_attempt_id`、稳定 `created_at_utc` 和上述 evidence refs。只有 `REPAIR_REQUIRED` 或五种 `PAUSED_*` 底层结论可产生 disposition；`PAUSED_NO_PROGRESS` 非法；next attempt 必须是关闭 attempt 的连续后继。canonical 目标使用 exclusive-create，已有文件仅允许业务输入相同且 bytes 完全一致的幂等重放。

## 8. 通用只读验收命令

P01 使用其自带的 bootstrap verifier。P02 起主控每阶段均先设置并校验环境变量，再运行：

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
: "${E01_ACCEPTED_HEAD:?set the logical predecessor accepted commit}"
: "${E01_BASE_SHA:?set the last controller-dispatched working base for this attempt}"
: "${E01_HEAD_SHA:?set E01_HEAD_SHA to the receipt head commit}"
: "${E01_STAGE_ID:?set E01_STAGE_ID to P02 through P16}"
: "${E01_RECEIPT:?set E01_RECEIPT to the repo-relative receipt path}"
case "$E01_STAGE_ID" in P0[2-9]|P1[0-6]) ;; *) exit 64 ;; esac
git cat-file -e "${E01_BASE_SHA}^{commit}"
git cat-file -e "${E01_ACCEPTED_HEAD}^{commit}"
git cat-file -e "${E01_HEAD_SHA}^{commit}"
test -f "$E01_RECEIPT"
printf '%s\n' "$E01_REPO_ROOT"
git symbolic-ref --quiet --short HEAD
git worktree list --porcelain
git status --porcelain=v1 --untracked-files=all
git merge-base --is-ancestor "$E01_ACCEPTED_HEAD" "$E01_BASE_SHA"
git merge-base --is-ancestor "$E01_BASE_SHA" "$E01_HEAD_SHA"
git diff --check "$E01_ACCEPTED_HEAD..$E01_HEAD_SHA"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "$E01_RECEIPT" --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-git-scope --stage "$E01_STAGE_ID" --accepted-head "$E01_ACCEPTED_HEAD" --head "$E01_HEAD_SHA"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "$E01_RECEIPT" --rehash-all
```

阶段自带的主控 pytest 命令也必须统一加 `uv run --frozen --no-sync` 和 `pytest -p no:cacheprovider`；不能执行 `uv sync`、依赖解析或任何可能改写 lock/environment 的命令。receipt 中声称命令已通过不能替代主控独立重跑。

## 9. 阻塞、失败与恢复

- 缺 source、历史 PDF、人工 authority 冲突或产品树不纯：付费前 `PAUSED_AUTHORITY`。
- 写入权限或受管理执行权限不足：`PAUSED_PERMISSION`；不得误写为 authority 或 external。
- 计划存在两个会改变实验语义的合法解释：`PAUSED_PLAN_AMBIGUITY`；不得由 executor 自行选一条。
- API key 缺失、401/403、quota、billing 或 model access：P09/P13 `PAUSED_EXTERNAL`；对应阶段同一 Agent恢复时只处理从未写launch intent的样本或未提交的evaluator item。
- sample-local 上游失败：不重跑该样本，继续剩余样本；P09 可 `STAGE_ACCEPTED_WITH_DATA_FAILURES`。这类失败影响 `run_valid`，但不得伪装成 evaluator/protocol failure。
- intent 与 process spawn 之间发生无法消歧的崩溃：`START_AMBIGUOUS`，停止剩余批次并请求用户决定，禁止自动重跑。
- evaluator、reviewer schema 或控制协议失败：属于 evaluator/protocol failure，只能按对应阶段计划的固定次数修复；不得无限重抽。
- 测评成功执行后发现缺陷、低分、术语不遵从或越过预注册质量阈值：属于 quality finding。对应 metric 仍可为 `SUCCESS`，在独立 `quality_outcome`/质量门禁中记账，不得改写为 `FAILED`，也不得因此重跑翻译或评分。
- 发现已经有 controller acceptance 的上游阶段实现错误：当前 batch 标记 `PAUSED_PROTOCOL`，不得重开该 stage、覆盖 canonical acceptance 或在同一 batch 改写链。主控报告用户，由用户决定是否以修复后的 plan/code 启动全新 batch；未获新 batch 授权不得继续。
- 任何计划文件 hash 漂移：`PAUSED_PROTOCOL`。executor 无权修改 `plan/**`。
- 外部阻塞发生前已经 spawn 过一个或多个 BabelDOC 进程或已提交过 evaluator request，并不允许把历史事实抹成“未开始”。P16 的 batch accounting 必须保留 process/request ledger，同时令 `completion_outcome=BLOCKED_EXTERNAL`；四个总体布尔值按事实计算，不能因存在部分付费动作而强制写 `COMPLETE_PARTIAL` 或 PASS。

## 10. 总体状态

四个总状态分别记账：

```text
attempt_complete:
  固定 12 个样本均有 durable intent 和无歧义 terminal attempt state
  每个样本 process_spawn_count 必须恰好等于 1，全批没有重复启动
  任何 process_spawn_count=0、START_AMBIGUOUS、未落终态或共享阻塞后未尝试样本都会使其为 false

run_valid:
  attempt_complete=true
  12/12 新样本均生成通过 P09 身份、可打开性、页数和必需 sidecar 验收的 PDF
  无 launch-protocol ambiguity 或 output identity 冲突

evaluation_complete:
  P07/P10 冻结的全部 item universe 与 metric-row key universe 均被逐项记账
  所有登记 handler 对每个声明的 arm/subtype/stratum 产生一个且仅一个合法终态
  无静默缺行、重复 terminal row、未决 reviewer item 或未决 paid-evaluator item

experiment_pass:
  attempt_complete=true
  run_valid=true
  evaluation_complete=true
  evaluator/protocol FAILED handler/item/reviewer=0
  unexpected UNSUPPORTED/NOT_APPLICABLE/NOT_EVALUABLE=0
  产品与数据保护哈希不变
```

质量结论另记 `quality_gate_pass`，由预注册阈值逐项计算；低质量、可见缺陷或术语不遵从不会把一次方法学有效的实验改写成 protocol failure。若 `attempt_complete=true` 但 `run_valid=false`，仍继续对可用结果和失败项完成全量记账，最终状态为 `COMPLETE_PARTIAL`，不得称为实验通过。

batch `completion_outcome` 的封闭枚举为 `EXPERIMENT_PASS`、`COMPLETE_PARTIAL`、`BLOCKED_EXTERNAL`、`BLOCKED_AUTHORITY`、`BLOCKED_PERMISSION`、`BLOCKED_PLAN_AMBIGUITY`、`ABORTED_PROTOCOL`；优先级为 protocol abort > plan ambiguity > permission block > authority block > external block > experiment pass > complete partial。`PAUSED_NO_PROGRESS` 永远不进入该枚举，而是映射并保留其底层 block outcome。

## 11. 最终停止条件

只有 P16 被验收后才能结束。P16 receipt 必须先封存并逐项验证 P01--P15 controller acceptance、receipt、handoff hashes；主控重算 P16 三件套及其 acceptance hash 后，原子写入：

```text
.runtime/e01/<batch_id>/control/controller/final_acceptance.json
```

该文件使用 `e01.controller_final.v1`，包含 P01--P16 共 16 个 `stage_id -> {attempt_id, acceptance_sha256, receipt_sha256, handoff_manifest_sha256}`、final accepted HEAD、四个总体状态、`completion_outcome`、`quality_gate_pass`、产品/数据保护复核结果和最终报告 hash。只有这个 controller final record 可以补入 P16 receipt 无法自载的 P16 hash；不得回写 P16 receipt。

主控必须使用P02已验收实现的唯一命令，不得手工拼JSON：

```bash
E01_P16_ACCEPTANCE=".runtime/e01/${E01_BATCH_ID}/control/controller/accepted/P16.json"
E01_RUN_ACCEPTANCE="evaluation/e01/reports/${E01_BATCH_ID}/final/run_acceptance.json"
E01_FINAL_MANIFEST="evaluation/e01/reports/${E01_BATCH_ID}/final/artifact_manifest.json"
E01_CONTROLLER_FINAL=".runtime/e01/${E01_BATCH_ID}/control/controller/final_acceptance.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-controller-final \
  --batch-id "${E01_BATCH_ID}" \
  --p16-acceptance "${E01_P16_ACCEPTANCE}" \
  --run-acceptance "${E01_RUN_ACCEPTANCE}" \
  --final-artifact-manifest "${E01_FINAL_MANIFEST}" \
  --out "${E01_CONTROLLER_FINAL}"
```

`run_acceptance.json`与`artifact_manifest.json`必须是P16 receipt/handoff逐项哈希绑定的精确路径；若路径或hash不符，P16验收失败，主控不得猜路径或改参数。

主控最终必须报告：

- accepted HEAD、branch、worktree；
- 16 个阶段各自的验收结论和 receipt hash；
- `completion_outcome`、`attempt_complete`、`run_valid`、`evaluation_complete`、`experiment_pass`、`quality_gate_pass`；
- 翻译成功/失败数、意外 unsupported/不可评价数、review failure 数；
- 产品、标注、历史结果是否保持原 hash；
- 最终报告路径。

主控不能把 `COMPLETE_PARTIAL` 改写为 PASS。
