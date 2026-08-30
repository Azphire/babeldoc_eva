# project_T3 翻译结果测评报告

## 1. 运行与输入身份

本次 standalone 主评价覆盖 2 个文档、17 个目标页；没有重新翻译。仅每个 sample 根目录的 `*.no_watermark.zh.mono.pdf` 被认作最终译文，临时 subset PDF 未进入结果。

| sample | 页数 | source SHA-256 | target SHA-256 | 本地身份 |
|---|---:|---|---|---|
| Courier-en | 8 | `8e3a1769f8a9adb8444db5c361228989161076800f3b2aff3367cf66ea1fb2d2` | `76aee53c80fad544e1e8cc7566105ede237a45cf5a73dd361003ae4854608704` | MATCHES_EXPECTED_IDENTITY |
| FD-en-v2 | 9 | `97db3198c5094b5c4fce768094a8d31e95b896689909c91e672847580ce373c1` | `52e4813b2af339115bf83b3b1d5fcd05a8ab26c39ae033197f556809137b6ae7` | MATCHES_EXPECTED_IDENTITY |

minimal-run 数据状态：Courier-en status=complete, translation_performed=True; FD-en-v2 status=complete, translation_performed=True。

## 2. 与 E01 的复用关系

PDF 守恒、文本层、固定资产、缺陷、术语 occurrence/strict/LTCR、seam capture/completeness 和不提前舍入的聚合均直接调用 `evaluation/e01` 实现；自动 MQM 原样读取 E01 prompt、response schema、模型 `gpt-4o`、temperature=0、max_tokens=1200。Agent 代理复用 E01 A/B/C 类别合并规则和既有 rubric，T3 独有 family 仅增加相同结构的专项 rubric。所有代理结果均标记 `AGENT_PROXY`，不称为真人评价。

## 3. 严格 reference-free 版面、legacy 差异与 PDF 守恒

正式新指标为 `layout.reference_free_overlap` 与 `layout.reference_free_alignment`。Overlap 对每个元素累加其相对自身面积的所有有向侵占，再只除以 N；旧 `directed_overlap_mean` 除以 N(N-1)。Alignment 对每个元素分别找六个同类轴的最近成本，再取六者最小值后除以 N；旧实现把六轴全部平均。公式没有改变；文本元素改由 PyMuPDF words 重建视觉行和 canonical 文本块，并与按既有规则去重的可见图像 occurrence 一同计分。旧 `layout.overlap/layout.alignment` 标为 `LEGACY_IMPLEMENTATION`，不进入正式比较。

| 文档 | 指标 | 值 | coverage |
|---|---|---:|---:|
| Courier-en | conservation.page_count | 1.000000 | 1.000000 |
| Courier-en | conservation.page_dimensions | 1.000000 | 1.000000 |
| Courier-en | conservation.source_handling_coverage | 0.938776 | 1.000000 |
| Courier-en | layout.fixed_asset_position | 1.000000 | 1.000000 |
| Courier-en | layout.fixed_image_iou | 1.000000 | 1.000000 |
| Courier-en | layout.reference_free_alignment | 0.006047 | 1.000000 |
| Courier-en | layout.reference_free_overlap | 0.074044 | 1.000000 |
| Courier-en | text_layer.searchable | 1.000000 | 1.000000 |
| Courier-en | text_layer.selectable | 1.000000 | 1.000000 |
| FD-en-v2 | conservation.page_count | 1.000000 | 1.000000 |
| FD-en-v2 | conservation.page_dimensions | 1.000000 | 1.000000 |
| FD-en-v2 | conservation.source_handling_coverage | 0.845771 | 1.000000 |
| FD-en-v2 | layout.fixed_asset_position | 1.000000 | 1.000000 |
| FD-en-v2 | layout.fixed_image_iou | 1.000000 | 1.000000 |
| FD-en-v2 | layout.reference_free_alignment | 0.003762 | 1.000000 |
| FD-en-v2 | layout.reference_free_overlap | 0.377633 | 1.000000 |
| FD-en-v2 | text_layer.searchable | 1.000000 | 1.000000 |
| FD-en-v2 | text_layer.selectable | 1.000000 | 1.000000 |

`conservation.source_handling_coverage` 使用 T3 coverage sidecar 的元素/连续链 universe，不与 E01 段落级 `source_to_translation` 做 paired delta。四类计数如下：

| 文档 | ordinary | joint | preserve | 未处理 | 已处理/总数 |
|---|---:|---:|---:|---:|---:|
| Courier-en | 106 | 27 | 5 | 9 | 138/147 (0.938776) |
| FD-en-v2 | 152 | 6 | 12 | 31 | 170/201 (0.845771) |

