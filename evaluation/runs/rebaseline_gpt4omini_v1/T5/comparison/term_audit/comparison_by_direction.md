# T5 vs baseline by translation direction

Each score is recomputed directly from atomic page, fixed-element, paired-chain, or cross-page-pair units; document means are never averaged.

## EN_TO_ZH

| metric | unit | status | T5 n/d/score | baseline n/d/score | paired denominator | delta | coverage |
|---|---|---|---|---|---:|---:|---:|
| agent_proxy.page_visual.layout_quality | page | N_A_EXCLUDED_BY_PLAN | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0.000000 |
| layout.fixed_image_iou | fixed_element | SCORED | 112.999997/154/0.733766 | 148.994974/154/0.967500 | 154 | -0.233734 | 1.000000 |
| layout.reference_free_alignment | page | SCORED | 0.104754/32/0.003274 | 0.113219/32/0.003538 | 32 | -0.000265 | 1.000000 |
| layout.reference_free_overlap | page | SCORED | 8.497741/33/0.257507 | 11.137948/33/0.337514 | 33 | -0.080006 | 1.000000 |
| ltcr.cross_page | paired_cross_page_occurrence_pair | SCORED | 43.000000/43/1.000000 | 40.000000/43/0.930233 | 43 | 0.069767 | 1.000000 |
| mqm.same_seam.adequacy | paired_chain | SCORED | 74.000000/20/3.700000 | 63.000000/20/3.150000 | 20 | 0.550000 | 1.000000 |
| mqm.same_seam.boundary_break | paired_chain | SCORED | 0.000000/20/0.000000 | 6.000000/20/0.300000 | 20 | -0.300000 | 1.000000 |
| mqm.same_seam.coherence | paired_chain | SCORED | 80.000000/20/4.000000 | 66.000000/20/3.300000 | 20 | 0.700000 | 1.000000 |
| mqm.same_seam.duplication | paired_chain | SCORED | 0.000000/20/0.000000 | 0.000000/20/0.000000 | 20 | 0.000000 | 1.000000 |
| mqm.same_seam.fluency | paired_chain | SCORED | 68.000000/20/3.400000 | 56.000000/20/2.800000 | 20 | 0.600000 | 1.000000 |
| mqm.same_seam.omission | paired_chain | SCORED | 0.000000/20/0.000000 | 3.000000/20/0.150000 | 20 | -0.150000 | 1.000000 |
| mqm.same_seam.penalty | paired_chain | SCORED | 18.000000/20/0.900000 | 61.000000/20/3.050000 | 20 | -2.150000 | 1.000000 |
| text_layer.searchable | page | SCORED | 32.000000/33/0.969697 | 32.000000/33/0.969697 | 33 | 0.000000 | 1.000000 |
| text_layer.selectable | page | SCORED | 32.000000/32/1.000000 | 32.000000/32/1.000000 | 32 | 0.000000 | 1.000000 |
| decision.drop_cap.structural | human_decision_item | N_A_UNSUPPORTED_BASELINE | 4.000000/4/1.000000 | N/A/N/A/N/A | 0 | N/A | N/A |
| decision.drop_cap.visible | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0.000000/4/0.000000 | N/A/N/A/N/A | 0 | N/A | N/A |
| decision.page_kind.structural | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0.000000/3/0.000000 | N/A/N/A/N/A | 0 | N/A | N/A |
| decision.page_kind.visible | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0.000000/3/0.000000 | N/A/N/A/N/A | 0 | N/A | N/A |
| decision.term.final_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 76.000000/88/0.863636 | N/A/N/A/N/A | 0 | N/A | N/A |
| decision.term.loaded | source_occurrence | N_A_UNSUPPORTED_BASELINE | 88.000000/88/1.000000 | N/A/N/A/N/A | 0 | N/A | N/A |
| decision.term.prompt | source_occurrence | N_A_UNSUPPORTED_BASELINE | 79.000000/88/0.897727 | N/A/N/A/N/A | 0 | N/A | N/A |
| decision.term.raw_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 76.000000/88/0.863636 | N/A/N/A/N/A | 0 | N/A | N/A |
| project.article_ir | project_specific_item | N_A_UNSUPPORTED_BASELINE | 1.000000/5/0.200000 | N/A/N/A/N/A | 0 | N/A | N/A |
| project.hitl | project_specific_item | N_A_UNSUPPORTED_BASELINE | 48.000000/49/0.979592 | N/A/N/A/N/A | 0 | N/A | N/A |
| project.repair | project_specific_item | N_A_UNSUPPORTED_BASELINE | 5.000000/5/1.000000 | N/A/N/A/N/A | 0 | N/A | N/A |

