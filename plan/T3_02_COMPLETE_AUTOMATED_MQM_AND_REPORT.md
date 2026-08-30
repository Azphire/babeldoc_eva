# T3-02：完成 GPT-4o 自动 MQM 并生成最终报告

## 范围与约束

- 仅补完 `evaluation/runs/project_T3` 已存在的 16 个自动 MQM packet。
- 模型固定为 `gpt-4o`；prompt、response schema、校验和 penalty 继续复用 `evaluation/e01/mqm`。
- 不重新翻译，不重新生成 packet，不重新执行 A/B/C 代理评审，不修改输入 PDF、decisions 或翻译 sidecars。
- `OPENAI_API_KEY` 仅在执行时从项目 `.env` 注入子进程；不输出、不持久化、不提交。

## 实施内容

1. `automated-mqm` 增加 `--rerun-incomplete`：保留 `SCORED` 与 raw response，仅重置 `SUBMISSION_AMBIGUOUS`、`NOT_STARTED_EXTERNAL_STOP`、`REQUEST_FAILED` 和 `INVALID_RESPONSE`。
2. 重置项清除旧 terminal/failure/request/response/usage 状态并设 `started=false`；默认无 flag 的锁行为保持不变。
3. `NETWORK_OR_TIMEOUT` 仅结束当前 packet 并继续后续项；认证、额度/限流、模型不可用和账户权限失败仍停止剩余调用；SDK `max_retries=0` 保持不变。
4. 最终报告增加按文档的 automated MQM standalone 表，单列 adequacy、fluency、coherence、penalty、三类发生率和 coverage；与 Agent proxy 0–100 分表分开展示，不生成伪 paired delta。

## 验证结果

- `python -B -m unittest evaluation.harness.test_mqm_resume_smoke`：PASS（1 test，无真实请求）。
- 首轮 `--rerun-incomplete` 即完成：16 packets、16 started calls、16 `SCORED`；无需第二轮。
- `item_results.jsonl` 恰有 16 行，每行均含 adequacy、fluency、coherence、penalty、omission、duplication、boundary break。
- `automated_judge/raw` 有 16 份可解析 JSON；继续由既有 `.gitignore` 排除。
- packet 数量、ID 与 SHA-256 未变化；Reviewer A/B/C SHA-256 未变化。
- final ledger 含 112 个 `SCORED` automated MQM 原子项（16×7），无 `automated_mqm.runtime`。
- 报告两个文档的 automated MQM coverage 均为 1；`run_summary.json` 为 `SCORED=16`、`data_failures=[]`。
- `python -B -m evaluation.harness.cli verify --run evaluation/runs/project_T3`：PASS；input protection 为 `changed_roots=[]`。
