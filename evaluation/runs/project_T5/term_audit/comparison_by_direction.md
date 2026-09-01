# T5 vs baseline by translation direction

Each score is recomputed directly from atomic page, fixed-element, paired-chain, or cross-page-pair units; document means are never averaged.

## EN_TO_ZH

| metric | unit | status | T5 n/d/score | baseline n/d/score | paired denominator | delta | coverage |
|---|---|---|---|---|---:|---:|---:|
| agent_proxy.page_visual.layout_quality | page | SCORED | 156.000000/33/4.727273 | 156.500000/33/4.742424 | 33 | -0.015152 | 1.000000 |
| layout.fixed_image_iou | fixed_element | SCORED | 112.999997/154/0.733766 | 148.994974/154/0.967500 | 154 | -0.233734 | 1.000000 |
| layout.reference_free_alignment | page | SCORED | 0.104754/32/0.003274 | 0.125490/32/0.003922 | 32 | -0.000648 | 1.000000 |
| layout.reference_free_overlap | page | SCORED | 8.497741/33/0.257507 | 9.919318/33/0.300585 | 33 | -0.043078 | 1.000000 |
| ltcr.cross_page | paired_cross_page_occurrence_pair | SCORED | 54.000000/56/0.964286 | 52.000000/56/0.928571 | 56 | 0.035714 | 1.000000 |
| mqm.same_seam.adequacy | paired_chain | SCORED | 74.000000/20/3.700000 | 61.000000/20/3.050000 | 20 | 0.650000 | 1.000000 |
| mqm.same_seam.boundary_break | paired_chain | SCORED | 0.000000/20/0.000000 | 6.000000/20/0.300000 | 20 | -0.300000 | 1.000000 |
| mqm.same_seam.coherence | paired_chain | SCORED | 80.000000/20/4.000000 | 69.000000/20/3.450000 | 20 | 0.550000 | 1.000000 |
| mqm.same_seam.duplication | paired_chain | SCORED | 0.000000/20/0.000000 | 0.000000/20/0.000000 | 20 | 0.000000 | 1.000000 |
| mqm.same_seam.fluency | paired_chain | SCORED | 68.000000/20/3.400000 | 60.000000/20/3.000000 | 20 | 0.400000 | 1.000000 |
| mqm.same_seam.omission | paired_chain | SCORED | 0.000000/20/0.000000 | 3.000000/20/0.150000 | 20 | -0.150000 | 1.000000 |
| mqm.same_seam.penalty | paired_chain | SCORED | 18.000000/20/0.900000 | 51.000000/20/2.550000 | 20 | -1.650000 | 1.000000 |
| text_layer.searchable | page | SCORED | 32.000000/33/0.969697 | 32.000000/33/0.969697 | 33 | 0.000000 | 1.000000 |
| text_layer.selectable | page | SCORED | 32.000000/32/1.000000 | 32.000000/32/1.000000 | 32 | 0.000000 | 1.000000 |
| decision.drop_cap.structural | human_decision_item | N_A_UNSUPPORTED_BASELINE | 4.000000/4/1.000000 | N/A/N/A/N/A | 0 | N/A | N/A |
| decision.drop_cap.visible | human_decision_item | N_A_UNSUPPORTED_BASELINE | 4.000000/4/1.000000 | N/A/N/A/N/A | 0 | N/A | N/A |
| decision.page_kind.structural | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0.000000/3/0.000000 | N/A/N/A/N/A | 0 | N/A | N/A |
| decision.page_kind.visible | human_decision_item | N_A_UNSUPPORTED_BASELINE | 3.000000/3/1.000000 | N/A/N/A/N/A | 0 | N/A | N/A |
| decision.term.final_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 77.000000/88/0.875000 | N/A/N/A/N/A | 0 | N/A | N/A |
| decision.term.loaded | source_occurrence | N_A_UNSUPPORTED_BASELINE | 88.000000/88/1.000000 | N/A/N/A/N/A | 0 | N/A | N/A |
| decision.term.prompt | source_occurrence | N_A_UNSUPPORTED_BASELINE | 79.000000/88/0.897727 | N/A/N/A/N/A | 0 | N/A | N/A |
| decision.term.raw_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 76.000000/88/0.863636 | N/A/N/A/N/A | 0 | N/A | N/A |
| project.article_ir | project_specific_item | N_A_UNSUPPORTED_BASELINE | 1.000000/5/0.200000 | N/A/N/A/N/A | 0 | N/A | N/A |
| project.hitl | project_specific_item | N_A_UNSUPPORTED_BASELINE | 48.000000/49/0.979592 | N/A/N/A/N/A | 0 | N/A | N/A |
| project.repair | project_specific_item | N_A_UNSUPPORTED_BASELINE | 5.000000/5/1.000000 | N/A/N/A/N/A | 0 | N/A | N/A |

