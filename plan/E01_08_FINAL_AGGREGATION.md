# P08 执行计划：最终聚合、完整性核对与报告

## 1. 阶段目标

合并P05确定性指标、P06自动MQM、P07 Agent代理评分/能力探针/病理分析，生成可直接用于研究报告的数据表和说明。P08不重新评分、不修改原子结果、不补造缺失数据。

执行 Agent：`e01_p08_executor`。完成后写 `.runtime/e01/stages/P08/result.json` 并停止。

## 2. 必须回答的评价问题

1. 上游对12份杂志PDF的页数、尺寸、固定资产、文本层和版面结构保持情况如何？
2. 跨页/跨栏边界处是否发生遗漏、重复、残句或错误拼接？
3. 同一术语跨出现位置是否保持一致，人工规定译法是否从loader一直保留到最终PDF？
4. 自动GPT-4o评分与独立Agent代理评分是否一致？
5. 哪些可见缺陷最常见，集中在哪些文档、方向、页面类型或arm？
6. 纯上游不具备哪些新增项目机制，因此哪些测评只能得到`N_A_UNSUPPORTED`？
7. historical和gpt4o_terms在配置可比范围内有何描述性差异？

不执行留一刊物，不把描述性paired delta写成因果结论。

## 3. 聚合规则

- 原子比例指标从分子/分母重新求和；不平均已舍入百分比。
- 页/文档连续分数报告document macro，同时提供document值和coverage。
- seam、term occurrence、pair、boundary指标按合同micro聚合。
- 每项按document、direction、arm、overall报告；无分母写`N_A_NO_CASE`。
- arm缺PDF或运行失败写`NOT_EVALUABLE`并报告coverage，不用0填充。
- 上游无能力写`N_A_UNSUPPORTED`，不得参与均值或排名。
- P06标记`AUTOMATED_GPT4O`；P07标记`AGENT_PROXY`；两者都不得写human。

## 4. Historical vs new可比性

历史结果可能使用不同模型、参数或没有人工glossary。P08先生成配置可比性表：模型、语言方向、source hash、BabelDOC版本、glossary、已知flags和tracking证据。

- source hash、方向和输出定义相同的PDF可见指标：允许报告描述性paired delta；
- glossary delivery、raw compliance等历史未捕获内部证据：不比较；
- 模型/配置未知：明确标记`DESCRIPTIVE_ONLY`；
- 不声称差异由人工术语或任何单一功能造成。

## 5. 完整性核对

最终检查只包含：

1. 12份source和两个arm的文档状态均出现；
2. P02列出的每个指标在适用arm有合法终态；
3. 50个自动MQM item和固定Agent任务全部记账；
4. A/B/C聚合可从原始响应回算；
5. 每个最终数值可回溯原子item；
6. `babeldoc/**`、`reviews/**`、`corpus/**`、`output_baseline/**`无修改；
7. 没有执行留一刊物。

不再运行symlink、hardlink、fsync、崩溃恢复、字节级幂等、跨平台、全schema负例或秘密扫描测试。

## 6. 输出

```text
evaluation/e01/final/metric_ledger.jsonl
evaluation/e01/final/metrics_by_document.csv
evaluation/e01/final/metrics_by_direction.csv
evaluation/e01/final/metrics_by_arm.csv
evaluation/e01/final/paired_descriptive.csv
evaluation/e01/final/coverage_and_failures.csv
evaluation/e01/final/agent_agreement.json
evaluation/e01/final/capability_matrix.csv
evaluation/e01/final/pathology_summary.csv
evaluation/e01/final/evaluation_report.md
evaluation/e01/final/run_summary.json
.runtime/e01/stages/P08/result.json
```

`evaluation_report.md`至少包含：数据集与方向、运行完成度、确定性版面结果、接缝/连续性、LTCR、人工术语遵从、自动MQM、Agent代理评分与一致性、能力N/A、病理案例、historical-vs-new限制、数据失败与coverage。

## 7. 验收命令

```bash
python -B -m evaluation.e01.cli aggregate --inputs evaluation/e01/results --out evaluation/e01/final
python -B -m evaluation.e01.cli verify-final --input evaluation/e01/final
git diff --check
```

验收：所有输出存在；ledger无重复key；聚合可回算；每个计划内测评有合法终态；报告没有把Agent写成人工、没有把N/A写成0、没有超出描述性证据作因果结论。

允许写入：`evaluation/e01/final/**`、必要的聚合器修复、`.runtime/e01/stages/P08/**`。完成后提交并停止。主控验收后整个E01结束。
