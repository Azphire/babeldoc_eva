# T5-01：十二份语料全测评、baseline 复测与配对报告

## 1. 执行方式

本计划由一个 Codex 执行者从代码修改到最终报告一次完成，不设主控，不拆成多批计划。
执行者负责：

1. 修改评价 harness，使 `examples/ci/output_T5` 的十二份语料都进入正式 manifest。
2. 运行 T5 全测评和逐页 Agent 代批。
3. 运行所有适用的 T5 接缝 MQM。
4. 对十二份历史 baseline 运行同口径公共测评。
5. 用 T5 的接缝全集评价 baseline；仅重跑新增或发生变化的接缝。
6. 生成逐页、逐接缝、逐文档、全局汇总和 T5 对 baseline 的配对报告。
7. 验证账目后提交一个 commit，不 push。

API 调用、向评价模型发送原文、译文、PDF 或渲染页面均已获得本批次授权。离线预检通过后直接连续执行，
不再逐语料、逐页或逐接缝请求授权。密钥只从环境变量读取，日志和报告不得记录密钥。

## 2. 当前代码基线与必须修正的问题

从提交 `e4d8698a9f896f64e55e6fe17ab8e56a9ea7c528` 开始执行。

现有 T4 profile 会把没有 `joint_success` chain 的文档从正式 manifest 排除，因此这些文档连页面、版面、
文本层和 Agent 可见缺陷测评也没有参加。T5 必须修正为：

- 十二份文档全部进入正式 manifest 和全测评；
- chain 数可以为零；
- 零 chain 文档只跳过 T5 MQM 和 baseline 同接缝 MQM；
- 零 chain 文档仍出现在逐页明细、逐文档汇总和总报告中；
- 报告明确写 `N_A_NO_CHAIN`，不能静默删项，也不能将其计作 0 分。

以下位置含 T3/T4 硬编码，需要改为由 manifest 的 `run_id`、`profile` 和动态计数驱动：

- `evaluation/harness/cli.py`
- `evaluation/harness/deterministic.py`
- `evaluation/harness/e01_bridge.py`
- `evaluation/harness/packets.py`
- `evaluation/harness/final.py`
- `evaluation/harness/mqm_report.py`
- `evaluation/harness/baseline_seam_mqm.py`
- `evaluation/harness/verify.py`

保留 T3、T4 历史报告和结果，不覆盖、不回写。

## 3. 输入与文档全集

### 3.1 T5 输入

输入根目录固定为：

```text
examples/ci/output_T5
```

新增 `evaluation/profiles/project_t5.py`。profile 在运行时发现样本目录，并对每份样本冻结：

- `document_id` 和语言方向；
- source PDF、target PDF；
- `*.decisions.json`；
- tracking、minimal-run、chain report 以及现有 evaluator 使用的其他 sidecar；
- 每个输入文件的相对路径、SHA-256、页数；
- `joint_success` chain 数和 member 数；
- 缺失的可选 sidecar 及其对应 typed N/A 原因。

准备阶段必须发现恰好十二份样本。预期文档全集为：

```text
ABB-zh
AramcoWorld-en-v2
CERNCourier-en
Courier-en
Courier-zh
FD-en-v2
HuaweiTech-zh
ITU-zh
Vogue-en
WIPO-zh
bull-zh
fd-zh
```

若本地目录名与上述集合不同，停止在离线预检，不调用 API；报告实际集合、缺少项和多出项。不得为了凑够
十二份而猜测或改名。

### 3.2 baseline 输入

baseline 权威 manifest 使用：

```text
.runtime/e01/translation/run_manifest.json
```

目标 PDF 来自历史 `examples/ci/output_baseline` 对应路径。baseline 文档集合必须与 T5 十二份文档一一对应，
并在调用 API 前校验 source PDF SHA-256 相等。source 不同的文档停止配对并报告，不能做近似映射。

## 4. T5 全测评具体测什么

每份文档运行现有 harness 中所有适用 evaluator。缺失 operand 的项目保留 typed N/A 和证据，不能用 0 填充。

