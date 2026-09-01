# T5-03：NEA 正本项目结果、BabelDOC baseline 实跑与完整对比

## 1. 执行顺序与范围

本计划在 T5-01、T5-02 完成后由一个 Codex 执行者单独运行，不设主控，不拆分多分支。

本轮对象只有一份完整刊物：

```text
source PDF:     examples/ci/NEA_Arts-whole-en.pdf
project output: examples/ci/output_NEA
direction:      EN_TO_ZH
```

`examples/ci/output_NEA` 是从杂志翻译功能项目搬入评价仓库的只读运行结果。它不由评价仓库生成，也不代表评价仓库
内的 BabelDOC 产品代码。

执行者依次完成：

1. 盘点并冻结 project output、decisions 和全部 sidecar。
2. 使用评价仓库内未修改的 BabelDOC baseline 代码，以 GPT-4o 对 source PDF 翻译一次。
3. 对 project arm 和 baseline arm 运行所有适用测评。
4. 对两臂进行逐页版面、同接缝 MQM、术语遵从、跨页 LTCR 和可见质量配对。
5. 单独生成 NEA 的完整明细报告和总结报告。

用户已授权翻译和评价 API 调用，也允许发送 source/target PDF 内容及渲染页面。离线预检通过后直接连续执行，
不逐项申请授权。

分支上的后续提交按用户要求忽略；本计划不 fetch/pull。开始时记录当前 HEAD 和 `babeldoc/` 产品树 hash，结束时
确认产品代码未改变。

## 2. 代码边界

允许修改：

```text
evaluation/**
plan/T5_03_NEA_FULL_EVALUATION_AND_BASELINE.md
```

禁止修改：

```text
babeldoc/**
pyproject.toml 中 BabelDOC 产品配置
examples/ci/NEA_Arts-whole-en.pdf
examples/ci/output_NEA/**
```

不 fork、monkeypatch 或复制 BabelDOC 产品实现。baseline 通过现有 `babeldoc.main:cli` 入口运行。评价代码复用
T5-01 的全测评 harness、T5-02 的术语/decision 审计和现有 MQM v2。

## 3. NEA project arm 盘点

新增 `project_nea` profile，优先复用 T5 profile 的目录发现函数，只把预期文档数改为 1。样本 ID 固定为：

```text
NEA_Arts-whole-en
```

从 `examples/ci/output_NEA` 发现并冻结：

- project target PDF；
- `NEA_Arts-whole-en.decisions.json`；
- translation tracking；
- article/chain/chain-translation；
- page/element classification；
- HITL apply；
- layout、title、indent、drop-cap；
- issues before/after、repair decisions、termination；
- minimal run 和其他现有 evaluator 已识别 sidecar。

每项记录相对路径、SHA-256、格式和 readable 状态。source PDF 必须与 project sidecar 记录的 source identity 一致。

若某个可选 sidecar 缺失，公共 PDF、版面、页面和 MQM 等仍继续；依赖该 sidecar 的 metric handler 返回明确的
`N_A_UNSUPPORTED`。project target PDF 或 source PDF 缺失时停止，不启动 baseline 翻译。

## 4. 人工 decisions 与 baseline glossary

NEA decisions 中：

- `terms` 用于 project decision audit，也作为两臂术语测评的共同 source-term universe；
- `page_kinds` 和 `drop_caps` 只审计 project arm；
- baseline 不伪造 page-kind/drop-cap/HITL 支持。

将 `terms` 无损写成临时 CSV：

```text
source,target,tgt_lng
```

baseline 通过上游原生 `Glossary.from_csv()` 和 `--glossary-files` 加载该 CSV，同时传入
`--no-auto-extract-glossary`，避免自动词表改变实验输入。这样两臂接收相同人工 source-target 术语集合；报告分别
审计 project HITL 决策链和 upstream 原生 glossary 送达/遵从。

若 decisions 文件缺失或 `terms` 为空，baseline 翻译仍可运行，但本轮“术语遵从”和 LTCR 无法按人工术语定义
执行。由于用户要求包含术语测评，预检在这种情况下停止并报告 `MISSING_NEA_TERM_DECISIONS`，不得临时让模型生成
术语真值。

## 5. baseline 翻译

### 5.1 固定配置

新增轻量脚本：

```text
evaluation/harness/run_single_baseline.py
```

它只封装一次 unchanged BabelDOC CLI 调用，复用 `evaluation/e01/run_translation.py` 的参数构造和密钥保护方式，
去掉旧脚本的十二份固定计数。baseline 配置固定为：

