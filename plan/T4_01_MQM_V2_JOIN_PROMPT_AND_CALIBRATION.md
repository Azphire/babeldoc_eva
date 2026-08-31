# T4-01：MQM v2 拼接、few-shot prompt 与模型校准

## 目标

修正 MQM 对接缝断裂过于宽松的问题。评判前分别把 source members 与 target members 确定性拼成完整文本；模型只接收语言、边界类型、完整原文、完整译文、few-shot 与评分规则。用五个固定样例选择 `gpt-4o` 或 `gpt-5.6-luna`，并把选择冻结给后续 T4 与 baseline 的同接缝评价。

本任务只修改 MQM evaluator，不读取或评价 `examples/ci/output_T4`，不重跑 T3，不调用翻译。T3/T3-baseline 的 MQM v1 packet、结果与报告保持为历史结果。

## 版本化文件

新增：

- `evaluation/e01/mqm/v2/prompt.txt`
- `evaluation/e01/mqm/v2/calibration_cases.json`
- `evaluation/harness/mqm_input.py`
- `evaluation/harness/mqm_calibration.py`

继续复用 `evaluation/e01/mqm/response_schema.json`、`validate_score()` 与 `calculate_penalty()`。不改写 v1 `prompt.txt`。v2 命令显式使用 `--prompt-version v2`；ledger、模型选择文件与报告记录 prompt path/SHA-256、response schema path/SHA-256、模型及请求参数。

## 确定性拼接与匿名输入

`join_members(members, language)` 按输入 role 顺序处理；每个 member 只去除首尾空白，内部字符不变。中文、日文和韩文默认直接连接，只有左右边界均为 ASCII 字母或数字时插入一个空格。英文及其他空格分词语言默认插入一个空格；右侧以标点开头或左侧以连接号/撇号结尾时不插入。null/空 member 不补造内容。

`build_judge_input(packet)` 仅返回：

```json
{
  "source_language": "en",
  "target_language": "zh",
  "boundary_kind": "page",
  "source_text": "完整拼接原文",
  "translation_text": "完整拼接译文"
}
```

模型请求不得包含 members/candidates、arm 名称、sample/PDF/页码/chain ID、旧分数或其他 judge 结果。完整 packet 与成员映射只保留在本地追溯数据中。

## MQM v2 rubric

模型按顺序读取完整 source 的句法、事实、主宾语、修饰对象和跨句指代，再读取已经拼好的 translation；不得重新排列、重新拼接或脑补内容。先列错误，再独立输出 adequacy、fluency、coherence 与 omission、duplication、boundary_break。

语义角色错接、修饰对象错接或原接缝处的错误截断至少为一个 major error，并令 `boundary_break=true`。任何可见问题都要求非空 errors；`errors=[]` 只允许 4/4/4 且三个 flag 均为 false。同一底层问题只记录一次，可使用 `seam/attachment`、`accuracy/omission` 等组合 type。penalty 由代码按 minor=1、major=5、critical=10 计算，模型不输出 penalty。

prompt 固定四个匿名 few-shot：完整连贯 4/4/4、major 接缝对象错接、major omission、minor awkwardness。few-shot assistant 答案严格符合既有 response schema，Courier holdout 不出现在 prompt 中。

`validate_score_v2()` 包装 v1 校验，并拒绝下列不一致响应：

- errors 为空但不是 4/4/4 或存在 true flag；
- 任一分数低于 4 或任一 flag=true 但 errors 为空；
- `boundary_break=true` 却没有 `seam/` 开头或包含 `boundary` 的 error type；
- `omission=true` 却没有包含 `omission` 的 error type。

不修补不一致响应，记为 `INVALID_RESPONSE`。v1 仍只调用原 `validate_score()`。

## 冻结模型配置

| 模型 | Chat Completions 参数 |
|---|---|
| `gpt-4o` | `temperature=0`, `max_tokens=1200`, `max_retries=0` |
| `gpt-5.6-luna` | `reasoning_effort=medium`, `max_completion_tokens=1200`, `max_retries=0`；不发送 temperature |

两者均使用 strict Structured Outputs。恢复运行必须匹配 prompt、schema、模型、参数与 case hashes。
OpenAI 官方的 [GPT-5.6 Luna 模型页](https://developers.openai.com/api/docs/models/gpt-5.6-luna)列出 Chat Completions、Structured Outputs 与 medium reasoning effort 支持。

## 小规模校准

固定五个 case：synthetic good join、synthetic minor awkwardness、synthetic omission、Courier baseline 错误拼接 holdout、同 source 的 T3 正确拼接 holdout。

依次判定：

- good：三项分数均不低于 3，`boundary_break=false`，penalty 不高于 1；
- minor：fluency=3、penalty=1，且无 major/critical；
- omission：`omission=true`、adequacy 不高于 2、penalty 不低于 5；
- Courier broken：`boundary_break=true`、adequacy/coherence 不高于 2、至少一个 major/critical、penalty 不低于 5；
- Courier corrected：三项分数均不低于 3、`boundary_break=false`，三项分数均高于 broken 且 penalty 更低。

先运行 `gpt-4o`；全部通过即选定并不调用 Luna。gpt-4o 任一项失败才对相同集合运行 `gpt-5.6-luna`。两者均失败则不选择模型、停止 T4 全集，并报告失败项。

```powershell
python -B -m evaluation.harness.cli mqm-calibrate `
  --prompt-version v2 `
  --models gpt-4o gpt-5.6-luna `
  --out evaluation/runs/mqm_v2_calibration
```

输出 `calibration_report.md`、`model_selection.json`、`item_results.jsonl` 与 `raw/.gitignore`。`model_selection.json` 是 T4-02 的唯一模型选择依据；API key、runtime ledger 和 raw response 不提交。

## 验收与提交

唯一新增离线测试文件覆盖中文直接拼接、ASCII 边界空格、英文标点边界、2/3-member 顺序、匿名 judge input、四条 v2 响应一致性校验及冻结模型参数：

```powershell
python -B -m unittest evaluation.harness.test_mqm_v2_smoke
```

验收要求：v1 prompt 与 T3 历史工件哈希不变；broken Courier 不再为 4/4/4、penalty=0；corrected Courier 明显优于 broken；`model_selection.json` 恰有一个 `SELECTED`；请求 user message 只含五个匿名 joined-text 字段；不提交 raw、`.runtime`、API key、PDF 或无关文件。

验收通过后提交一次，不 push：

```powershell
git add evaluation plan/T4_01_MQM_V2_JOIN_PROMPT_AND_CALIBRATION.md
git status --short
git commit -m "eval: add joined-text MQM v2 rubric"
```
