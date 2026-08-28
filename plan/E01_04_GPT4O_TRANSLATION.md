# P04 执行计划：12份语料各运行一次 GPT-4o BabelDOC 翻译

## 1. 阶段目标与授权

使用纯上游 BabelDOC、模型 `gpt-4o`，对 `examples/ci` 的12份source各启动一个真实翻译进程。用户已授权整批连续运行，无需逐文档询问；API key由环境变量 `OPENAI_API_KEY` 提供。

执行 Agent：`e01_p04_executor`。不得修改BabelDOC产品代码、prompt、排版或PDF后端。完成后写 `.runtime/e01/stages/P04/result.json` 并停止。

## 2. 输入与输出

- source清单：`evaluation/e01/frozen/source/documents.json`
- glossary：`evaluation/e01/frozen/source/glossaries/<sample>.csv`
- 上游能力：`evaluation/e01/frozen/audit/upstream_capabilities.json`
- 新输出根：`examples/ci/output_gpt4o_terms_once_v1/`
- 历史结果：`examples/ci/output_baseline/`，只读且不得覆盖
- 运行账本：`.runtime/e01/translation/run_manifest.json`

固定顺序：Courier-en、Vogue-en、CERNCourier-en、AramcoWorld-en-v2、FD-en-v2、Courier-zh、HuaweiTech-zh、ABB-zh、bull-zh、fd-zh、ITU-zh、WIPO-zh。

8份含人工术语文档加载对应CSV；4份无人工术语文档按普通上游配置运行。关闭自动术语抽取，避免混淆人工术语遵从；如果当前上游没有该开关，只记录事实，不修改产品实现。

## 3. 启动前最小预检

P04只做以下检查：

1. `OPENAI_API_KEY`存在且非空，但不得打印；
2. 12份source hash与P03一致；
3. 输出目录不存在，或只含本阶段已记录的样本状态；
4. 使用P01实测CLI参数生成12行exact argv，模型值为`gpt-4o`，方向正确；
5. glossary CSV能被上游loader读取；
6. 每行尚无`started=true`时才允许启动。

不要测试崩溃窗口、PID attach、目录fsync、进程组、跨平台shell转义穷举或网络重试框架。

## 4. 一次启动规则

对每个sample：

1. 在 `run_manifest.json` 写入脱敏argv、source/glossary hash和`started=true`；
2. 立即启动一次BabelDOC进程；
3. 保存exit code、stdout/stderr日志路径、输出PDF和sidecar路径；
4. 成功则检查PDF可打开、页数可读；失败则记录并继续下一份；
5. 不自动重启已标记`started=true`的sample。

只有确认进程根本没有创建时才允许修正命令后启动；如果是否已启动不确定，记`START_AMBIGUOUS`并跳过，避免重复费用。

认证失败、额度不足、模型不可用属于共享外部阻塞：停止剩余未启动样本并报告。普通单样本解析/翻译/PDF失败不停止整批。

## 5. 必须保存的证据

每个sample一行：

```text
sample_id, source_sha256, glossary_sha256|null, direction, model,
argv_redacted, started, exit_code, terminal_status,
output_pdf, output_pdf_sha256, page_count,
tracking_sidecars[], log_paths[]
```

`terminal_status`：`SUCCESS|PROCESS_FAILED|OUTPUT_MISSING|OUTPUT_INVALID|START_AMBIGUOUS|NOT_STARTED_EXTERNAL_STOP`。

## 6. 工具决策与验收

- 直接调用上游CLI，不fork、不monkeypatch。
- 不为测评增加产品功能；上游缺少tracking时后续内部指标记不支持。
- 运行脚本只放 `evaluation/e01/run_translation.py`。

执行命令形状：

```bash
python -B -m evaluation.e01.run_translation preflight --manifest evaluation/e01/frozen/source/documents.json --out-root examples/ci/output_gpt4o_terms_once_v1
python -B -m evaluation.e01.run_translation run --model gpt-4o --manifest evaluation/e01/frozen/source/documents.json --out-root examples/ci/output_gpt4o_terms_once_v1
python -B -m evaluation.e01.run_translation verify --run-manifest .runtime/e01/translation/run_manifest.json
```

CLI可按实际入口微调，但必须把最终exact argv写入manifest。

验收：12行全部有终态；每行最多一次process start；成功PDF可打开；没有覆盖历史结果；未修改产品代码；共享外部阻塞未被伪装成完成。

允许写入：`evaluation/e01/run_translation.py`、新输出根、`.runtime/e01/translation/**`、`.runtime/e01/stages/P04/**`。完成后提交评价脚本；生成PDF和日志是否提交按仓库现有忽略规则处理。停止，不启动P05。