| 测评组                   | 测量内容                                                     | 复用方式                                               |
| ------------------------ | ------------------------------------------------------------ | ------------------------------------------------------ |
| PDF 硬检查               | 页数、页面尺寸、PDF 可打开、文本层可搜索/可选择              | 复用现有 common evaluator                              |
| Reference-free Overlap   | 目标页内文本块与图像框是否互相侵占；按元素数归一化，越低越好 | 复用现有 target-only box inventory 和实现              |
| Reference-free Alignment | 目标页元素的左/中/右、上/中/下公共轴对齐程度；按元素数归一化，越低越好 | 复用现有 target-only 实现                              |
| 固定元素 IoU             | source 与 target 中同一图像、页眉页脚等无移动许可元素是否留在原位，越高越好 | 复用现有 fixed-element matcher；不得用于重排文本       |
| 可见页面质量             | 页面整体排版 1–5 分，以及异常留白、碎片、溢出、可见重叠四个布尔项 | 复用 page_visual packet，A/B 独立 Agent 代批，分歧交 C |
| ArticleIR/文章链         | article 恢复、链覆盖、member 连接和顺序是否符合 sidecar 真值 | 复用 project trace evaluator                           |
| 页面/元素分类            | 页面类型和元素角色判断是否正确                               | 复用分类 evaluator 和 Agent proxy                      |
| 决策遵从                 | decisions 中规定的翻译、保留、字体和结构决定是否在输出中落实 | 复用 decision compliance evaluator                     |
| 字体与版式               | drop cap、字号层级、字体和视觉排版约束是否保留               | 复用 typography/drop-cap evaluator 与 Agent proxy      |
| Repair                   | 有 repair operand 时评价触发、修复和结果；无 operand 时记 typed N/A | 复用 repair trace evaluator                            |
| 接缝 MQM                 | 同一文章跨元素/栏/页连接后，译文在接缝处的准确、流畅和连贯程度 | 复用 MQM v2 prompt、预拼接器和选定模型                 |

Reference-free 版面指标继续使用现有归一化定义：

```text
Overlap = (1/N) * sum_i sum_(j != i) area(si ∩ sj) / area(si)
Alignment = (1/N) * sum_i min(g(dxL), g(dxC), g(dxR), g(dyT), g(dyC), g(dyB))
g(x) = -log(1-x)
```

两项只在目标页内比较元素。固定元素 IoU 做 source-to-target 比较。legacy overlap/alignment 仍可保留为诊断数据，
不得进入正式汇总和 paired comparison。

## 5. 允许零接缝的 T5 profile

实现以下最小改动：

1. CLI `prepare --profile` 增加 `project_t5`。
2. packet 可读前缀从 manifest 的 `run_id` 生成，本批为 `T5`，删除 T3/T4 二选一判断。
3. arm/report 标题由 manifest 生成，本批为 `project_T5`。
4. `project_t5` 的 verifier 要求十二份文档；每份 chain 数允许 `>= 0`。
5. MQM packet 只为 `joint_success` chain 创建；零 chain 文档写入 MQM coverage 表，状态为
   `N_A_NO_CHAIN`。
6. Agent proxy 的页面、元素、页面类型、drop-cap 和 typography packet 仍覆盖十二份文档的适用全集。
7. baseline mapper 允许部分文档有零 chain；只要求所有非零 chain 的 member 完成映射。

不要修改上游翻译项目代码，不重新翻译 T5，不使用 symlink、worktree、目录 fsync、批次 seed 或跨平台持久化自测。

## 6. T5 MQM 执行口径

继续使用已经校准并冻结的：

```text
evaluation/runs/mqm_v2_calibration/model_selection.json
```

执行模型和参数以该文件的唯一 `SELECTED` 记录为准；当前选择为 `gpt-5.6-luna`、medium reasoning。
不再重新校准模型。

对每条 `joint_success` chain：

