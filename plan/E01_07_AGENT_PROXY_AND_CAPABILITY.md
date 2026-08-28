# P07 执行计划：Agent代理人工批阅、能力探针与病理分析

## 1. 阶段目标

让独立Agent代替原计划中的人工批阅；同时对纯上游缺失机制做真实能力探针，并分析确定性检测器发现的失败案例。

执行 Agent：`e01_p07_executor`。它负责构建派发清单、创建只读Reviewer、校验结果和聚合；不得自己伪造A/B/C评分。完成后写 `.runtime/e01/stages/P07/result.json` 并停止。

## 2. Reviewer协议

每个family：

1. Reviewer A、B分别以 `fork_turns=none` 创建；
2. 每个Reviewer只收到一个或一组匿名packet、评分rubric和JSON schema；
3. A/B看不到arm、模型、文件名、blind map、对方答案或自动MQM结果；
4. A/B一致时直接采用；实质分歧项交给新建Reviewer C；
5. C只收到原packet和A/B结构化答案，输出`adopt_A|adopt_B|new_resolution|unresolved`；
6. Agent输出统一注明`AGENT_PROXY`，不得表述为真人评分。

Agent调用失败时允许同一个task重试一次；仍失败则该item记`REVIEW_FAILED`并继续。无需实现durable spawn intent、generation journal、Agent attach或恢复协议。

## 3. 必须批阅的family

### 3.1 Seam MQM代理评分

对与P06相同的25个匿名seam packet评adequacy、fluency、coherence、omission、duplication、boundary break和MQM错误。主值取A/B分数均值；分类分歧由C裁决。报告A/B一致性以及与P06自动评分的相关性，但P07不读取自动分数直到自己的评分全部锁定。

### 3.2 术语对齐和遵从

- deterministic无法唯一对齐的term occurrence：选择target span、`OMITTED`或`NOT_SCORABLE`；
- raw variant compliance：非严格字面一致的译法是否仍符合人工规定含义；
- final PDF variant compliance：独立判断PDF中的译法，不继承raw结论；
- 用最终对齐重算Agent-proxy LTCR和术语遵从。

### 3.3 页面和可见质量

对固定页面全集/分层样本判断：

- 视觉版面质量、明显重叠/溢出/碎片/异常空白；
- page-kind决定是否在最终页面可见地得到合理保持；
- 4个drop-cap `keep`决定是否可见遵从；
- mid-unit page/column break候选是否真的切断语义单元；
- official editorial对照只作诊断，不参与系统主排名。

页面图像由执行Agent预先渲染并匿名化；Reviewer只读取列出的PNG和packet。无需测试symlink隔离、OS级沙箱或元数据攻击，只需检查packet文本中没有arm/model字段。

## 4. 能力探针

对以下机制实际调用已实现的capability detector；若纯上游没有对应输入、状态或处理器，输出`N_A_UNSUPPORTED`并给代码/CLI证据：

- ArticleIR、文章区域和文章级重排；
- 跨页/跨栏连续链联合翻译的显式结构状态；
- page-vs-article translation对照；
- Repair前后状态和自动修复闭环；
- 两遍式HITL及keep/flatten/drop-cap分支trace；
- 运行时critic/controller动作日志。

上游glossary loader遵从属于诊断指标，不冒充完整两遍式HITL。没有机制时不移植其他项目代码、不构造伪输入、不记0分。

## 5. 病理分析

从P05确定性缺陷和P06/P07低分项中，按固定规则选择每类最多5例：最高严重度优先，同严重度按匿名item ID排序。分类：

- untranslated residue；
- overlap/collision/overflow；
- missing/duplicate content；
- broken glyph/fragment cluster；
- seam omission/boundary break；
- terminology non-compliance；
- reading/grid discontinuity。

Agent只解释可见失败及可能原因，不声称获得上游内部状态。保存案例、证据和Reviewer结论。

## 6. 输出

```text
evaluation/e01/results/agent_proxy/tasks.json
evaluation/e01/results/agent_proxy/raw/**/*.json
evaluation/e01/results/agent_proxy/adjudicated_items.jsonl
evaluation/e01/results/agent_proxy/agreement.json
evaluation/e01/results/agent_proxy/metric_rows.json
evaluation/e01/results/capability/capability_matrix.json
evaluation/e01/results/pathology/cases.json
evaluation/e01/results/pathology/summary.json
.runtime/e01/stages/P07/result.json
```

## 7. 验收

只运行：

```bash
python -B -m evaluation.e01.cli verify-review-results --input evaluation/e01/results/agent_proxy
python -B -m evaluation.e01.cli verify-capability --input evaluation/e01/results/capability/capability_matrix.json
python -B -m evaluation.e01.cli verify-pathology --input evaluation/e01/results/pathology
```

验收：固定任务全集无漏项；每项有A/B，分歧项有C或明确失败；盲化字段未泄漏；自动MQM在Agent评分锁定前不可见；缺失能力均为带证据的N/A；病理选择遵守固定规则。

禁止增加复杂spawn状态机、journal、恢复快照、symlink/路径逃逸测试、secret scanner或Reviewer工具权限模拟。允许写入 `evaluation/e01/results/agent_proxy/**`、`capability/**`、`pathology/**`、渲染PNG和阶段result。完成后提交并停止。
