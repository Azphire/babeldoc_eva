# P05 执行计划：确定性 PDF、连续性与术语测评实跑

## 1. 阶段目标

对历史arm `output_baseline` 和新arm `output_gpt4o_terms_once_v1` 运行全部无需主观评分的测评，并为P06/P07生成固定匿名评分packet。

执行 Agent：`e01_p05_executor`。不得修改指标公式、source冻结分母或翻译产物。完成后写 `.runtime/e01/stages/P05/result.json` 并停止。

## 2. 两个arm

- `historical`：P01固定的12份历史PDF；没有事先注入本轮人工glossary，因此不计算glossary delivery，只做可观察PDF/文本结果和描述性对照。
- `gpt4o_terms`：P04新结果；计算全部可用指标。

每个文档独立处理。PDF缺失或打不开时，该文档相关结果写`NOT_EVALUABLE`并继续其他文档；不得用0代替整份arm缺失。

## 3. 实跑内容

### 3.1 PDF、版面和完整性

按P02合同运行：Overlap、Alignment、固定图像IoU、固定资产presence/position、页数、页面尺寸、primary grid、reading order、searchable/selectable、source→translation coverage、formula/placeholder、确定性可见缺陷。

每个原子结果保存source/target页、bbox或文本证据；报告document、direction、arm和overall聚合。连续指标保留原值，布尔守恒输出成功比例。

### 3.2 接缝和连续性

- 对9个positive页界检查tracking capture和输出成员完整性；
- 对64个negative页界检查是否发生错误联合，但单列诊断，不混入positive MQM分母；
- 对24个人工栏候选和P03新增栏transition运行mid-unit deterministic判断；
- mapping不唯一的item生成P07 alignment或boundary packet，不强行选择。

### 3.3 LTCR和人工术语

- 对P03冻结occurrence建立raw/PDF候选span；
- 唯一对齐的occurrence直接计算strict术语遵从和LTCR；
- 多候选、同义变体或可能遗漏的occurrence生成P07 packet；
- 新arm记录loader、prompt、raw、final PDF四层证据；证据缺失不能互相推断；
- 历史arm只计算最终PDF可观察的strict match和LTCR，不虚构prompt delivery。

### 3.4 盲化packet

生成匿名ID，packet中不出现arm名、模型名、source文件名或规定译法泄漏：

- 50个positive seam×arm的自动MQM packet，固定交给P06；
- 需要Agent对齐的term occurrence；
- raw/final PDF术语变体判断；
- page visual、page-kind、drop-cap、mid-unit boundary；
- official editorial只作为诊断参考，不进入系统主分数。

只有P07执行Agent持有blind map；Reviewer看不到。

## 4. 输出

```text
evaluation/e01/results/deterministic/item_results.jsonl
evaluation/e01/results/deterministic/metric_rows.json
evaluation/e01/results/deterministic/data_failures.json
evaluation/e01/results/deterministic/coverage_summary.json
evaluation/e01/results/packets/mqm/*.json
evaluation/e01/results/packets/agent_proxy/**/*.json
evaluation/e01/results/packets/blind_map.json
.runtime/e01/stages/P05/result.json
```

## 5. 最小验收

```bash
python -B -m evaluation.e01.cli pdf-eval --source-lock evaluation/e01/frozen/source --arms historical,gpt4o_terms --out evaluation/e01/results/deterministic
python -B -m evaluation.e01.cli continuity-eval --source-lock evaluation/e01/frozen/source --arms historical,gpt4o_terms --out evaluation/e01/results/deterministic
python -B -m evaluation.e01.cli term-eval --source-lock evaluation/e01/frozen/source --arms historical,gpt4o_terms --out evaluation/e01/results/deterministic
python -B -m evaluation.e01.cli verify-results --input evaluation/e01/results/deterministic
```

验收只检查：每个可用文档进入每类指标；所有固定item有唯一终态；聚合可由item回算；50个MQM packet存在且盲化；没有改公式或source分母。

不做symlink、权限、崩溃、重复运行字节一致、穷举schema、性能压测或全平台测试。

允许写入：`evaluation/e01/results/**`、必要的P02 evaluator修复、`.runtime/e01/stages/P05/**`。完成后提交并停止。
