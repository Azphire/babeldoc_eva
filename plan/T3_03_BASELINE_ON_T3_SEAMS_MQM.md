# T3-03：在同一批新接缝上补跑 baseline MQM

## 目标

用 T3 已检测并完成评分的 16 条连续链作为固定评价全集，从历史 baseline 翻译记录中取出这些链的译文，再使用与 T3 完全相同的 GPT-4o MQM rubric 评分。最终报告给出 baseline、T3 和逐项差值，回答同一 source seam 下哪一臂的接缝翻译更好。

本计划由一个执行者独立完成，不拆 Agent，不重新翻译。

## 固定比较全集

| 文档 | chain 数 | member 数 |
|---|---:|---:|
| Courier-en | 13 | 27 |
| FD-en-v2 | 3 | 6 |
| 合计 | 16 | 33 |

全集从 `evaluation/runs/project_T3/project_trace/chain_metrics.json` 读取，不手抄 ID。每条 chain 以 `source_members`、顺序和 `boundary_kind` 精确匹配现有 T3 packet，并记录 `chain_id -> t3_packet_id`。历史 E01 的旧 packet 不进入本次 paired comparison，未映射项不得从分母删除。

## 输入门禁

- 起点至少包含 `bf8c202ee2b7620b0766243e5c37770ad47c3f58`，且不得清理用户已有修改。
- `.runtime/e01/translation/run_manifest.json` 必须可解析；Courier-en、FD-en-v2 必须是成功历史运行，各只有一个可读 tracking sidecar，baseline PDF SHA-256 与 manifest 一致。
- `source_comparability.json` 中两份文档必须为 `COMPARABLE_EXACT_SHA256` 或 `COMPARABLE_UNIQUE_PAGE_MAPPING`。
- T3 必须恰有 16 条 joint-success chain、16 个 packet 和 16 条 `SCORED` MQM 结果。
- `OPENAI_API_KEY` 只检查是否存在，不打印、不写入产物。
- 身份或数量不符立即停止并报告具体文件与实际值，不能自行替换输入。

## baseline target 映射

从 tracking 的 `page`、`cross_page`、`cross_column` 展平 paragraph record，并保留 group、page、index、source_ref、source text 和 output。同一稳定身份的重复记录先去重。

每个 T3 source member 按下列顺序匹配：

1. 通过 `source_comparability.json` 把 T3 页码映射到 baseline 页码，只在该页寻找候选。
2. tracking 有对应 source_ref 时优先精确匹配，否则比较 source text。
3. 匹配规范化只做 NFKC、去 soft hyphen、连接换行断词、去 `<style ...>` 标签和合并空白；packet 中的 source text 始终原样复制 T3 packet。
4. 接受规范化全文相等；若不等，只接受唯一的双向包含候选。
5. 候选必须唯一且 output 非空；零个、多个或空 output 都是显式映射失败。

首次自动映射写入 `mapping.jsonl`。如有歧义，可用 `evaluation/config/project_T3_baseline_seam_overrides.json`，但每个 override 只能以 `group + page + index` 指向已有 tracking record，并再次验证 source 相等或包含关系；override 不能携带译文。

## baseline packet 与自动 MQM

仅当 33/33 members 全部映射成功时生成 16 个 packet。每个 packet 从对应 T3 packet 原样复制 family、boundary kind、语言、source members、role 与顺序，只替换 target text。packet ID 为 `BASE-T3-MQM-` 加规范化 packet 内容 SHA-256 的前 20 位，保证重复 prepare 稳定。

输出目录：

```text
evaluation/runs/project_T3/baseline_same_seams/
  mapping.jsonl
  packets/
  item_results.jsonl
  paired_items.csv
  summary.json
  raw/.gitignore
```

复用 `evaluation/e01/mqm/prompt.txt`、`response_schema.json`、`validate_score`、`calculate_penalty` 和现有 MQM runner。模型固定 `gpt-4o`，`temperature=0`，`max_tokens=1200`，SDK `max_retries=0`。正常为 16 次请求；raw response 写入 ignored 的 `raw/`。只允许通过 `--rerun-incomplete` 重跑网络或格式失败项，已 `SCORED` 项不得重跑。

```powershell
python -B -m evaluation.harness.cli baseline-seam-mqm-prepare `
  --run evaluation/runs/project_T3 `
  --baseline-manifest .runtime/e01/translation/run_manifest.json

python -B -m evaluation.harness.cli baseline-seam-mqm-run `
  --run evaluation/runs/project_T3 `
  --model gpt-4o
```

## paired comparison 与报告

baseline 16/16 `SCORED` 后按 `chain_id` 与 T3 配对。`paired_items.csv` 每条 chain 一行，包含文档、chain、boundary kind、member count，两臂的 adequacy、fluency、coherence、penalty、omission、duplication、boundary break，以及每项 `delta = T3 - baseline`。

按文档和全部 16 条分别计算 macro mean。adequacy、fluency、coherence 的 `delta > 0` 表示 T3 更好；penalty 与三类错误率的 `delta < 0` 表示 T3 更好。报告保留原 T3 standalone 表，并增加：

1. baseline 在 T3 16 条新接缝上的 standalone MQM；
2. baseline vs T3 paired MQM 与 delta；
3. mapping/scoring coverage（Courier 13/13、FD 3/3、总计 16/16）。

历史 E01 旧接缝得分不能混入这些 paired 均值。

## 最小验证与验收

离线 smoke test 使用临时 JSON 覆盖 2-member chain、3-member chain、唯一匹配、歧义拒绝，以及 delta 方向与宏均值，不调用真实 API。

```powershell
python -B -m unittest evaluation.harness.test_baseline_seam_mqm_smoke
python -B -m evaluation.harness.cli finalize --run evaluation/runs/project_T3
python -B -m evaluation.harness.cli verify --run evaluation/runs/project_T3
```

验收要求：固定全集仍为 Courier 13、FD 3；33/33 members 映射成功；16/16 baseline packets `SCORED`；每个 baseline packet 与对应 T3 packet 的 source、role、顺序和 boundary kind 一致；paired CSV 恰有 16 个不同 chain；报告同时包含 baseline、T3、delta 和 16/16 coverage；T3 原 packet/MQM 哈希不变；API key、raw response、runtime、PDF 和无关修改不提交；不重新翻译、不修改产品功能；smoke、finalize、verify 全部通过。

## 提交

验收通过后只提交一次：

```powershell
git add evaluation plan/T3_03_BASELINE_ON_T3_SEAMS_MQM.md
git status --short
git commit -m "eval: compare baseline on T3 seam universe"
```

提交前确认暂存区不含 `.runtime`、API key、raw response、PDF 或用户无关修改。执行到 commit 为止，不 push。