reference-free 指标只评价目标页面自身的设计几何；source→target IoU/position 只评价不应移动的像素一致资产；reflowed text 不做 source 几何 IoU。上游严格补算覆盖 12 个成功文档，缺失 PDF=0。

### 3.1 PDF 对象级诊断信号

| 文档 | 指标 | 值 | coverage |
|---|---|---:|---:|
| Courier-en | defects.final_deterministic_census | 45.625000 | 1.000000 |
| FD-en-v2 | defects.final_deterministic_census | 24.000000 | 1.000000 |

`defects.final_deterministic_census` 是 PDF 对象级诊断器，会累计文本对象交叠、抽取顺序变化和文字覆盖图片。它只用于定位可疑页面，`diagnostic_only=true`，不进入正式 paired comparison 或可见缺陷排名；最终可见缺陷以已有 `agent_proxy.page_visual.*` 结果为准。

## 4. Source 可比性与描述性 paired comparison

- Courier-en: COMPARABLE_UNIQUE_PAGE_MAPPING（SHA differs, but page size, normalized text, and major-image signatures map bijectively）
- FD-en-v2: COMPARABLE_UNIQUE_PAGE_MAPPING（SHA differs, but page size, normalized text, and major-image signatures map bijectively）

| 文档 | 指标 | baseline | T3 | Δ |
|---|---|---:|---:|---:|
| Courier-en | layout.reference_free_overlap | 0.093008 | 0.074044 | -0.018964 |
| Courier-en | layout.reference_free_alignment | 0.007096 | 0.006047 | -0.001049 |
| FD-en-v2 | layout.reference_free_overlap | 0.358355 | 0.377633 | 0.019278 |
| FD-en-v2 | layout.reference_free_alignment | 0.005291 | 0.003762 | -0.001529 |
| Courier-en | conservation.fixed_asset_presence | 1.000000 | 1.000000 | 0.000000 |
| Courier-en | conservation.page_count | 1.000000 | 1.000000 | 0.000000 |
| Courier-en | conservation.page_dimensions | 1.000000 | 1.000000 | 0.000000 |
| Courier-en | glossary.final_pdf_strict_compliance | 0.769231 | 0.550000 | -0.219231 |
| Courier-en | glossary.loader_delivery | 1.000000 | 0.928571 | -0.071429 |
| Courier-en | glossary.prompt_delivery | 1.000000 | 1.000000 | 0.000000 |
| Courier-en | glossary.raw_strict_compliance | 1.000000 | 0.950000 | -0.050000 |
| Courier-en | layout.fixed_asset_position | 1.000000 | 1.000000 | 0.000000 |
| Courier-en | layout.fixed_image_iou | 1.000000 | 1.000000 | 0.000000 |
| Courier-en | ltcr.cross_page | 1.000000 | 1.000000 | 0.000000 |
| Courier-en | ltcr.document | 1.000000 | 1.000000 | 0.000000 |
| Courier-en | seam.output_completeness | 1.000000 | 1.000000 | 0.000000 |
| Courier-en | text_layer.searchable | 1.000000 | 1.000000 | 0.000000 |
| Courier-en | text_layer.selectable | 1.000000 | 1.000000 | 0.000000 |
| FD-en-v2 | conservation.fixed_asset_presence | 1.000000 | 1.000000 | 0.000000 |
| FD-en-v2 | conservation.page_count | 1.000000 | 1.000000 | 0.000000 |
| FD-en-v2 | conservation.page_dimensions | 1.000000 | 1.000000 | 0.000000 |
| FD-en-v2 | glossary.final_pdf_strict_compliance | 0.857143 | 0.857143 | 0.000000 |
| FD-en-v2 | glossary.loader_delivery | 1.000000 | 1.000000 | 0.000000 |
| FD-en-v2 | glossary.prompt_delivery | 1.000000 | 1.000000 | 0.000000 |
| FD-en-v2 | glossary.raw_strict_compliance | 0.857143 | 0.928571 | 0.071429 |
| FD-en-v2 | layout.fixed_asset_position | 1.000000 | 1.000000 | 0.000000 |
| FD-en-v2 | layout.fixed_image_iou | 1.000000 | 1.000000 | 0.000000 |
| FD-en-v2 | ltcr.cross_page | 1.000000 | 1.000000 | 0.000000 |
| FD-en-v2 | ltcr.document | 1.000000 | 1.000000 | 0.000000 |
| FD-en-v2 | seam.output_completeness | 1.000000 | 1.000000 | 0.000000 |
| FD-en-v2 | text_layer.searchable | 1.000000 | 1.000000 | 0.000000 |
| FD-en-v2 | text_layer.selectable | 1.000000 | 1.000000 | 0.000000 |

