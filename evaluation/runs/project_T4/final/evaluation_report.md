# project_T4 三份有链语料完整测评报告

## 1. 范围、身份与可复现配置

本次按用户批准的范围评价 3 份具有实际 `joint_success` 连续链的完成译文；未重新翻译。输入目录共发现 5 份文档，以下两份无链语料显式排除：

- CERNCourier-en: NO_CHAIN（chain_translation.report.json contains no joint_success chain）
- Vogue-en: NO_CHAIN（chain_translation.report.json contains no joint_success chain）

| sample | direction | pages | source SHA-256 | target SHA-256 | decisions SHA-256 |
|---|---|---:|---|---|---|
| Courier-en | en-zh | 8 | `1cd33913d4212a46bf904096167d4b9829ea786718ca41e78916e94d53386e32` | `c4bb4e35f1159bc76a338353c1bc67ed1f98aec1b954c074fca4f3b784e61e24` | `6d54f7ba41da9dff19b8f41a2fa38ecde0dc1b3822eb8786314b96ca7a543ef6` |
| FD-en-v2 | en-zh | 9 | `eea87f15178c2018756884b32b9750f0a1cdde285255619de1bf20bb2bd86a5e` | `d43de4056488b64d266b464c5725cd132487abc42e13f60204924d99cf6476a7` | `c15c46cd23455a0facff1912451bb1cc1263b1d9b390d96a32d402e2f638e17a` |
| ITU-zh | zh-en | 8 | `f446faca48e76ced1a367b4c92a73b1435c0967064b579359cadcdb4c20c438d` | `67fec7bbb24ca73edfff02429d82e611fd6a31628b696b1e234c237808ab8c66` | `d23fcaada0b4b80cf50af8bb74d1d93a5eb810cdaaff040fd18fad841b3254b6` |

- prompt v2 SHA-256：`a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f`
- selected model：`gpt-5.6-luna`
- model parameters：`{'max_completion_tokens': 1200, 'max_retries': 0, 'reasoning_effort': 'medium'}`
- T4/baseline provenance 完全相同：True
- chains (C)：17
- members (M)：35
- T4 scoring coverage：17/17
- baseline mapping coverage：35/35
- baseline scoring coverage：17/17

## 2. 连续链与 source handling

- Courier-en: chains=13，members=27，completeness=1.000000，single-request=1.000000。
- FD-en-v2: chains=3，members=6，completeness=1.000000，single-request=1.000000。
- ITU-zh: chains=1，members=2，completeness=1.000000，single-request=1.000000。

| 文档 | ordinary | joint | preserve | 未处理 | 已处理/总数 |
|---|---:|---:|---:|---:|---:|
| Courier-en | 98 | 27 | 5 | 17 | 130/147 (0.884354) |
| FD-en-v2 | 150 | 6 | 12 | 33 | 168/201 (0.835821) |
| ITU-zh | 73 | 2 | 0 | 24 | 75/99 (0.757576) |

## 3. T4 MQM v2

| 文档 | adequacy (0–4) | fluency (0–4) | coherence (0–4) | penalty | omission rate | duplication rate | boundary-break rate | coverage |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Courier-en | 3.615385 | 3.538462 | 4.000000 | 0.846154 | 0.076923 | 0.000000 | 0.000000 | 1.000000 |
| FD-en-v2 | 3.333333 | 3.000000 | 4.000000 | 1.000000 | 0.000000 | 0.000000 | 0.000000 | 1.000000 |
| ITU-zh | 3.000000 | 3.000000 | 4.000000 | 1.000000 | 0.000000 | 0.000000 | 0.000000 | 1.000000 |

完整逐接缝原文、代码预拼译文、七项结果与 errors 见 `mqm_T4_detailed.md`。

## 4. 历史 baseline 同接缝 MQM v2

| 文档 | chains | adequacy | fluency | coherence | penalty | omission rate | duplication rate | boundary-break rate | scoring coverage |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Courier-en | 13 | 2.923077 | 2.846154 | 3.307692 | 3.153846 | 0.153846 | 0.000000 | 0.384615 | 1.000000 |
| FD-en-v2 | 3 | 3.666667 | 3.333333 | 4.000000 | 0.666667 | 0.000000 | 0.000000 | 0.000000 | 1.000000 |
| ITU-zh | 1 | 4.000000 | 4.000000 | 4.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 1.000000 |
| ALL | 17 | 3.117647 | 3.000000 | 3.470588 | 2.529412 | 0.117647 | 0.000000 | 0.294118 | 1.000000 |