```text
source language: en
target language: zh
model: gpt-4o
auto term extraction: disabled
human glossary: NEA decisions terms CSV
output: examples/ci/output_NEA_baseline
working dir: evaluation/runs/project_NEA/baseline_translation/working
```

逻辑参数：

```powershell
--files examples/ci/NEA_Arts-whole-en.pdf `
--lang-in en `
--lang-out zh `
--output examples/ci/output_NEA_baseline `
--working-dir evaluation/runs/project_NEA/baseline_translation/working `
--openai `
--openai-model gpt-4o `
--no-auto-extract-glossary `
--glossary-files evaluation/runs/project_NEA/baseline_translation/NEA_terms.csv
```

API key 通过子进程环境交给 CLI，不出现在 argv、stdout 或 manifest。

### 5.2 一次运行与证据

翻译前确认固定 output 目录不存在，或属于同一 manifest 中已经完成的本次运行。不得覆盖旧 PDF。

只启动一次 BabelDOC 进程并记录：

```text
source/model/glossary SHA-256
redacted argv
started
exit code
terminal status
output PDF path/SHA-256/pages
working sidecars
stdout/stderr paths
```

进程成功后验证 PDF 可打开、页数大于零、文本层可读取。认证、额度或模型不可用时停止并保留账本；修复外部问题后
需要人工明确删除失败 batch 才能重新翻译，评价 API 的 incomplete item 可按既有恢复命令继续。

## 6. 两臂需要运行的全部测评

### 6.1 公共 PDF 与版面

project 和 baseline 都运行：

- PDF 可打开、页数、页面尺寸；
- 文本层 searchable/selectable；
- 每页 target-only normalized Overlap；
- 每页 target-only normalized Alignment；
- source-to-target 固定图像/页面构件 IoU、presence 和 position；
- 确定性 defect census，标记 `diagnostic_only`；
- 每页 page_visual A/B 独立审阅，分歧交 C。

Overlap/Alignment 使用 T5-01 已冻结的 reference-free 公式。IoU 只用于没有移动许可的图像、页眉页脚和固定构件，
不用于 project 中允许重排的正文文本。

### 6.2 project trace 与人工 decision

project arm 运行：

- ArticleIR/reference integrity、owner coverage 和 article flow；
- element/page classification；
- chain completeness、single-request 和 target conservation；
- title、indent、page-kind typography；
- drop-cap structural/visible compliance；
- repair before/after、action/reference/termination；
- T5-02 的 terms/page kinds/drop caps 逐条 decision audit。

baseline 的 project-only handler 也要执行 capability/operand 检查，无 sidecar 时输出 `N_A_UNSUPPORTED`，不使用 0。

### 6.3 MQM

MQM 的 source seam universe 来自 project NEA `joint_success` chains。无 chain 时两臂都记 `N_A_NO_CHAIN`；其他测评
继续。

对每条 chain：

1. 本地按 ordered source refs 拼好完整 source；
2. 本地分别拼好 project 和 baseline 译文；
3. baseline member 使用 source ref、规范化 source 严格相等、唯一双向包含的顺序映射；
4. 模型只接收完整原文、已拼译文、few-shot 和评分说明；
5. 两臂使用同一 MQM v2 prompt SHA、`gpt-5.6-luna`、medium reasoning 和 schema。

每条输出完整原文、完整拼接译文、adequacy、fluency、coherence、penalty、omission、duplication、
boundary_break 和 errors。baseline 映射失败保留在分母并报告，不能从 PDF 邻近文本猜测。

### 6.4 术语遵从与跨页 LTCR

复用 T5-02 的 occurrence 对齐和 pair universe，对两臂运行：

- glossary loader delivery；
- prompt delivery；
- raw strict compliance；
- final PDF strict compliance；
- semantic variant/omission 诊断；
- cross-page LTCR、alignment coverage 和 paired delta。

baseline 的 loader/prompt 指标命名为 `diag.upstream_user_glossary_*`，避免与 project 两遍式 HITL 决策链混淆。
LTCR 仍只比较同术语跨不同 source page 的 observed target spans；严格术语遵从单独报告。

## 7. 计分单元和配对汇总

每种指标使用自身原子计分单元：

| 指标 | 计分单元 |
|---|---|
| Overlap、Alignment、page_visual、文本层 | page |
| 固定元素 IoU | matched fixed element |
| MQM | project-defined chain |
| 术语遵从 | source occurrence |
| LTCR | cross-page occurrence pair |
| page-kind、drop-cap | human decision item |

NEA 只有 EN→ZH 一个方向。报告仍以原子计分单元计算分数和 paired delta，不从文档均值二次平均。每项都写
T5/project numerator、denominator、baseline numerator、denominator、paired item 数和 coverage。

