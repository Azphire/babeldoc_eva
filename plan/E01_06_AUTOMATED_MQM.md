# P06 执行计划：GPT-4o 自动接缝 MQM

## 1. 阶段目标

对P05冻结的25个匿名positive seam packet运行一次GPT-4o自动评分，评价本轮 `gpt4o_terms` 译文的翻译完整性和接缝质量，不与历史译文比较。

执行 Agent：`e01_p06_executor`。模型固定`gpt-4o`，key从`OPENAI_API_KEY`读取。不得解盲、改packet、删掉低质量样本或重写译文。完成后写 `.runtime/e01/stages/P06/result.json` 并停止。

## 2. 测评内容

每个packet包含source seam两侧完整成员、匿名target文本和必要上下文。模型回答：

- `adequacy`：源信息是否完整保留，0–4；
- `fluency`：目标语是否自然通顺，0–4；
- `coherence`：跨接缝是否连贯，0–4；
- `omission`：是否遗漏任一source member；
- `duplication`：是否因接缝处理出现重复；
- `boundary_break`：是否出现明显断句、残句或错误拼接；
- `errors[]`：MQM错误类型、严重度和简短证据。

严重度权重：minor=1、major=5、critical=10。每项同时保存总penalty和三个0–4分数；不要把不同量表混成一个未经解释的总分。

## 3. Prompt和响应

在 `evaluation/e01/mqm/prompt.txt` 和 `response_schema.json` 保存固定prompt/schema。Prompt不得包含arm、模型、文件名、系统优劣暗示或人工规定译法。

响应必须是结构化JSON。每个packet只发一次请求：

- HTTP明确未发送时可以再次发送；
- 已收到但JSON非法时记`RUNTIME_FAILED/INVALID_RESPONSE`，不做第二次修复调用；
- 认证、额度、模型不可用时停止剩余请求并记共享外部阻塞；
- 单项内容失败继续下一项。

这样避免生产级retry/reconcile状态机，也避免额外费用。

## 4. 运行账本

`.runtime/e01/mqm/run.json` 对25个packet分别保存：packet hash、started、request ID（若提供）、响应路径、usage、terminal status。`started=true`的item不得再次发送。

终态：`SCORED|INVALID_RESPONSE|REQUEST_FAILED|NOT_STARTED_EXTERNAL_STOP|SUBMISSION_AMBIGUOUS`。

## 5. 输出与聚合

```text
evaluation/e01/mqm/prompt.txt
evaluation/e01/mqm/response_schema.json
evaluation/e01/results/automated_mqm/raw/<packet_id>.json
evaluation/e01/results/automated_mqm/item_results.jsonl
evaluation/e01/results/automated_mqm/metric_rows.json
evaluation/e01/results/automated_mqm/coverage_summary.json
.runtime/e01/mqm/run.json
.runtime/e01/stages/P06/result.json
```

解盲只在全部响应锁定后执行。按document、direction和overall报告adequacy/fluency/coherence均值、MQM penalty均值、omission/duplication/boundary-break率及coverage。唯一arm使用P03冻结的固定positive seam全集。

## 6. 工具决策与验收

这是E01自定义自动评价器，不fork现有工具。只复用现有OpenAI客户端或项目已安装HTTP客户端；不引入Agent框架。

只保留一个离线smoke test：给固定假响应验证schema解析和penalty计算。随后真实运行：

```bash
python -B -m evaluation.e01.mqm smoke-test
python -B -m evaluation.e01.mqm run --packets evaluation/e01/results/packets/mqm --model gpt-4o
python -B -m evaluation.e01.mqm aggregate --blind-map evaluation/e01/results/packets/blind_map.json
```

验收：25项各有唯一终态；成功响应schema合法；started项未重复；聚合能从item回算；解盲发生在响应锁定后。

禁止增加崩溃窗口、attach/reconcile、cache-key矩阵、秘密扫描、symlink或并发压力测试。允许写入 `evaluation/e01/mqm/**`、`evaluation/e01/results/automated_mqm/**`、`.runtime/e01/mqm/**`、阶段result。完成后提交并停止。