完整逐接缝明细见 `../baseline_same_seams/mqm_baseline_detailed.md`。

## 5. baseline vs T4 配对比较

| 文档 | 指标 | baseline | T4 | Δ = T4-baseline | 越高/越低越好 | 本项较优 |
|---|---|---:|---:|---:|---|---|
| Courier-en | adequacy | 2.923077 | 3.615385 | 0.692308 | 越高 | T4 |
| Courier-en | fluency | 2.846154 | 3.538462 | 0.692308 | 越高 | T4 |
| Courier-en | coherence | 3.307692 | 4.000000 | 0.692308 | 越高 | T4 |
| Courier-en | penalty | 3.153846 | 0.846154 | -2.307692 | 越低 | T4 |
| Courier-en | omission | 0.153846 | 0.076923 | -0.076923 | 越低 | T4 |
| Courier-en | duplication | 0.000000 | 0.000000 | 0.000000 | 越低 | TIE |
| Courier-en | boundary_break | 0.384615 | 0.000000 | -0.384615 | 越低 | T4 |
| FD-en-v2 | adequacy | 3.666667 | 3.333333 | -0.333333 | 越高 | BASELINE |
| FD-en-v2 | fluency | 3.333333 | 3.000000 | -0.333333 | 越高 | BASELINE |
| FD-en-v2 | coherence | 4.000000 | 4.000000 | 0.000000 | 越高 | TIE |
| FD-en-v2 | penalty | 0.666667 | 1.000000 | 0.333333 | 越低 | BASELINE |
| FD-en-v2 | omission | 0.000000 | 0.000000 | 0.000000 | 越低 | TIE |
| FD-en-v2 | duplication | 0.000000 | 0.000000 | 0.000000 | 越低 | TIE |
| FD-en-v2 | boundary_break | 0.000000 | 0.000000 | 0.000000 | 越低 | TIE |
| ITU-zh | adequacy | 4.000000 | 3.000000 | -1.000000 | 越高 | BASELINE |
| ITU-zh | fluency | 4.000000 | 3.000000 | -1.000000 | 越高 | BASELINE |
| ITU-zh | coherence | 4.000000 | 4.000000 | 0.000000 | 越高 | TIE |
| ITU-zh | penalty | 0.000000 | 1.000000 | 1.000000 | 越低 | BASELINE |
| ITU-zh | omission | 0.000000 | 0.000000 | 0.000000 | 越低 | TIE |
| ITU-zh | duplication | 0.000000 | 0.000000 | 0.000000 | 越低 | TIE |
| ITU-zh | boundary_break | 0.000000 | 0.000000 | 0.000000 | 越低 | TIE |
| ALL | adequacy | 3.117647 | 3.529412 | 0.411765 | 越高 | T4 |
| ALL | fluency | 3.000000 | 3.411765 | 0.411765 | 越高 | T4 |
| ALL | coherence | 3.470588 | 4.000000 | 0.529412 | 越高 | T4 |
| ALL | penalty | 2.529412 | 0.882353 | -1.647059 | 越低 | T4 |
| ALL | omission | 0.117647 | 0.058824 | -0.058824 | 越低 | T4 |
| ALL | duplication | 0.000000 | 0.000000 | 0.000000 | 越低 | TIE |
| ALL | boundary_break | 0.294118 | 0.000000 | -0.294118 | 越低 | T4 |

同一 17 条 source seam 的七项宏均值按各自方向判定：T4 较优 6 项，baseline 较优 0 项，持平 1 项；结论为**T4 整体更好**。

| 文档 | member mapping | baseline scoring | paired coverage |
|---|---:|---:|---:|
| Courier-en | 27/27 | 13/13 | 13/13 |
| FD-en-v2 | 6/6 | 3/3 | 3/3 |
| ITU-zh | 2/2 | 1/1 | 1/1 |
| ALL | 35/35 | 17/17 | 17/17 |

逐 chain 原文、两臂译文与 delta 见 `../baseline_same_seams/mqm_paired_comparison.md`。

## 6. reference-free 与历史 E01 描述性比较