paired delta 仅在 source identity 门禁通过后生成，且表中只呈现 item universe 与计算含义在两臂一致的显式允许指标；standalone T3 主结论不依赖 paired comparison。

## 5. 接缝、连续链与翻译质量

- Courier-en: chains=13，members=27，completeness=1.000000，single-request=1.000000。
- FD-en-v2: chains=3，members=6，completeness=1.000000，single-request=1.000000。

所有实际应用链都生成一份自动 MQM packet 和一份 A/B 代理 packet；自动结果终态：{'SCORED': 16}。seam capture、member completeness、single-request、ordinary exclusion 和 refill conservation 分开记账，不能用“联合调用成功”替代最终语义质量判断。

T3 standalone 自动 MQM 仍只评价当前 16 个实际连续链。baseline same-seam 评价从历史 tracking 中映射相同 source members，复用完全相同的 E01 prompt、schema、模型与 penalty 算法，因此下方 paired delta 只改变 target members。adequacy/fluency/coherence 的 Δ>0 表示 T3 更好；penalty 与三类错误率的 Δ<0 表示 T3 更好。0–4 分、penalty/发生率与下方 Agent proxy 的 0–100 分分表展示，不合成总分。

| 文档 | adequacy (0–4) | fluency (0–4) | coherence (0–4) | penalty | omission rate | duplication rate | boundary-break rate | coverage |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Courier-en | 3.461538 | 3.769231 | 3.615385 | 2.230769 | 0.461538 | 0.000000 | 0.230769 | 1.000000 |
| FD-en-v2 | 3.666667 | 3.666667 | 3.666667 | 2.000000 | 0.000000 | 0.000000 | 0.333333 | 1.000000 |

### 5.1 baseline 在 T3 16 条新接缝上的 standalone MQM

| 文档 | chains | adequacy | fluency | coherence | penalty | omission rate | duplication rate | boundary-break rate | scoring coverage |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Courier-en | 13 | 3.846154 | 3.923077 | 3.846154 | 0.307692 | 0.076923 | 0.000000 | 0.000000 | 1.000000 |
| FD-en-v2 | 3 | 4.000000 | 4.000000 | 4.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 1.000000 |
| ALL | 16 | 3.875000 | 3.937500 | 3.875000 | 0.250000 | 0.062500 | 0.000000 | 0.000000 | 1.000000 |

### 5.2 baseline vs T3 same-seam paired MQM

| 文档 | 指标 | baseline | T3 | Δ = T3-baseline | 越高/越低越好 | 本项较优 |
|---|---|---:|---:|---:|---|---|
| Courier-en | adequacy | 3.846154 | 3.461538 | -0.384615 | 越高 | BASELINE |
| Courier-en | fluency | 3.923077 | 3.769231 | -0.153846 | 越高 | BASELINE |
| Courier-en | coherence | 3.846154 | 3.615385 | -0.230769 | 越高 | BASELINE |
| Courier-en | penalty | 0.307692 | 2.230769 | 1.923077 | 越低 | BASELINE |
| Courier-en | omission | 0.076923 | 0.461538 | 0.384615 | 越低 | BASELINE |
| Courier-en | duplication | 0.000000 | 0.000000 | 0.000000 | 越低 | TIE |
| Courier-en | boundary_break | 0.000000 | 0.230769 | 0.230769 | 越低 | BASELINE |
| FD-en-v2 | adequacy | 4.000000 | 3.666667 | -0.333333 | 越高 | BASELINE |
| FD-en-v2 | fluency | 4.000000 | 3.666667 | -0.333333 | 越高 | BASELINE |
| FD-en-v2 | coherence | 4.000000 | 3.666667 | -0.333333 | 越高 | BASELINE |
| FD-en-v2 | penalty | 0.000000 | 2.000000 | 2.000000 | 越低 | BASELINE |
| FD-en-v2 | omission | 0.000000 | 0.000000 | 0.000000 | 越低 | TIE |
| FD-en-v2 | duplication | 0.000000 | 0.000000 | 0.000000 | 越低 | TIE |
| FD-en-v2 | boundary_break | 0.000000 | 0.333333 | 0.333333 | 越低 | BASELINE |
| ALL | adequacy | 3.875000 | 3.500000 | -0.375000 | 越高 | BASELINE |
| ALL | fluency | 3.937500 | 3.750000 | -0.187500 | 越高 | BASELINE |
| ALL | coherence | 3.875000 | 3.625000 | -0.250000 | 越高 | BASELINE |
| ALL | penalty | 0.250000 | 2.187500 | 1.937500 | 越低 | BASELINE |
| ALL | omission | 0.062500 | 0.375000 | 0.312500 | 越低 | BASELINE |
| ALL | duplication | 0.000000 | 0.000000 | 0.000000 | 越低 | TIE |
| ALL | boundary_break | 0.000000 | 0.250000 | 0.250000 | 越低 | BASELINE |

