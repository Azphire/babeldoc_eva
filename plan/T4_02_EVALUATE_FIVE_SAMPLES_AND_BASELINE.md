# T4-02：评价有链 T4 语料并与历史 baseline 做同接缝 MQM v2 配对

## 执行范围修订

原始输入目录包含五份已完成翻译。盘点发现 `CERNCourier-en` 与 `Vogue-en` 的
`chain_translation.report.json` 均没有 `joint_success` chain。用户随后明确批准跳过这
两份无链语料，只评价 `Courier-en`、`FD-en-v2`、`ITU-zh`。正式 manifest 必须仍记录
五份输入的盘点结果，并将两份排除项标为 `NO_CHAIN`；接缝、member、mapping 和 scoring
分母只包含三份有链语料，不允许静默删项。

## 目标与约束

- 复用现有全套 deterministic evaluator、ArticleIR/分类/页面类型/排版/drop-cap/repair
  trace、A/B/C Agent proxy 与 MQM v2；不重新翻译，不修改 BabelDOC 产品代码。
- `project_t4` profile 只固定本地输入根目录和原始文档数五；样本名、语言方向、页数、
  PDF/decision/sidecar 哈希和实际 chain 数均在 prepare 时发现并冻结。
- packet 语言来自各文档 direction；ID 哈希 seed 来自 `manifest.run_id`，T4 使用可读
  `T4-*` 前缀；chain、member 和 reviewer task 数动态计算。
- T4 MQM 与 baseline MQM 都只能使用
  `evaluation/runs/mqm_v2_calibration/model_selection.json` 中唯一的 `SELECTED` 模型、
  同一 prompt v2、schema、参数和 `build_judge_input()` 拼接函数。
- baseline 文档全集来自当前 manifest；每条 source member 只能按 source ref、规范化全文
  相等或唯一双向包含映射历史 tracking。映射失败保留在分母并停止，不从 baseline PDF 猜译文。
- 所有 MQM 明细逐 seam 展示完整原文、代码预拼译文、adequacy/fluency/coherence、penalty、
  omission/duplication/boundary_break 和 errors；长文本不放入横向 Markdown 表。
- T3 历史目录、MQM v1 prompt/result/report 不重写；不提交 API key、raw response、`.runtime`、
  PDF 或渲染 PNG。

## 命令

```powershell
python -B -m evaluation.harness.cli prepare `
  --profile project_t4 `
  --input examples/ci/output_T4 `
  --run-id project_T4 `
  --out evaluation/runs/project_T4

python -B -m evaluation.harness.cli automated-mqm `
  --run evaluation/runs/project_T4 `
  --prompt-version v2 `
  --model-selection evaluation/runs/mqm_v2_calibration/model_selection.json

python -B -m evaluation.harness.cli baseline-seam-mqm-prepare `
  --run evaluation/runs/project_T4 `
  --baseline-manifest .runtime/e01/translation/run_manifest.json

python -B -m evaluation.harness.cli baseline-seam-mqm-run `
  --run evaluation/runs/project_T4 `
  --prompt-version v2 `
  --model-selection evaluation/runs/mqm_v2_calibration/model_selection.json

python -B -m evaluation.harness.cli finalize --run evaluation/runs/project_T4
python -B -m evaluation.harness.cli verify --run evaluation/runs/project_T4
```

仅用 `--rerun-incomplete` 重跑未评分项，绝不重跑 `SCORED` 项。完成 A/B 独立评价后，
只有 substantive disagreement 交 C。

## 验收

- manifest 盘点五份输入，正式评价三份，另两份明确记录为 `NO_CHAIN`；三份各至少一条链。
- T4 为 C/C `SCORED`；baseline 为 M/M `MAPPED` 且 C/C `SCORED`；paired report 恰有
  C 个不同 chain。
- 两臂 prompt SHA、model、schema 与参数相同；三份逐接缝专项报告和完整总报告均生成。
- `finalize`、`verify`、唯一更新的离线 smoke 与现有 evaluator 回归全部通过。
- T3 历史工件哈希不变；暂存区仅含本计划 evaluator、profile、smoke 和报告。

验收后提交一次，不 push：

```powershell
git add evaluation plan/T4_02_EVALUATE_FIVE_SAMPLES_AND_BASELINE.md
git commit -m "eval: evaluate T4 and paired baseline seams"
```