## 8. 输出报告

run 根目录：

```text
evaluation/runs/project_NEA
```

project 明细：

```text
project/final/evaluation_report.md
project/final/page_scores_detailed.md
project/final/page_scores_detailed.csv
project/final/mqm_NEA_detailed.md
project/final/mqm_NEA_items.jsonl
project/term_audit/term_occurrences_detailed.csv
project/term_audit/decision_audit_NEA.md
```

baseline 明细：

```text
baseline_translation/run_manifest.json
baseline/final/evaluation_report.md
baseline/final/page_scores_detailed.md
baseline/final/page_scores_detailed.csv
baseline/final/mqm_NEA_baseline_detailed.md
baseline/final/mqm_NEA_baseline_items.jsonl
baseline/term_audit/term_occurrences_detailed.csv
```

单独完整对比：

```text
comparison/NEA_project_vs_baseline.md
comparison/page_paired_items.csv
comparison/mqm_paired_items.csv
comparison/term_paired_occurrences.csv
comparison/ltcr_paired_pairs.csv
comparison/metrics_paired_summary.csv
comparison/failures_and_na.csv
```

`NEA_project_vs_baseline.md` 必须包含：

1. 两次运行的代码/模型/参数、source/target/glossary 哈希和页数；
2. 每页两臂版面分数、可见缺陷和 paired delta；
3. 每条 MQM 的完整原文、两臂完整拼接译文、各项得分和错误；
4. 每条人工术语的 source occurrence、规定译法、两臂 observed span 和严格遵从；
5. 每个跨页术语 pair 的两臂一致性、LTCR 和 coverage；
6. project page-kind/drop-cap/repair/HITL 审计及 baseline N/A 边界；
7. 所有公共指标的原子计分单元汇总、win/tie/loss；
8. 病理页面/接缝/术语案例，以及无法评分或失败的完整清单。

报告只描述这一个刊物的观察结果，不把单刊差异推广为总体效果。

## 9. 执行命令

### 9.1 baseline 翻译

```powershell
python -B -m evaluation.harness.run_single_baseline preflight `
  --sample-id NEA_Arts-whole-en `
  --source examples/ci/NEA_Arts-whole-en.pdf `
  --project-input examples/ci/output_NEA `
  --out examples/ci/output_NEA_baseline `
  --run-dir evaluation/runs/project_NEA/baseline_translation

python -B -m evaluation.harness.run_single_baseline run `
  --run-dir evaluation/runs/project_NEA/baseline_translation `
  --model gpt-4o

python -B -m evaluation.harness.run_single_baseline verify `
  --run-dir evaluation/runs/project_NEA/baseline_translation
```

### 9.2 project 全测评

```powershell
python -B -m evaluation.harness.cli prepare `
  --profile project_nea `
  --input examples/ci/output_NEA `
  --run-id project_NEA `
  --out evaluation/runs/project_NEA/project

python -B -m evaluation.harness.cli automated-mqm `
  --run evaluation/runs/project_NEA/project `
  --prompt-version v2 `
  --model-selection evaluation/runs/mqm_v2_calibration/model_selection.json
```

完成 project page/element/decision A/B/C tasks 后聚合。

### 9.3 baseline 全测评与配对

```powershell
python -B -m evaluation.harness.cli baseline-reference-prepare `
  --run evaluation/runs/project_NEA/project `
  --baseline-manifest evaluation/runs/project_NEA/baseline_translation/run_manifest.json

python -B -m evaluation.harness.cli baseline-seam-mqm-prepare `
  --run evaluation/runs/project_NEA/project `
  --baseline-manifest evaluation/runs/project_NEA/baseline_translation/run_manifest.json

python -B -m evaluation.harness.cli baseline-seam-mqm-run `
  --run evaluation/runs/project_NEA/project `
  --prompt-version v2 `
  --model-selection evaluation/runs/mqm_v2_calibration/model_selection.json

python -B -m evaluation.harness.cli term-audit-prepare `
  --run evaluation/runs/project_NEA/project `
  --baseline-manifest evaluation/runs/project_NEA/baseline_translation/run_manifest.json

python -B -m evaluation.harness.cli term-audit-review `
  --run evaluation/runs/project_NEA/project `
  --model gpt-5.6-luna `
  --reasoning-effort medium

python -B -m evaluation.harness.cli term-audit-finalize `
  --run evaluation/runs/project_NEA/project

python -B -m evaluation.harness.cli finalize `
  --run evaluation/runs/project_NEA/project

python -B -m evaluation.harness.cli verify `
  --run evaluation/runs/project_NEA/project
```