同一 16 条 source seam 的七项宏均值按各自方向判定：T3 较优 0 项，baseline 较优 6 项，持平 1 项；结论为**baseline 整体更好**。

### 5.3 same-seam mapping / scoring coverage

| 文档 | member mapping | baseline scoring | paired coverage |
|---|---:|---:|---:|
| Courier-en | 27/27 | 13/13 | 13/13 |
| FD-en-v2 | 6/6 | 3/3 | 3/3 |
| ALL | 33/33 | 16/16 | 16/16 |

| 文档 | 指标 | 值 | coverage |
|---|---|---:|---:|
| Courier-en | agent_proxy.seam.adequacy | 96.846154 | 1.000000 |
| Courier-en | agent_proxy.seam.boundary_break_rate | 0.000000 | 1.000000 |
| Courier-en | agent_proxy.seam.boundary_integrity | 99.461538 | 1.000000 |
| Courier-en | agent_proxy.seam.coherence | 96.500000 | 1.000000 |
| Courier-en | agent_proxy.seam.duplication | 100.000000 | 1.000000 |
| Courier-en | agent_proxy.seam.duplication_rate | 0.000000 | 1.000000 |
| Courier-en | agent_proxy.seam.fluency | 95.500000 | 1.000000 |
| Courier-en | agent_proxy.seam.mqm | 96.346154 | 1.000000 |
| Courier-en | agent_proxy.seam.omission | 99.538462 | 1.000000 |
| Courier-en | agent_proxy.seam.omission_rate | 0.076923 | 1.000000 |
| FD-en-v2 | agent_proxy.seam.adequacy | 96.333333 | 1.000000 |
| FD-en-v2 | agent_proxy.seam.boundary_break_rate | 0.000000 | 1.000000 |
| FD-en-v2 | agent_proxy.seam.boundary_integrity | 99.500000 | 1.000000 |
| FD-en-v2 | agent_proxy.seam.coherence | 95.333333 | 1.000000 |
| FD-en-v2 | agent_proxy.seam.duplication | 100.000000 | 1.000000 |
| FD-en-v2 | agent_proxy.seam.duplication_rate | 0.000000 | 1.000000 |
| FD-en-v2 | agent_proxy.seam.fluency | 91.833333 | 1.000000 |
| FD-en-v2 | agent_proxy.seam.mqm | 94.000000 | 1.000000 |
| FD-en-v2 | agent_proxy.seam.omission | 100.000000 | 1.000000 |
| FD-en-v2 | agent_proxy.seam.omission_rate | 0.000000 | 1.000000 |

## 6. LTCR 与人工术语逐层遵从

- Courier-en: decisions=14，eligible=12，delivery=0.928571，raw strict=0.916667，final strict=0.333333，SHA=MATCH。
- FD-en-v2: decisions=5，eligible=5，delivery=1.000000，raw strict=0.800000，final strict=0.600000，SHA=MATCH。

逐项 ledger 区分 decision 存在、source occurrence、HITL 接受/跳过、glossary freeze、prompt 送达、raw strict/variant 与 final strict/variant。source 不存在的决定保留为 `ABSENT_FROM_SOURCE`，但不进入 occurrence compliance 分母。若 decision SHA 漂移，实际遵从以 `hitl_apply.report.applied` 为准。

## 7. T3 trace：ArticleIR、分类、TOC/缩进与 drop-cap

- ArticleIR: Courier-en=SCORED; FD-en-v2=SCORED
- 分类: Courier-en=SCORED; FD-en-v2=SCORED
- 连续链: Courier-en=SCORED; FD-en-v2=SCORED
- 术语决定: Courier-en=SCORED; FD-en-v2=SCORED
- 排版: Courier-en=SCORED; FD-en-v2=SCORED
- Drop-cap: Courier-en=SCORED; FD-en-v2=SCORED
- Repair: Courier-en=SCORED; FD-en-v2=SCORED