1. 按 source refs 的冻结顺序读取完整 source member。
2. 在本地按相同顺序读取并拼接 target member。
3. 本地完成连字符、空格和段落边界的既有规范化。
4. 计算并记录 source refs、source hash、member target hash、joined target hash。
5. 只把“完整原文 + 已拼好的完整译文 + few-shot + 评分说明”交给 MQM 模型。
6. 模型不得自行寻找片段、决定顺序或拼接全文。
7. 保存 adequacy、fluency、coherence、penalty、omission、duplication、boundary_break 和错误清单。

单条失败记录错误并继续其他条目。认证、余额、模型不可用等共享 API 故障停止剩余付费调用，保留可恢复结果；
修复共享故障后只运行 incomplete 项，已经 `SCORED` 的条目不得重复计费。

## 7. 页面 Agent 代批

每一页都必须得到可见页面质量评价。沿用现有盲化协议：

- A、B 独立查看 source page 与当前 arm 的 target page；
- 各自给 `layout_quality` 1–5 整数分；
- 各自判断 abnormal whitespace、fragments、overflow、overlap；
- 各自写一段简短证据说明；
- substantive disagreement 才交 C；
- 最终值和 A/B/C provenance 全部落盘。

执行 Codex 可直接启动审阅 Agent，并向其发送 PDF 页面内容或渲染页面，无需人工授权。审阅 Agent 只接收盲化 packet，
不得看到 `T5`、`baseline`、其他审阅结果或总分。

## 8. baseline 全测评与同接缝 MQM

### 8.1 baseline 公共测评

在 T5 完成后建立独立目录：

```text
evaluation/runs/project_T5/baseline_reference
```

对十二份 baseline 输出重新计算与 T5 可直接比较的公共项目：

- PDF 硬检查和文本层；
- target-only reference-free Overlap/Alignment；
- 固定元素 IoU；
- 确定性可疑缺陷 census；
- 每页 page_visual A/B/C Agent 代批。

ArticleIR、repair、项目 decisions 和项目 sidecar 专属指标若 baseline 没有同口径 operand，记
`N_A_UNSUPPORTED`，不得进入 paired delta。baseline 也要生成十二份文档的逐页明细。

### 8.2 baseline MQM 使用 T5 接缝全集

baseline MQM 的 source seam universe 完全来自本次 T5 manifest。对零 chain 文档写
`N_A_NO_CHAIN` 并跳过。对有 chain 文档，把每个 source member 映射到同一 source PDF 对应的 baseline tracking，
在本地按 T5 source refs 顺序拼好 baseline 译文后再调用同一 MQM v2 evaluator。

映射只接受以下顺序：

1. 相同 source ref；
2. 规范化 source 全文严格相等；
3. 唯一的双向全文包含。

无法唯一映射的 member 保留在分母，状态记 `UNMAPPED`，并在调用 API 前报告；不得从 PDF 邻近文本猜测译文。

### 8.3 baseline MQM 的复用与重跑规则

新增 chain fingerprint：

```text
SHA256(document_id + boundary_kind + ordered_source_refs + normalized_full_source)
```

扫描已有 `evaluation/runs/*/baseline_same_seams`。一条历史 baseline MQM 只有同时满足以下条件才可复用：

- chain fingerprint 相同；
- baseline joined target hash 相同；
- prompt SHA、model、reasoning effort 和 token 参数相同；
- 历史终态为 `SCORED`；
- 历史 JSON 能通过当前 schema 校验。

满足全部条件时复制评分到本批结果，并记录 `reused_from`、历史 item id 和历史结果 hash，不调用 API。
以下任一变化都必须重新调用模型：chain member、顺序、source 内容、baseline 拼接译文、prompt、模型或参数。
已经从 T5 universe 移除的旧 chain 只列在变更清单中，不进入本批分母，也不调用 API。

输出 `chain_change_inventory.csv`，每条 T5 chain 标记：

```text
NEW | CHANGED | REUSED_IDENTICAL
```

并记录变化原因。账目必须满足：

```text
T5 chain 总数 = baseline 新评分数 + baseline 复用数 + baseline 映射失败数
```