## ZH_TO_EN

| metric | unit | status | T5 n/d/score | baseline n/d/score | paired denominator | delta | coverage |
|---|---|---|---|---|---:|---:|---:|
| agent_proxy.page_visual.layout_quality | page | N_A_EXCLUDED_BY_PLAN | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0.000000 |
| layout.fixed_image_iou | fixed_element | SCORED | 7646.160698/12199/0.626786 | 7646.160698/12199/0.626786 | 12199 | 0.000000 | 1.000000 |
| layout.reference_free_alignment | page | SCORED | 0.207820/52/0.003997 | 0.203430/52/0.003912 | 52 | 0.000084 | 1.000000 |
| layout.reference_free_overlap | page | SCORED | 38.799635/52/0.746147 | 37.988554/52/0.730549 | 52 | 0.015598 | 1.000000 |
| ltcr.cross_page | paired_cross_page_occurrence_pair | SCORED | 366.000000/576/0.635417 | 455.000000/576/0.789931 | 576 | -0.154514 | 1.000000 |
| mqm.same_seam.adequacy | paired_chain | SCORED | 81.000000/26/3.115385 | 78.000000/26/3.000000 | 26 | 0.115385 | 1.000000 |
| mqm.same_seam.boundary_break | paired_chain | SCORED | 5.000000/26/0.192308 | 10.000000/26/0.384615 | 26 | -0.192308 | 1.000000 |
| mqm.same_seam.coherence | paired_chain | SCORED | 99.000000/26/3.807692 | 80.000000/26/3.076923 | 26 | 0.730769 | 1.000000 |
| mqm.same_seam.duplication | paired_chain | SCORED | 0.000000/26/0.000000 | 6.000000/26/0.230769 | 26 | -0.230769 | 1.000000 |
| mqm.same_seam.fluency | paired_chain | SCORED | 88.000000/26/3.384615 | 74.000000/26/2.846154 | 26 | 0.538462 | 1.000000 |
| mqm.same_seam.omission | paired_chain | SCORED | 8.000000/26/0.307692 | 3.000000/26/0.115385 | 26 | 0.192308 | 1.000000 |
| mqm.same_seam.penalty | paired_chain | SCORED | 66.000000/26/2.538462 | 101.000000/26/3.884615 | 26 | -1.346154 | 1.000000 |
| text_layer.searchable | page | SCORED | 52.000000/52/1.000000 | 52.000000/52/1.000000 | 52 | 0.000000 | 1.000000 |
| text_layer.selectable | page | SCORED | 52.000000/52/1.000000 | 52.000000/52/1.000000 | 52 | 0.000000 | 1.000000 |
| decision.drop_cap.structural | human_decision_item | N_A_UNSUPPORTED_BASELINE | 2.000000/2/1.000000 | N/A/N/A/N/A | 0 | N/A | N/A |
| decision.drop_cap.visible | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0.000000/2/0.000000 | N/A/N/A/N/A | 0 | N/A | N/A |
| decision.page_kind.structural | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0.000000/52/0.000000 | N/A/N/A/N/A | 0 | N/A | N/A |
| decision.page_kind.visible | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0.000000/52/0.000000 | N/A/N/A/N/A | 0 | N/A | N/A |
| decision.term.final_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 189.000000/259/0.729730 | N/A/N/A/N/A | 0 | N/A | N/A |
| decision.term.loaded | source_occurrence | N_A_UNSUPPORTED_BASELINE | 247.000000/259/0.953668 | N/A/N/A/N/A | 0 | N/A | N/A |
| decision.term.prompt | source_occurrence | N_A_UNSUPPORTED_BASELINE | 223.000000/259/0.861004 | N/A/N/A/N/A | 0 | N/A | N/A |
| decision.term.raw_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 193.000000/259/0.745174 | N/A/N/A/N/A | 0 | N/A | N/A |
| project.article_ir | project_specific_item | N_A_UNSUPPORTED_BASELINE | 0.000000/7/0.000000 | N/A/N/A/N/A | 0 | N/A | N/A |
| project.hitl | project_specific_item | N_A_UNSUPPORTED_BASELINE | 75.000000/88/0.852273 | N/A/N/A/N/A | 0 | N/A | N/A |
| project.repair | project_specific_item | N_A_UNSUPPORTED_BASELINE | 7.000000/7/1.000000 | N/A/N/A/N/A | 0 | N/A | N/A |