元素 role 代理评审覆盖=0.690909，macro-F1=0.184829；per-role precision/recall/F1 见 `agent_proxy/agreement.json`。人工 page-kind 决定与无人工决定时的机器诊断分开处理。keep drop-cap 均按 human→candidate→apply→intent→render→final-visible 六层记录，最终可见层来自 A/B/C 代理。

| 文档 | 指标 | 值 | coverage |
|---|---|---:|---:|
| Courier-en | agent_proxy.drop_cap.compliance | 1.000000 | 1.000000 |
| Courier-en | agent_proxy.element_role.accuracy | 0.454545 | 0.745763 |
| Courier-en | agent_proxy.page_kind.compliance | 1.000000 | 1.000000 |
| Courier-en | agent_proxy.page_visual.abnormal_whitespace_rate | 0.000000 | 1.000000 |
| Courier-en | agent_proxy.page_visual.fragments_rate | 0.000000 | 1.000000 |
| Courier-en | agent_proxy.page_visual.layout_quality | 4.750000 | 1.000000 |
| Courier-en | agent_proxy.page_visual.overflow_rate | 0.000000 | 1.000000 |
| Courier-en | agent_proxy.page_visual.overlap_rate | 0.000000 | 1.000000 |
| Courier-en | agent_proxy.typography_visual.compliance | 1.000000 | 1.000000 |
| FD-en-v2 | agent_proxy.drop_cap.compliance | 1.000000 | 1.000000 |
| FD-en-v2 | agent_proxy.element_role.accuracy | 0.281250 | 0.627451 |
| FD-en-v2 | agent_proxy.page_visual.abnormal_whitespace_rate | 0.000000 | 1.000000 |
| FD-en-v2 | agent_proxy.page_visual.fragments_rate | 0.000000 | 1.000000 |
| FD-en-v2 | agent_proxy.page_visual.layout_quality | 4.277778 | 1.000000 |
| FD-en-v2 | agent_proxy.page_visual.overflow_rate | 0.222222 | 1.000000 |
| FD-en-v2 | agent_proxy.page_visual.overlap_rate | 0.000000 | 1.000000 |
| FD-en-v2 | agent_proxy.typography_visual.compliance | 1.000000 | 1.000000 |

## 8. Detector / Repair 闭环

- Courier-en: before=6，after=6，accepted=0，termination=all_candidates_refused；本轮没有产生修复改善。
- FD-en-v2: before=15，after=15，accepted=0，termination=all_candidates_refused；本轮没有产生修复改善。

| 文档 | 指标 | 值 | coverage |
|---|---|---:|---:|
| Courier-en | agent_proxy.repair_residual.visible_rate | 0.600000 | 0.833333 |
| FD-en-v2 | agent_proxy.repair_residual.visible_rate | 0.533333 | 1.000000 |

没有 accepted action 时，accepted-action effectiveness 合法记为 `N_A_NO_CASE`，不把正常终止写成修复成功；before/after 镜像且无 accepted action 时结论明确为“本轮没有产生修复改善”。

## 9. 自动评分、Agent 代理与一致性

自动 MQM packets=16，终态={'SCORED': 16}。Agent tasks=200，family agreement 见 `agent_proxy/agreement.json`，substantive disagreement 全部交 Reviewer C。代理与自动分数互不提前暴露。

## 10. N/A、数据失败、coverage 与限制

最终 ledger 失败/N/A 状态计数={'NOT_EVALUABLE': 361, 'N_A_NO_CASE': 44}；明细见 `coverage_and_failures.csv`。主要限制：严格版面指标不评价翻译语义；Agent 结果是代理而非真人；缺少唯一证据时保持 typed N/A，不用 0 填充；自动模型不可用时保留失败原子项而不删除任务。

## 11. 实际命令

```text
python -B -m evaluation.harness.cli prepare --profile project_t3 --input examples/ci/output_T3 --run-id project_T3 --out evaluation/runs/project_T3
python -B -m evaluation.harness.cli automated-mqm --run evaluation/runs/project_T3 --model gpt-4o --rerun-incomplete
python -B -m evaluation.harness.cli baseline-seam-mqm-prepare --run evaluation/runs/project_T3 --baseline-manifest .runtime/e01/translation/run_manifest.json
python -B -m evaluation.harness.cli baseline-seam-mqm-run --run evaluation/runs/project_T3 --model gpt-4o --rerun-incomplete
# 按 agent_proxy/tasks.json 完成 A/B；仅分歧项交 C
python -B -m evaluation.harness.cli finalize --run evaluation/runs/project_T3
python -B -m evaluation.harness.cli verify --run evaluation/runs/project_T3
```