`finalize` 在 NEA profile 下额外生成 `evaluation/runs/project_NEA/comparison/NEA_project_vs_baseline.md` 及配套 CSV。

## 10. 最小测试

只增加一个离线 smoke，使用一页假 PDF manifest 和极小 sidecar 验证：

- 单文档 profile 不会套用十二份计数；
- baseline manifest 能被公共 evaluator、MQM mapper 和 term audit 读取；
- 公共指标进入 paired summary；
- project-only 指标在 baseline 为 typed N/A；
- 最终 NEA 报告链接到页面、MQM、术语和 decision 明细。

不测试真实翻译，不增加 symlink、fsync、worktree、并发、部署、兼容或故障注入测试。

## 11. 验收

以下条件全部满足：

- project output、source 和 decisions 全程只读，前后 SHA-256 相同。
- BabelDOC 产品代码前后 tree hash 相同。
- baseline GPT-4o 进程恰好启动一次并生成可打开的 target PDF。
- baseline 确认加载当前 NEA 人工术语 CSV，关闭自动术语抽取。
- 两臂所有 metric handler 都执行并得到 `SCORED` 或带原因 typed N/A。
- project 和 baseline 每个 target page 恰有一行逐页明细及 page_visual 最终结果。
- 有 chain 时两臂 MQM 均覆盖 project chain universe；逐条报告含完整原文、两臂拼接译文和得分。
- 所有人工术语和 source occurrence 完成两臂对齐、严格遵从与适用 LTCR 评价。
- project 的 terms/page-kind/drop-cap decisions 均有逐条审计；baseline 不伪造 project HITL 分数。
- 所有 paired delta 使用同一原子 item intersection，报告 denominator 和 coverage。
- `NEA_project_vs_baseline.md` 可独立阅读并链接全部明细。
- T3/T4/T5 历史结果哈希不变。
- 唯一新增 smoke 和最终 verify PASS。

验收后提交一次，不 push：

```powershell
git add evaluation plan/T5_03_NEA_FULL_EVALUATION_AND_BASELINE.md
git commit -m "eval: compare NEA project output with baseline"
```

提交中不得包含 API key、生成 PDF、渲染图、raw API response、运行缓存或临时日志。

## 12. 执行记录（2026-09-01）

计划已完成，最终 `verify` 与唯一新增离线 smoke 均为 `PASS`。

- 冻结输入：source SHA-256 `91c8dacf4096d86fbccc964cbcd624ccdd499bb49d02bd0864f5e76fe3da67f9`，project target SHA-256 `46c0ada68f60e1f89b8cbf2322bad0b3f694f5230ae774b9670d375acd5c0d9e`，decisions SHA-256 `2880c2d63b492f10739bc64f5759b84374ecafebfd5dc33fb29194fa52406568`。
- 产品边界：repository HEAD 冻结为 `ece38b6f31b34682a7b3c1601efdc24fd55e4383`，`babeldoc` tree hash 前后均为 `ef1ab072acbdca3055f54856b67be2252e7e7b0b`；T3/T4/T5 历史结果保护清单校验通过。
- 基线翻译：GPT-4o 实际翻译进程恰好启动一次，24/24 页可读，target SHA-256 `c2f214da6829aaecb4f80dc7fb2530617e6baaeea109c22b260076ecec27b91c`；加载 37 条冻结术语并关闭自动术语抽取。
- MQM：两臂均覆盖相同的 17 条 chain、34 个成员；project 与 baseline 均为 17/17 `SCORED`。同接缝总体 verdict 为 `NEA_BETTER`，7 个方向性指标中 NEA 赢 6 个；平均 penalty 为 0.9412 vs 2.0000，omission rate 为 0.0588 vs 0.0000。
- 页面视觉：24/24 页配对；平均 layout quality 为 4.1875 vs 3.8958，win/tie/loss 为 13/10/1。
- 术语：37 条术语、144 个 source occurrences、522 个 occurrence pairs；严格 final compliance 为 0.7569 vs 0.6181，raw strict compliance 为 0.6944 vs 0.5069。
- 跨页 LTCR：476 个可评分原子 pair，project 为 0.6870，baseline 为 0.8950；此项 baseline 明显更好，报告未将单刊结果外推为总体产品结论。
- 代理评审：project A/B 各 209 项、C 仲裁 23 项；baseline A/B 各 24 项、C 仲裁 3 项；最终 review failure 为 0。
- 最终 ledger 共 2,000 行：1,912 `SCORED`、60 `NOT_EVALUABLE`、28 `N_A_NO_CASE`，无 data failure。
- 独立完整报告：`evaluation/runs/project_NEA/comparison/NEA_project_vs_baseline.md`。
