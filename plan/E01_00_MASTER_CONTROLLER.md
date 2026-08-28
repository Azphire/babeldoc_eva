# E01 主控计划：纯上游 BabelDOC 全量测评（精简版）

- 版本：2026-08-28 rev.11-single-arm
- 计划集：本目录 `E01_00` 至 `E01_08`，共9份
- 被测系统：当前仓库中的纯上游 BabelDOC；不得修改 `babeldoc/**`
- 范围：12份语料全部重新翻译并实跑；只评测本轮新译文；不读取或比较历史译文；不执行留一刊物
- 原则：这是研究测评，不建设生产级控制平台

## 1. 主控唯一职责

主控只负责：

1. 按 P01→P08 顺序创建阶段专用 Agent；
2. 把对应独立计划全文和仓库绝对路径发给 Agent；
3. 等待 Agent 写出 `.runtime/e01/stages/Pxx/result.json`；
4. 运行阶段计划列出的少量验收命令；
5. 验收通过后启动下一阶段；失败时只让当前阶段 Agent 修复；
6. API 认证、额度或模型不可用时暂停并报告用户。

主控不得开发、翻译、评分、修改结果、代替 Reviewer 或提前启动后续阶段。

## 2. 明确删除的工程要求

所有阶段都禁止自行增加下列门禁或测试：

- symlink、junction、hardlink、realpath 越界、大小写碰撞测试；
- Windows Developer Mode、`Create symbolic links` 或管理员权限要求；
- 目录 `fsync`、原子 rename、崩溃窗口、进程 attach/reconcile 测试；
- attempt/dispatch generation、hash-chain journal、controller disposition；
- 多 worktree、多分支、发布兼容、跨平台安装、并发写入测试；
- 大量 schema 负例、随机测试、模糊测试和无关安全扫描；
- 为证明“工具稳定”而建立生产级缓存、锁服务或恢复服务。

路径只需由 `Path.is_file()`/`Path.is_dir()` 确认存在，并能正常读取或写入。输入身份使用文件名和 SHA-256；无需测试特殊文件系统对象。

## 3. 必须保留的最小检查

只有以下检查可以阻塞阶段：

1. 12份 source 和人工标注的身份/数量不符；
2. 指标核心公式的最小确定性样例失败；
3. GPT-4o 运行可能重复启动同一样本；
4. 输出 PDF 缺失、打不开或无法与样本对应；
5. 固定评分全集有漏项、重复项或未解释终态；
6. Reviewer A/B 并非独立执行，或 C 看到了非分歧项目；
7. 最终汇总的分子、分母和原子结果无法回算；
8. `babeldoc/**`、`reviews/**`、`corpus/**` 或范围外的历史结果被修改。

质量得分差、上游不支持某能力、单份 PDF 运行失败均不是 harness 失败。它们必须记入结果并继续处理其他样本。

## 4. Agent 顺序

| 阶段 | 执行计划 | 任务 |
| --- | --- | --- |
| P01 | `E01_01_INPUT_AUDIT.md` | 盘点12份语料、标注和上游 CLI 能力 |
| P02 | `E01_02_EVALUATOR_BUILD.md` | 实现确定性 PDF、连续性、术语和汇总 evaluator |
| P03 | `E01_03_SOURCE_FREEZE.md` | 在读取新译文前冻结 source-only 分母与 Agent 补判 |
| P04 | `E01_04_GPT4O_TRANSLATION.md` | 12份语料各启动一次 GPT-4o BabelDOC 翻译 |
| P05 | `E01_05_DETERMINISTIC_EVALUATION.md` | 实跑 PDF、结构、接缝、LTCR 和术语测评 |
| P06 | `E01_06_AUTOMATED_MQM.md` | 对固定接缝全集运行 GPT-4o 自动 MQM |
| P07 | `E01_07_AGENT_PROXY_AND_CAPABILITY.md` | Agent 代替人工批阅并执行能力/病理分析 |
| P08 | `E01_08_FINAL_AGGREGATION.md` | 汇总所有结果、核对完整性并生成最终报告 |

每阶段使用新的写入 Agent，名称固定为 `e01_pXX_executor`，`fork_turns=none`。阶段 Agent 完成后停止，不得启动下一阶段。P03/P07 内部需要独立评价时，可创建只读 Reviewer A、B、C。

## 5. 主控派发模板

```text
你是 E01 PXX 专用执行 Agent e01_pXX_executor。
完整读取 plan/E01_XX_....md，只执行该阶段。
仓库根目录：<absolute repo root>
当前基准提交：<git rev-parse HEAD>
不得修改 babeldoc/**、reviews/**、corpus/**、examples/ci/output_baseline/**。
不要增加计划未要求的测试、控制协议或平台权限门禁。
完成实现和实跑后写 .runtime/e01/stages/PXX/result.json，然后停止。
不要启动下一阶段。
```

`result.json` 只需包含：

```json
{
  "stage": "PXX",
  "status": "READY|BLOCKED",
  "summary": "short text",
  "outputs": ["repo-relative path"],
  "checks": [{"name": "...", "passed": true}],
  "data_failures": []
}
```

不需要 receipt、handoff、journal、attempt identity 或 acceptance 文件。

## 6. 主控验收

每阶段只做四项通用验收：

```bash
python -m json.tool ".runtime/e01/stages/PXX/result.json" > /dev/null
git diff --check
git status --short
git diff --name-only <stage-base>..HEAD
```

随后运行该阶段明确列出的1–3条业务验收命令。主控检查：

- `result.json.status=READY`；
- 输出文件存在且能被对应 verifier 读取；
- changed paths 只落在该阶段计划的 allowlist；
- 被保护目录没有变化；
- 当前阶段没有创建后续阶段结果。

允许的主控结论只有：

- `STAGE_ACCEPTED`：开启下一阶段；
- `REPAIR_REQUIRED`：把失败项发回同一阶段 Agent；
- `PAUSED_EXTERNAL`：认证、额度、模型或网络阻塞；
- `PAUSED_INPUT`：必要语料或标注缺失；
- `PAUSED_PERMISSION`：普通文件确实无法读写。不得因 symlink 测试、目录同步或可选平台能力使用此状态。

## 7. 总体完成条件

P08 只有在以下事实均成立时才能完成：

- 12份 source 均进入一次 BabelDOC 启动，或因共享外部阻塞明确未启动；
- 本轮 `gpt4o_terms` arm 的所有可用 PDF 已完成确定性测评；
- 固定接缝全集已完成自动 MQM 或记录逐项外部失败；
- 所有需人工批阅项都有 Agent A/B，分歧项有 C；
- 所有非留一刊物指标都有数值、`N/A_UNSUPPORTED`、`N/A_NO_CASE`、`NOT_EVALUABLE` 或 `RUNTIME_FAILED` 之一；
- 最终报告明确区分确定性指标、GPT-4o 自动评分和 Agent 代理人工评分；
- 不把纯上游缺失的 ArticleIR、Repair、两遍式 HITL 等能力记成0分。

完成后主控停止，不再修改结果。