## 9. 报告要求

### 9.1 T5 逐页明细

生成：

```text
evaluation/runs/project_T5/final/page_scores_detailed.md
evaluation/runs/project_T5/final/page_scores_detailed.csv
```

按十二份文档分节，每个 target page 恰有一行，至少包含：

- document id、page number；
- reference-free Overlap、Alignment；
- page_visual layout quality 1–5；
- abnormal whitespace、fragments、overflow、overlap 最终判定；
- text searchable、text selectable；
- source/target page width 和 height；
- fixed image count、matched count、mean IoU、asset presence、position pass；
- 确定性 defect census 数量，并标记 `diagnostic_only`；
- A/B/C 审阅 provenance 和简短 rationale。

某页没有固定元素时，对应字段写 `N_A_NO_FIXED_ELEMENT`。不得写 0 IoU。

### 9.2 T5 逐接缝 MQM

生成：

```text
evaluation/runs/project_T5/final/mqm_T5_detailed.md
evaluation/runs/project_T5/final/mqm_T5_items.jsonl
```

每条接缝单独成节，完整展示：

- document、chain id、boundary kind、source refs；
- 原文全文；
- 本地预拼好的译文全文；
- adequacy、fluency、coherence、penalty；
- omission、duplication、boundary_break；
- 每个 error 的 category、severity、说明；
- prompt SHA、model、item status。

长文本使用段落块，不塞入横向 Markdown 表。零接缝文档在开头的 coverage 表中列出。

### 9.3 baseline 明细

生成：

```text
evaluation/runs/project_T5/baseline_reference/page_scores_detailed.md
evaluation/runs/project_T5/baseline_reference/page_scores_detailed.csv
evaluation/runs/project_T5/baseline_same_seams/mqm_baseline_detailed.md
evaluation/runs/project_T5/baseline_same_seams/mqm_baseline_items.jsonl
```

baseline 逐页字段与 T5 同口径。baseline MQM 每条也必须展示完整原文、完整预拼译文、全部评分、flags、errors，
并标明 `NEW`、`CHANGED` 或 `REUSED_IDENTICAL`。

### 9.4 汇总与对比

生成：

```text
evaluation/runs/project_T5/final/evaluation_report.md
evaluation/runs/project_T5/baseline_reference/evaluation_report.md
evaluation/runs/project_T5/comparison/T5_vs_baseline_summary.md
evaluation/runs/project_T5/comparison/page_paired_items.csv
evaluation/runs/project_T5/baseline_same_seams/mqm_paired_comparison.md
evaluation/runs/project_T5/final/metrics_by_document.csv
evaluation/runs/project_T5/final/metrics_overall.csv
```

T5 总报告同时给出：

- 每份文档的页数、chain/member 数、各指标均值与有效分母；
- 十二份文档 micro/macro 汇总；
- 零接缝文档清单；
- 缺失数据、typed N/A、API/映射失败清单；
- 到逐页、逐接缝和 paired comparison 报告的相对链接。

配对报告只比较相同文档、相同页面或相同 chain 的同定义指标。至少报告：

- T5 与 baseline 的逐页 Overlap、Alignment、固定元素 IoU 和 page_visual 差值；
- 每份文档及全局的 win/tie/loss；
- T5 与 baseline 同接缝 penalty、adequacy、fluency、coherence 的逐条和汇总差值；
- baseline 复用/重跑/映射失败数量；
- project-only 指标单列，不制造 baseline 差值。

## 10. 实现后的执行命令

在仓库根目录、已经设置 API 环境变量的 PowerShell 中运行：

```powershell
python -B -m evaluation.harness.cli prepare `
  --profile project_t5 `
  --input examples/ci/output_T5 `
  --run-id project_T5 `
  --out evaluation/runs/project_T5

python -B -m evaluation.harness.cli automated-mqm `
  --run evaluation/runs/project_T5 `
  --prompt-version v2 `
  --model-selection evaluation/runs/mqm_v2_calibration/model_selection.json