| 文档 | 指标 | baseline | T4 | Δ=T4-baseline |
|---|---|---:|---:|---:|
| Courier-en | layout.reference_free_overlap | 0.093008 | 0.082730 | -0.010278 |
| Courier-en | layout.reference_free_alignment | 0.007096 | 0.006284 | -0.000812 |
| FD-en-v2 | layout.reference_free_overlap | 0.358355 | 0.352830 | -0.005525 |
| FD-en-v2 | layout.reference_free_alignment | 0.005291 | 0.004275 | -0.001017 |
| ITU-zh | layout.reference_free_overlap | 0.272183 | 0.294640 | 0.022457 |
| ITU-zh | layout.reference_free_alignment | 0.005063 | 0.004714 | -0.000349 |
| Courier-en | conservation.fixed_asset_presence | 1.000000 | 1.000000 | 0.000000 |
| Courier-en | conservation.page_count | 1.000000 | 1.000000 | 0.000000 |
| Courier-en | conservation.page_dimensions | 1.000000 | 1.000000 | 0.000000 |
| Courier-en | glossary.final_pdf_strict_compliance | 0.769231 | 0.550000 | -0.219231 |
| Courier-en | glossary.loader_delivery | 1.000000 | 0.928571 | -0.071429 |
| Courier-en | glossary.prompt_delivery | 1.000000 | 1.000000 | 0.000000 |
| Courier-en | glossary.raw_strict_compliance | 1.000000 | 0.750000 | -0.250000 |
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
| ITU-zh | conservation.fixed_asset_presence | 1.000000 | 1.000000 | 0.000000 |
| ITU-zh | conservation.page_count | 1.000000 | 1.000000 | 0.000000 |
| ITU-zh | conservation.page_dimensions | 1.000000 | 1.000000 | 0.000000 |
| ITU-zh | glossary.final_pdf_strict_compliance | 0.461538 | 0.705882 | 0.244344 |
| ITU-zh | glossary.loader_delivery | 1.000000 | 0.818182 | -0.181818 |
| ITU-zh | glossary.prompt_delivery | 1.000000 | 0.784314 | -0.215686 |
| ITU-zh | glossary.raw_strict_compliance | 0.894737 | 0.745098 | -0.149639 |
| ITU-zh | layout.fixed_asset_position | 1.000000 | 1.000000 | 0.000000 |
| ITU-zh | layout.fixed_image_iou | 1.000000 | 1.000000 | 0.000000 |
| ITU-zh | ltcr.cross_page | 1.000000 | 1.000000 | 0.000000 |
| ITU-zh | ltcr.document | 1.000000 | 1.000000 | 0.000000 |
| ITU-zh | text_layer.searchable | 1.000000 | 1.000000 | 0.000000 |
| ITU-zh | text_layer.selectable | 1.000000 | 1.000000 | 0.000000 |

## 7. 全套 evaluator 文档级结果