## ZH_TO_EN

| metric | unit | status | T5 n/d/score | baseline n/d/score | paired denominator | delta | coverage |
|---|---|---|---|---|---:|---:|---:|
| agent_proxy.page_visual.layout_quality | page | SCORED | 246.500000/52/4.740385 | 245.500000/52/4.721154 | 52 | 0.019231 | 1.000000 |
| layout.fixed_image_iou | fixed_element | SCORED | 7646.160698/12199/0.626786 | 7646.160698/12199/0.626786 | 12199 | 0.000000 | 1.000000 |
| layout.reference_free_alignment | page | SCORED | 0.207820/52/0.003997 | 0.188778/52/0.003630 | 52 | 0.000366 | 1.000000 |
| layout.reference_free_overlap | page | SCORED | 38.799635/52/0.746147 | 37.893298/52/0.728717 | 52 | 0.017430 | 1.000000 |
| ltcr.cross_page | paired_cross_page_occurrence_pair | SCORED | 420.000000/659/0.637329 | 476.000000/659/0.722307 | 659 | -0.084977 | 1.000000 |
| mqm.same_seam.adequacy | paired_chain | SCORED | 79.000000/25/3.160000 | 82.000000/25/3.280000 | 25 | -0.120000 | 1.000000 |
| mqm.same_seam.boundary_break | paired_chain | SCORED | 5.000000/25/0.200000 | 11.000000/25/0.440000 | 25 | -0.240000 | 1.000000 |
| mqm.same_seam.coherence | paired_chain | SCORED | 95.000000/25/3.800000 | 77.000000/25/3.080000 | 25 | 0.720000 | 1.000000 |
| mqm.same_seam.duplication | paired_chain | SCORED | 0.000000/25/0.000000 | 8.000000/25/0.320000 | 25 | -0.320000 | 1.000000 |
| mqm.same_seam.fluency | paired_chain | SCORED | 85.000000/25/3.400000 | 72.000000/25/2.880000 | 25 | 0.520000 | 1.000000 |
| mqm.same_seam.omission | paired_chain | SCORED | 7.000000/25/0.280000 | 0.000000/25/0.000000 | 25 | 0.280000 | 1.000000 |
| mqm.same_seam.penalty | paired_chain | SCORED | 60.000000/25/2.400000 | 67.000000/25/2.680000 | 25 | -0.280000 | 1.000000 |
| text_layer.searchable | page | SCORED | 52.000000/52/1.000000 | 52.000000/52/1.000000 | 52 | 0.000000 | 1.000000 |
| text_layer.selectable | page | SCORED | 52.000000/52/1.000000 | 52.000000/52/1.000000 | 52 | 0.000000 | 1.000000 |
| decision.drop_cap.structural | human_decision_item | N_A_UNSUPPORTED_BASELINE | 2.000000/2/1.000000 | N/A/N/A/N/A | 0 | N/A | N/A |
| decision.drop_cap.visible | human_decision_item | N_A_UNSUPPORTED_BASELINE | 2.000000/2/1.000000 | N/A/N/A/N/A | 0 | N/A | N/A |
| decision.page_kind.structural | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0.000000/52/0.000000 | N/A/N/A/N/A | 0 | N/A | N/A |
| decision.page_kind.visible | human_decision_item | N_A_UNSUPPORTED_BASELINE | 52.000000/52/1.000000 | N/A/N/A/N/A | 0 | N/A | N/A |
| decision.term.final_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 204.000000/259/0.787645 | N/A/N/A/N/A | 0 | N/A | N/A |
| decision.term.loaded | source_occurrence | N_A_UNSUPPORTED_BASELINE | 247.000000/259/0.953668 | N/A/N/A/N/A | 0 | N/A | N/A |
| decision.term.prompt | source_occurrence | N_A_UNSUPPORTED_BASELINE | 223.000000/259/0.861004 | N/A/N/A/N/A | 0 | N/A | N/A |
| decision.term.raw_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 193.000000/259/0.745174 | N/A/N/A/N/A | 0 | N/A | N/A |
| project.article_ir | project_specific_item | N_A_UNSUPPORTED_BASELINE | 0.000000/7/0.000000 | N/A/N/A/N/A | 0 | N/A | N/A |
| project.hitl | project_specific_item | N_A_UNSUPPORTED_BASELINE | 75.000000/88/0.852273 | N/A/N/A/N/A | 0 | N/A | N/A |
| project.repair | project_specific_item | N_A_UNSUPPORTED_BASELINE | 7.000000/7/1.000000 | N/A/N/A/N/A | 0 | N/A | N/A |