python -B -m evaluation.harness.cli baseline-reference-prepare `
  --run evaluation/runs/project_T5 `
  --baseline-manifest .runtime/e01/translation/run_manifest.json

python -B -m evaluation.harness.cli baseline-seam-mqm-prepare `
  --run evaluation/runs/project_T5 `
  --baseline-manifest .runtime/e01/translation/run_manifest.json `
  --reuse-root evaluation/runs

python -B -m evaluation.harness.cli baseline-seam-mqm-run `
  --run evaluation/runs/project_T5 `
  --prompt-version v2 `
  --model-selection evaluation/runs/mqm_v2_calibration/model_selection.json

python -B -m evaluation.harness.cli finalize --run evaluation/runs/project_T5
python -B -m evaluation.harness.cli verify --run evaluation/runs/project_T5
```

`baseline-reference-prepare` 是本计划新增的轻量命令：组装 baseline arm、运行公共 deterministic evaluator、生成
页面 Agent packets。页面 Agent 审阅在 `prepare` 后完成，在 `finalize` 前聚合；执行者按生成的 task 清单运行 A/B，
仅将分歧项交 C。

如果 paid call 中断，只允许以下命令恢复 incomplete 项：

```powershell
python -B -m evaluation.harness.cli automated-mqm `
  --run evaluation/runs/project_T5 `
  --prompt-version v2 `
  --model-selection evaluation/runs/mqm_v2_calibration/model_selection.json `
  --rerun-incomplete

python -B -m evaluation.harness.cli baseline-seam-mqm-run `
  --run evaluation/runs/project_T5 `
  --prompt-version v2 `
  --model-selection evaluation/runs/mqm_v2_calibration/model_selection.json `
  --rerun-incomplete
```

## 11. 最小测试

只补一个离线 smoke，不建立生产级测试矩阵。smoke 使用两个极小假数据文档验证：

1. 一个有 chain、一个零 chain，两者都留在 manifest；
2. 两者所有页面都出现在逐页明细；
3. 只有有 chain 文档生成 MQM packet；
4. 相同 fingerprint/hash/provenance 的 baseline 评分被复用；改变 member 顺序后变为 `CHANGED`；
5. 报告中每条 MQM 都含原文、拼接译文和评分字段。

此外只运行现有与本次修改直接相关的 smoke 和最终 `verify`，不增加 symlink、权限、并发、崩溃恢复、fsync、
worktree 或部署测试。

## 12. 完成验收

以下条件必须全部满足：

- T5 manifest 恰有十二份文档，目录集合与预期一致。
- 十二份文档都完成公共 deterministic 测评和适用的 project trace 测评。
- `page_scores_detailed.csv` 的行数等于十二份 target PDF 总页数，每个 document/page 唯一。
- 每页都有 reference-free 指标和最终 page_visual 分数；不适用字段使用 typed N/A。
- T5 MQM packet 数等于十二份文档 `joint_success` chain 数之和。
- 有 chain 的 T5 条目全部得到 `SCORED` 或明确失败终态；零 chain 文档只有 `N_A_NO_CHAIN`。
- baseline 公共测评覆盖同十二份文档和全部页面。
- baseline MQM 对每条 T5 chain 都有 `REUSED_IDENTICAL`、新 `SCORED` 或 `UNMAPPED` 终态。
- T5 与 baseline 使用相同 prompt SHA、模型、参数、拼接和评分 schema。
- 两臂逐接缝报告均逐条含完整原文、完整拼接译文和得分。
- 汇总报告的每个数字都能回溯到 page CSV、MQM JSONL 或 metric ledger。
- T3/T4 历史工件哈希不变，输入 PDF 和 sidecar 哈希不变。
- `verify` 返回 PASS。

验收后提交一次，不 push：

```powershell
git add evaluation plan/T5_01_EVALUATE_12_CORPUS_AND_BASELINE.md
git commit -m "eval: evaluate T5 corpus and paired baseline"
```

提交前确认暂存区不含 API key、PDF、渲染图片、raw API response、缓存或 `.runtime` 运行数据库。