| 文档 | 指标 | 状态 | 值 | coverage |
|---|---|---|---:|---:|
| Courier-en | agent_proxy.drop_cap.compliance | None | 1.000000 | 1.000000 |
| Courier-en | agent_proxy.element_role.accuracy | None | 0.465116 | 0.728814 |
| Courier-en | agent_proxy.final_variant.compliance | None | 1.000000 | 1.000000 |
| Courier-en | agent_proxy.page_kind.compliance | None | 1.000000 | 1.000000 |
| Courier-en | agent_proxy.page_visual.abnormal_whitespace_rate | None | 0.000000 | 1.000000 |
| Courier-en | agent_proxy.page_visual.fragments_rate | None | 0.000000 | 1.000000 |
| Courier-en | agent_proxy.page_visual.layout_quality | None | 4.187500 | 1.000000 |
| Courier-en | agent_proxy.page_visual.overflow_rate | None | 0.000000 | 1.000000 |
| Courier-en | agent_proxy.page_visual.overlap_rate | None | 0.000000 | 1.000000 |
| Courier-en | agent_proxy.raw_variant.compliance | None | 1.000000 | 1.000000 |
| Courier-en | agent_proxy.repair_residual.visible_rate | None | N/A | 0.000000 |
| Courier-en | agent_proxy.seam.adequacy | None | 95.576923 | 1.000000 |
| Courier-en | agent_proxy.seam.boundary_break_rate | None | 0.000000 | 1.000000 |
| Courier-en | agent_proxy.seam.boundary_integrity | None | 99.692308 | 1.000000 |
| Courier-en | agent_proxy.seam.coherence | None | 98.076923 | 1.000000 |
| Courier-en | agent_proxy.seam.duplication | None | 100.000000 | 1.000000 |
| Courier-en | agent_proxy.seam.duplication_rate | None | 0.000000 | 1.000000 |
| Courier-en | agent_proxy.seam.fluency | None | 94.076923 | 1.000000 |
| Courier-en | agent_proxy.seam.mqm | None | 95.230769 | 1.000000 |
| Courier-en | agent_proxy.seam.omission | None | 100.000000 | 1.000000 |
| Courier-en | agent_proxy.seam.omission_rate | None | 0.000000 | 1.000000 |
| Courier-en | agent_proxy.typography_visual.compliance | None | 1.000000 | 1.000000 |
| Courier-en | automated_mqm.adequacy | None | 3.615385 | 1.000000 |
| Courier-en | automated_mqm.boundary_break_rate | None | 0.000000 | 1.000000 |
| Courier-en | automated_mqm.coherence | None | 4.000000 | 1.000000 |
| Courier-en | automated_mqm.duplication_rate | None | 0.000000 | 1.000000 |
| Courier-en | automated_mqm.fluency | None | 3.538462 | 1.000000 |
| Courier-en | automated_mqm.omission_rate | None | 0.076923 | 1.000000 |
| Courier-en | automated_mqm.penalty | None | 0.846154 | 1.000000 |
| Courier-en | conservation.fixed_asset_presence | None | 1.000000 | 1.000000 |
| Courier-en | conservation.formula_placeholder | None | N/A | N/A |
| Courier-en | conservation.page_count | None | 1.000000 | 1.000000 |
| Courier-en | conservation.page_dimensions | None | 1.000000 | 1.000000 |
| Courier-en | conservation.reading_order | None | N/A | 0.000000 |
| Courier-en | conservation.source_handling_coverage | None | 0.884354 | 1.000000 |
| Courier-en | defects.final_deterministic_census | None | 45.625000 | 1.000000 |
| Courier-en | glossary.final_pdf_strict_compliance | None | 0.550000 | 1.000000 |
| Courier-en | glossary.loader_delivery | None | 0.928571 | 1.000000 |
| Courier-en | glossary.prompt_delivery | None | 1.000000 | 1.000000 |
| Courier-en | glossary.raw_strict_compliance | None | 0.750000 | 1.000000 |
| Courier-en | layout.alignment | None | 0.066953 | 1.000000 |
| Courier-en | layout.fixed_asset_position | None | 1.000000 | 1.000000 |
| Courier-en | layout.fixed_image_iou | None | 1.000000 | 1.000000 |
| Courier-en | layout.overlap | None | 0.001720 | 1.000000 |
| Courier-en | layout.primary_grid_preservation | None | N/A | 0.000000 |
| Courier-en | layout.reference_free_alignment | None | 0.006284 | 1.000000 |
| Courier-en | layout.reference_free_overlap | None | 0.082730 | 1.000000 |
| Courier-en | ltcr.cross_page | None | 1.000000 | 0.714286 |
| Courier-en | ltcr.document | None | 1.000000 | 0.714286 |
| Courier-en | mid_unit_column_break_rate | None | N/A | 0.000000 |
| Courier-en | mid_unit_page_break_rate | None | N/A | 0.000000 |
| Courier-en | project_trace.article_flow.placement_success | None | N/A | N/A |
| Courier-en | project_trace.article_ir.owner_coverage | None | 0.884354 | 1.000000 |
| Courier-en | project_trace.article_ir.reference_integrity | None | 0.000000 | 1.000000 |
| Courier-en | project_trace.chain.completeness | None | 1.000000 | 1.000000 |
| Courier-en | project_trace.chain.ordinary_exclusion | None | 1.000000 | 1.000000 |
| Courier-en | project_trace.chain.refill_coverage | None | 1.000000 | 1.000000 |
| Courier-en | project_trace.chain.single_request | None | 1.000000 | 1.000000 |
| Courier-en | project_trace.classification.element_coverage | None | 0.780303 | 1.000000 |
| Courier-en | project_trace.classification.page_kind_decision_agreement | None | 0.000000 | 1.000000 |
| Courier-en | project_trace.drop_cap.structural_compliance | None | 1.000000 | 1.000000 |
| Courier-en | project_trace.repair.accepted_action_effectiveness | None | N/A | N/A |
| Courier-en | project_trace.repair.issue_reduction | None | 0.000000 | 1.000000 |
| Courier-en | project_trace.repair.reference_integrity | None | 1.000000 | 1.000000 |
| Courier-en | project_trace.terms.decision_delivery | None | 0.928571 | 1.000000 |
| Courier-en | project_trace.terms.final_strict | None | 0.333333 | 1.000000 |
| Courier-en | project_trace.terms.occurrence_prompt_delivery | None | 0.891667 | 1.000000 |
| Courier-en | project_trace.terms.raw_strict | None | 0.833333 | 1.000000 |
| Courier-en | project_trace.typography.body_indent_application | None | 0.471910 | 1.000000 |
| Courier-en | project_trace.typography.title_typeset_success | None | 1.000000 | 1.000000 |
| Courier-en | seam.capture | None | N/A | 0.000000 |
| Courier-en | seam.output_completeness | None | 1.000000 | 1.000000 |
| Courier-en | text_layer.searchable | None | 1.000000 | 1.000000 |
| Courier-en | text_layer.selectable | None | 1.000000 | 1.000000 |
| FD-en-v2 | agent_proxy.drop_cap.compliance | None | 1.000000 | 1.000000 |
| FD-en-v2 | agent_proxy.element_role.accuracy | None | 0.294118 | 0.680000 |
| FD-en-v2 | agent_proxy.final_variant.compliance | None | 1.000000 | 1.000000 |
| FD-en-v2 | agent_proxy.page_kind.compliance | None | 1.000000 | 1.000000 |
| FD-en-v2 | agent_proxy.page_visual.abnormal_whitespace_rate | None | 0.000000 | 1.000000 |
| FD-en-v2 | agent_proxy.page_visual.fragments_rate | None | 0.000000 | 1.000000 |
| FD-en-v2 | agent_proxy.page_visual.layout_quality | None | 4.611111 | 1.000000 |
| FD-en-v2 | agent_proxy.page_visual.overflow_rate | None | 0.000000 | 1.000000 |
| FD-en-v2 | agent_proxy.page_visual.overlap_rate | None | 0.000000 | 1.000000 |
| FD-en-v2 | agent_proxy.raw_variant.compliance | None | 1.000000 | 1.000000 |
| FD-en-v2 | agent_proxy.repair_residual.visible_rate | None | N/A | 0.000000 |
| FD-en-v2 | agent_proxy.seam.adequacy | None | 92.500000 | 1.000000 |
| FD-en-v2 | agent_proxy.seam.boundary_break_rate | None | 0.000000 | 1.000000 |
| FD-en-v2 | agent_proxy.seam.boundary_integrity | None | 99.333333 | 1.000000 |
| FD-en-v2 | agent_proxy.seam.coherence | None | 95.333333 | 1.000000 |
| FD-en-v2 | agent_proxy.seam.duplication | None | 100.000000 | 1.000000 |
| FD-en-v2 | agent_proxy.seam.duplication_rate | None | 0.000000 | 1.000000 |
| FD-en-v2 | agent_proxy.seam.fluency | None | 89.000000 | 1.000000 |
| FD-en-v2 | agent_proxy.seam.mqm | None | 91.500000 | 1.000000 |
| FD-en-v2 | agent_proxy.seam.omission | None | 100.000000 | 1.000000 |
| FD-en-v2 | agent_proxy.seam.omission_rate | None | 0.000000 | 1.000000 |
| FD-en-v2 | agent_proxy.typography_visual.compliance | None | 1.000000 | 1.000000 |
| FD-en-v2 | automated_mqm.adequacy | None | 3.333333 | 1.000000 |
| FD-en-v2 | automated_mqm.boundary_break_rate | None | 0.000000 | 1.000000 |
| FD-en-v2 | automated_mqm.coherence | None | 4.000000 | 1.000000 |
| FD-en-v2 | automated_mqm.duplication_rate | None | 0.000000 | 1.000000 |
| FD-en-v2 | automated_mqm.fluency | None | 3.000000 | 1.000000 |
| FD-en-v2 | automated_mqm.omission_rate | None | 0.000000 | 1.000000 |
| FD-en-v2 | automated_mqm.penalty | None | 1.000000 | 1.000000 |
| FD-en-v2 | conservation.fixed_asset_presence | None | 1.000000 | 1.000000 |
| FD-en-v2 | conservation.formula_placeholder | None | N/A | N/A |
| FD-en-v2 | conservation.page_count | None | 1.000000 | 1.000000 |
| FD-en-v2 | conservation.page_dimensions | None | 1.000000 | 1.000000 |
| FD-en-v2 | conservation.reading_order | None | N/A | 0.000000 |
| FD-en-v2 | conservation.source_handling_coverage | None | 0.835821 | 1.000000 |
| FD-en-v2 | defects.final_deterministic_census | None | 21.333333 | 1.000000 |
| FD-en-v2 | glossary.final_pdf_strict_compliance | None | 0.857143 | 1.000000 |
| FD-en-v2 | glossary.loader_delivery | None | 1.000000 | 1.000000 |
| FD-en-v2 | glossary.prompt_delivery | None | 1.000000 | 1.000000 |
| FD-en-v2 | glossary.raw_strict_compliance | None | 0.928571 | 1.000000 |
| FD-en-v2 | layout.alignment | None | 0.060005 | 1.000000 |
| FD-en-v2 | layout.fixed_asset_position | None | 1.000000 | 1.000000 |
| FD-en-v2 | layout.fixed_image_iou | None | 1.000000 | 1.000000 |
| FD-en-v2 | layout.overlap | None | 0.004315 | 1.000000 |
| FD-en-v2 | layout.primary_grid_preservation | None | N/A | 0.000000 |
| FD-en-v2 | layout.reference_free_alignment | None | 0.004275 | 1.000000 |
| FD-en-v2 | layout.reference_free_overlap | None | 0.352830 | 1.000000 |
| FD-en-v2 | ltcr.cross_page | None | 1.000000 | 1.000000 |
| FD-en-v2 | ltcr.document | None | 1.000000 | 1.000000 |
| FD-en-v2 | mid_unit_column_break_rate | None | N/A | 0.000000 |
| FD-en-v2 | project_trace.article_flow.placement_success | None | N/A | N/A |
| FD-en-v2 | project_trace.article_ir.owner_coverage | None | 0.835821 | 1.000000 |
| FD-en-v2 | project_trace.article_ir.reference_integrity | None | 0.000000 | 1.000000 |
| FD-en-v2 | project_trace.chain.completeness | None | 1.000000 | 1.000000 |
| FD-en-v2 | project_trace.chain.ordinary_exclusion | None | 1.000000 | 1.000000 |
| FD-en-v2 | project_trace.chain.refill_coverage | None | 1.000000 | 1.000000 |
| FD-en-v2 | project_trace.chain.single_request | None | 1.000000 | 1.000000 |
| FD-en-v2 | project_trace.classification.element_coverage | None | 0.597884 | 1.000000 |
| FD-en-v2 | project_trace.classification.page_kind_decision_agreement | None | 0.000000 | 1.000000 |
| FD-en-v2 | project_trace.drop_cap.structural_compliance | None | 1.000000 | 1.000000 |
| FD-en-v2 | project_trace.repair.accepted_action_effectiveness | None | N/A | N/A |
| FD-en-v2 | project_trace.repair.issue_reduction | None | 0.000000 | 1.000000 |
| FD-en-v2 | project_trace.repair.reference_integrity | None | 1.000000 | 1.000000 |
| FD-en-v2 | project_trace.terms.decision_delivery | None | 1.000000 | 1.000000 |
| FD-en-v2 | project_trace.terms.final_strict | None | 0.600000 | 1.000000 |
| FD-en-v2 | project_trace.terms.occurrence_prompt_delivery | None | 0.980000 | 1.000000 |
| FD-en-v2 | project_trace.terms.raw_strict | None | 0.800000 | 1.000000 |
| FD-en-v2 | project_trace.typography.body_indent_application | None | 0.243590 | 1.000000 |
| FD-en-v2 | project_trace.typography.title_typeset_success | None | 1.000000 | 1.000000 |
| FD-en-v2 | seam.capture | None | N/A | 0.000000 |
| FD-en-v2 | seam.output_completeness | None | 1.000000 | 1.000000 |
| FD-en-v2 | text_layer.searchable | None | 1.000000 | 1.000000 |
| FD-en-v2 | text_layer.selectable | None | 1.000000 | 1.000000 |
| ITU-zh | agent_proxy.element_role.accuracy | None | 1.000000 | 1.000000 |
| ITU-zh | agent_proxy.final_variant.compliance | None | 1.000000 | 1.000000 |
| ITU-zh | agent_proxy.page_kind.compliance | None | 1.000000 | 1.000000 |
| ITU-zh | agent_proxy.page_visual.abnormal_whitespace_rate | None | 0.000000 | 1.000000 |
| ITU-zh | agent_proxy.page_visual.fragments_rate | None | 0.000000 | 1.000000 |
| ITU-zh | agent_proxy.page_visual.layout_quality | None | 4.500000 | 1.000000 |
| ITU-zh | agent_proxy.page_visual.overflow_rate | None | 0.000000 | 1.000000 |
| ITU-zh | agent_proxy.page_visual.overlap_rate | None | 0.000000 | 1.000000 |
| ITU-zh | agent_proxy.raw_variant.compliance | None | 0.333333 | 1.000000 |
| ITU-zh | agent_proxy.repair_residual.visible_rate | None | N/A | 0.000000 |
| ITU-zh | agent_proxy.seam.adequacy | None | 93.500000 | 1.000000 |
| ITU-zh | agent_proxy.seam.boundary_break_rate | None | 0.000000 | 1.000000 |
| ITU-zh | agent_proxy.seam.boundary_integrity | None | 97.500000 | 1.000000 |
| ITU-zh | agent_proxy.seam.coherence | None | 92.500000 | 1.000000 |
| ITU-zh | agent_proxy.seam.duplication | None | 100.000000 | 1.000000 |
| ITU-zh | agent_proxy.seam.duplication_rate | None | 0.000000 | 1.000000 |
| ITU-zh | agent_proxy.seam.fluency | None | 90.500000 | 1.000000 |
| ITU-zh | agent_proxy.seam.mqm | None | 91.500000 | 1.000000 |
| ITU-zh | agent_proxy.seam.omission | None | 100.000000 | 1.000000 |
| ITU-zh | agent_proxy.seam.omission_rate | None | 0.000000 | 1.000000 |
| ITU-zh | agent_proxy.typography_visual.compliance | None | 1.000000 | 1.000000 |
| ITU-zh | automated_mqm.adequacy | None | 3.000000 | 1.000000 |
| ITU-zh | automated_mqm.boundary_break_rate | None | 0.000000 | 1.000000 |
| ITU-zh | automated_mqm.coherence | None | 4.000000 | 1.000000 |
| ITU-zh | automated_mqm.duplication_rate | None | 0.000000 | 1.000000 |
| ITU-zh | automated_mqm.fluency | None | 3.000000 | 1.000000 |
| ITU-zh | automated_mqm.omission_rate | None | 0.000000 | 1.000000 |
| ITU-zh | automated_mqm.penalty | None | 1.000000 | 1.000000 |
| ITU-zh | conservation.fixed_asset_presence | None | 1.000000 | 1.000000 |
| ITU-zh | conservation.formula_placeholder | None | N/A | N/A |
| ITU-zh | conservation.page_count | None | 1.000000 | 1.000000 |
| ITU-zh | conservation.page_dimensions | None | 1.000000 | 1.000000 |
| ITU-zh | conservation.reading_order | None | N/A | 0.000000 |
| ITU-zh | conservation.source_handling_coverage | None | 0.757576 | 1.000000 |
| ITU-zh | defects.final_deterministic_census | None | 10.125000 | 1.000000 |
| ITU-zh | glossary.final_pdf_strict_compliance | None | 0.705882 | 1.000000 |
| ITU-zh | glossary.loader_delivery | None | 0.818182 | 1.000000 |
| ITU-zh | glossary.prompt_delivery | None | 0.784314 | 1.000000 |
| ITU-zh | glossary.raw_strict_compliance | None | 0.745098 | 1.000000 |
| ITU-zh | layout.alignment | None | 0.092656 | 1.000000 |
| ITU-zh | layout.fixed_asset_position | None | 1.000000 | 1.000000 |
| ITU-zh | layout.fixed_image_iou | None | 1.000000 | 1.000000 |
| ITU-zh | layout.overlap | None | 0.000296 | 1.000000 |
| ITU-zh | layout.primary_grid_preservation | None | N/A | 0.000000 |
| ITU-zh | layout.reference_free_alignment | None | 0.004714 | 1.000000 |
| ITU-zh | layout.reference_free_overlap | None | 0.294640 | 1.000000 |
| ITU-zh | ltcr.cross_page | None | 1.000000 | 0.571429 |
| ITU-zh | ltcr.document | None | 1.000000 | 0.571429 |
| ITU-zh | mid_unit_column_break_rate | None | N/A | 0.000000 |
| ITU-zh | project_trace.article_flow.placement_success | None | N/A | N/A |
| ITU-zh | project_trace.article_ir.owner_coverage | None | 0.757576 | 1.000000 |
| ITU-zh | project_trace.article_ir.reference_integrity | None | 0.000000 | 1.000000 |
| ITU-zh | project_trace.chain.completeness | None | 1.000000 | 1.000000 |
| ITU-zh | project_trace.chain.ordinary_exclusion | None | 1.000000 | 1.000000 |
| ITU-zh | project_trace.chain.refill_coverage | None | 1.000000 | 1.000000 |
| ITU-zh | project_trace.chain.single_request | None | 1.000000 | 1.000000 |
| ITU-zh | project_trace.classification.element_coverage | None | 0.687500 | 1.000000 |
| ITU-zh | project_trace.classification.page_kind_decision_agreement | None | 0.000000 | 1.000000 |
| ITU-zh | project_trace.repair.accepted_action_effectiveness | None | N/A | N/A |
| ITU-zh | project_trace.repair.issue_reduction | None | 0.000000 | 1.000000 |
| ITU-zh | project_trace.repair.reference_integrity | None | 1.000000 | 1.000000 |
| ITU-zh | project_trace.terms.decision_delivery | None | 0.818182 | 1.000000 |
| ITU-zh | project_trace.terms.final_strict | None | 0.700000 | 1.000000 |
| ITU-zh | project_trace.terms.occurrence_prompt_delivery | None | 1.500000 | 1.000000 |
| ITU-zh | project_trace.terms.raw_strict | None | 0.800000 | 1.000000 |
| ITU-zh | project_trace.typography.body_indent_application | None | N/A | N/A |
| ITU-zh | project_trace.typography.title_typeset_success | None | 1.000000 | 1.000000 |
| ITU-zh | seam.capture | None | N/A | 0.000000 |
| ITU-zh | seam.output_completeness | None | 1.000000 | 1.000000 |
| ITU-zh | text_layer.searchable | None | 1.000000 | 1.000000 |
| ITU-zh | text_layer.selectable | None | 1.000000 | 1.000000 |

## 8. ArticleIR、分类、页面类型、TOC/标题/缩进、drop-cap 与 repair trace

- ArticleIR: Courier-en=SCORED; FD-en-v2=SCORED; ITU-zh=SCORED
- 元素分类: Courier-en=SCORED; FD-en-v2=SCORED; ITU-zh=SCORED
- 连续链: Courier-en=SCORED; FD-en-v2=SCORED; ITU-zh=SCORED
- 术语: Courier-en=SCORED; FD-en-v2=SCORED; ITU-zh=SCORED
- 排版: Courier-en=SCORED; FD-en-v2=SCORED; ITU-zh=SCORED
- Drop-cap: Courier-en=SCORED; FD-en-v2=SCORED; ITU-zh=N_A_NO_CASE
- Repair: Courier-en=SCORED; FD-en-v2=SCORED; ITU-zh=SCORED

## 9. Agent proxy

该部分为 `AGENT_PROXY`。tasks=267，review_failed=0；A/B 独立结果及仅分歧项 C 的聚合见 `agent_proxy/agreement.json` 与 `agent_proxy/adjudicated.jsonl`。

## 10. coverage、typed N/A 与限制

最终 ledger 非 SCORED 状态计数：{'NOT_EVALUABLE': 566, 'N_A_NO_CASE': 58}。能力或证据缺失保留 typed N/A，未以 0 填充。两份无 chain 文档不进入本次接缝分母；结论仅适用于三份有链语料和这 17 条固定 source seam。

## 11. 实际命令

```text
python -B -m evaluation.harness.cli prepare --profile project_t4 --input examples/ci/output_T4 --run-id project_T4 --out evaluation/runs/project_T4
python -B -m evaluation.harness.cli automated-mqm --run evaluation/runs/project_T4 --prompt-version v2 --model-selection evaluation/runs/mqm_v2_calibration/model_selection.json
python -B -m evaluation.harness.cli baseline-seam-mqm-prepare --run evaluation/runs/project_T4 --baseline-manifest .runtime/e01/translation/run_manifest.json
python -B -m evaluation.harness.cli baseline-seam-mqm-run --run evaluation/runs/project_T4 --prompt-version v2 --model-selection evaluation/runs/mqm_v2_calibration/model_selection.json
python -B -m evaluation.harness.cli finalize --run evaluation/runs/project_T4
python -B -m evaluation.harness.cli verify --run evaluation/runs/project_T4
```
