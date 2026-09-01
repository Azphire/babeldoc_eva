# T5 vs baseline by document

Scores use paired atomic items. Unsupported project-only metrics retain a typed N/A and do not receive a synthetic delta.

## ABB-zh

| metric | unit | status | T5 n/d/score | baseline n/d/score | paired | delta | W/T/L | coverage |
|---|---|---|---|---|---:|---:|---:|---:|
| agent_proxy.page_visual.layout_quality | page | SCORED | 40.000000/9/4.444444 | 39.000000/9/4.333333 | 9 | 0.111111 | 2/5/2 | 1.000000 |
| layout.fixed_image_iou | fixed_element | SCORED | 15.000000/17/0.882353 | 15.000000/17/0.882353 | 17 | 0.000000 | 0/17/0 | 1.000000 |
| layout.reference_free_alignment | page | SCORED | 0.035648/9/0.003961 | 0.040551/9/0.004506 | 9 | -0.000545 | 6/0/3 | 1.000000 |
| layout.reference_free_overlap | page | SCORED | 1.993281/9/0.221476 | 2.080982/9/0.231220 | 9 | -0.009745 | 4/3/2 | 1.000000 |
| ltcr.cross_page | paired_cross_page_occurrence_pair | SCORED | 26.000000/26/1.000000 | 20.000000/26/0.769231 | 26 | 0.230769 | 6/20/0 | 1.000000 |
| mqm.same_seam.adequacy | paired_chain | SCORED | 5.000000/2/2.500000 | 6.000000/2/3.000000 | 2 | -0.500000 | 1/0/1 | 1.000000 |
| mqm.same_seam.boundary_break | paired_chain | SCORED | 1.000000/2/0.500000 | 1.000000/2/0.500000 | 2 | 0.000000 | 1/0/1 | 1.000000 |
| mqm.same_seam.coherence | paired_chain | SCORED | 7.000000/2/3.500000 | 6.000000/2/3.000000 | 2 | 0.500000 | 1/0/1 | 1.000000 |
| mqm.same_seam.duplication | paired_chain | SCORED | 0.000000/2/0.000000 | 0.000000/2/0.000000 | 2 | 0.000000 | 0/2/0 | 1.000000 |
| mqm.same_seam.fluency | paired_chain | SCORED | 6.000000/2/3.000000 | 7.000000/2/3.500000 | 2 | -0.500000 | 0/1/1 | 1.000000 |
| mqm.same_seam.omission | paired_chain | SCORED | 0.000000/2/0.000000 | 0.000000/2/0.000000 | 2 | 0.000000 | 0/2/0 | 1.000000 |
| mqm.same_seam.penalty | paired_chain | SCORED | 7.000000/2/3.500000 | 7.000000/2/3.500000 | 2 | 0.000000 | 1/0/1 | 1.000000 |
| text_layer.searchable | page | SCORED | 9.000000/9/1.000000 | 9.000000/9/1.000000 | 9 | 0.000000 | 0/9/0 | 1.000000 |
| text_layer.selectable | page | SCORED | 9.000000/9/1.000000 | 9.000000/9/1.000000 | 9 | 0.000000 | 0/9/0 | 1.000000 |
| project.article_ir | project_specific_item | N_A_UNSUPPORTED_BASELINE | 0.000000/1/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project.repair | project_specific_item | N_A_UNSUPPORTED_BASELINE | 1.000000/1/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project.hitl | project_specific_item | N_A_UNSUPPORTED_BASELINE | 1.000000/1/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.loaded | source_occurrence | N_A_UNSUPPORTED_BASELINE | 10/10/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.prompt | source_occurrence | N_A_UNSUPPORTED_BASELINE | 8/10/0.800000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.raw_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 8/10/0.800000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.final_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 10/10/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.structural | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0/9/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.visible | human_decision_item | N_A_UNSUPPORTED_BASELINE | 9/9/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.structural | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.visible | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |

## AramcoWorld-en-v2

| metric | unit | status | T5 n/d/score | baseline n/d/score | paired | delta | W/T/L | coverage |
|---|---|---|---|---|---:|---:|---:|---:|
| agent_proxy.page_visual.layout_quality | page | SCORED | 43.500000/9/4.833333 | 43.000000/9/4.777778 | 9 | 0.055556 | 1/8/0 | 1.000000 |
| layout.fixed_image_iou | fixed_element | SCORED | 38.000000/77/0.493506 | 73.994977/77/0.960974 | 77 | -0.467467 | 0/41/36 | 1.000000 |
| layout.reference_free_alignment | page | SCORED | 0.012701/9/0.001411 | 0.011759/9/0.001307 | 9 | 0.000105 | 4/0/5 | 1.000000 |
| layout.reference_free_overlap | page | SCORED | 2.371536/9/0.263504 | 4.083979/9/0.453775 | 9 | -0.190271 | 4/0/5 | 1.000000 |
| ltcr.cross_page | paired_cross_page_occurrence_pair | SCORED | 4.000000/4/1.000000 | 1.000000/4/0.250000 | 4 | 0.750000 | 3/1/0 | 1.000000 |
| mqm.same_seam.adequacy | paired_chain | SCORED | 15.000000/4/3.750000 | 12.000000/4/3.000000 | 4 | 0.750000 | 2/2/0 | 1.000000 |
| mqm.same_seam.boundary_break | paired_chain | SCORED | 0.000000/4/0.000000 | 1.000000/4/0.250000 | 4 | -0.250000 | 1/3/0 | 1.000000 |
| mqm.same_seam.coherence | paired_chain | SCORED | 16.000000/4/4.000000 | 14.000000/4/3.500000 | 4 | 0.500000 | 1/3/0 | 1.000000 |
| mqm.same_seam.duplication | paired_chain | SCORED | 0.000000/4/0.000000 | 0.000000/4/0.000000 | 4 | 0.000000 | 0/4/0 | 1.000000 |
| mqm.same_seam.fluency | paired_chain | SCORED | 14.000000/4/3.500000 | 13.000000/4/3.250000 | 4 | 0.250000 | 1/2/1 | 1.000000 |
| mqm.same_seam.omission | paired_chain | SCORED | 0.000000/4/0.000000 | 1.000000/4/0.250000 | 4 | -0.250000 | 1/3/0 | 1.000000 |
| mqm.same_seam.penalty | paired_chain | SCORED | 3.000000/4/0.750000 | 8.000000/4/2.000000 | 4 | -1.250000 | 2/1/1 | 1.000000 |
| text_layer.searchable | page | SCORED | 9.000000/9/1.000000 | 9.000000/9/1.000000 | 9 | 0.000000 | 0/9/0 | 1.000000 |
| text_layer.selectable | page | SCORED | 9.000000/9/1.000000 | 9.000000/9/1.000000 | 9 | 0.000000 | 0/9/0 | 1.000000 |
| project.article_ir | project_specific_item | N_A_UNSUPPORTED_BASELINE | 0.000000/1/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project.repair | project_specific_item | N_A_UNSUPPORTED_BASELINE | 1.000000/1/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project.hitl | project_specific_item | N_A_UNSUPPORTED_BASELINE | 10.000000/10/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.loaded | source_occurrence | N_A_UNSUPPORTED_BASELINE | 20/20/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.prompt | source_occurrence | N_A_UNSUPPORTED_BASELINE | 20/20/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.raw_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 20/20/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.final_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 18/20/0.900000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.structural | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.visible | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.structural | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.visible | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |

## CERNCourier-en

| metric | unit | status | T5 n/d/score | baseline n/d/score | paired | delta | W/T/L | coverage |
|---|---|---|---|---|---:|---:|---:|---:|
| agent_proxy.page_visual.layout_quality | page | SCORED | 18.500000/4/4.625000 | 19.000000/4/4.750000 | 4 | -0.125000 | 0/3/1 | 1.000000 |
| layout.fixed_image_iou | fixed_element | SCORED | 38.000000/40/0.950000 | 38.000000/40/0.950000 | 40 | 0.000000 | 0/40/0 | 1.000000 |
| layout.reference_free_alignment | page | SCORED | 0.003178/4/0.000794 | 0.004643/4/0.001161 | 4 | -0.000366 | 3/0/1 | 1.000000 |
| layout.reference_free_overlap | page | SCORED | 1.581290/4/0.395323 | 1.702173/4/0.425543 | 4 | -0.030221 | 3/0/1 | 1.000000 |
| ltcr.cross_page | paired_cross_page_occurrence_pair | SCORED | 3.000000/4/0.750000 | 3.000000/4/0.750000 | 4 | 0.000000 | 0/4/0 | 1.000000 |
| mqm.same_seam.adequacy | paired_chain | N_A_NO_CHAIN | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0/0/0 | 0.000000 |
| mqm.same_seam.boundary_break | paired_chain | N_A_NO_CHAIN | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0/0/0 | 0.000000 |
| mqm.same_seam.coherence | paired_chain | N_A_NO_CHAIN | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0/0/0 | 0.000000 |
| mqm.same_seam.duplication | paired_chain | N_A_NO_CHAIN | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0/0/0 | 0.000000 |
| mqm.same_seam.fluency | paired_chain | N_A_NO_CHAIN | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0/0/0 | 0.000000 |
| mqm.same_seam.omission | paired_chain | N_A_NO_CHAIN | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0/0/0 | 0.000000 |
| mqm.same_seam.penalty | paired_chain | N_A_NO_CHAIN | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0/0/0 | 0.000000 |
| text_layer.searchable | page | SCORED | 4.000000/4/1.000000 | 4.000000/4/1.000000 | 4 | 0.000000 | 0/4/0 | 1.000000 |
| text_layer.selectable | page | SCORED | 4.000000/4/1.000000 | 4.000000/4/1.000000 | 4 | 0.000000 | 0/4/0 | 1.000000 |
| project.article_ir | project_specific_item | N_A_UNSUPPORTED_BASELINE | 0.000000/1/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project.repair | project_specific_item | N_A_UNSUPPORTED_BASELINE | 1.000000/1/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project.hitl | project_specific_item | N_A_UNSUPPORTED_BASELINE | 14.000000/14/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.loaded | source_occurrence | N_A_UNSUPPORTED_BASELINE | 27/27/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.prompt | source_occurrence | N_A_UNSUPPORTED_BASELINE | 21/27/0.777778 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.raw_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 18/27/0.666667 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.final_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 20/27/0.740741 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.structural | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0/1/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.visible | human_decision_item | N_A_UNSUPPORTED_BASELINE | 1/1/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.structural | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.visible | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |

## Courier-en

| metric | unit | status | T5 n/d/score | baseline n/d/score | paired | delta | W/T/L | coverage |
|---|---|---|---|---|---:|---:|---:|---:|
| agent_proxy.page_visual.layout_quality | page | SCORED | 37.000000/8/4.625000 | 37.000000/8/4.625000 | 8 | 0.000000 | 1/6/1 | 1.000000 |
| layout.fixed_image_iou | fixed_element | SCORED | 5.000000/5/1.000000 | 5.000000/5/1.000000 | 5 | 0.000000 | 0/5/0 | 1.000000 |
| layout.reference_free_alignment | page | SCORED | 0.049094/8/0.006137 | 0.055959/8/0.006995 | 8 | -0.000858 | 6/0/2 | 1.000000 |
| layout.reference_free_overlap | page | SCORED | 0.661840/8/0.082730 | 0.745697/8/0.093212 | 8 | -0.010482 | 3/2/3 | 1.000000 |
| ltcr.cross_page | paired_cross_page_occurrence_pair | SCORED | 9.000000/10/0.900000 | 10.000000/10/1.000000 | 10 | -0.100000 | 0/9/1 | 1.000000 |
| mqm.same_seam.adequacy | paired_chain | SCORED | 49.000000/13/3.769231 | 38.000000/13/2.923077 | 13 | 0.846154 | 8/5/0 | 1.000000 |
| mqm.same_seam.boundary_break | paired_chain | SCORED | 0.000000/13/0.000000 | 5.000000/13/0.384615 | 13 | -0.384615 | 5/8/0 | 1.000000 |
| mqm.same_seam.coherence | paired_chain | SCORED | 52.000000/13/4.000000 | 43.000000/13/3.307692 | 13 | 0.692308 | 6/7/0 | 1.000000 |
| mqm.same_seam.duplication | paired_chain | SCORED | 0.000000/13/0.000000 | 0.000000/13/0.000000 | 13 | 0.000000 | 0/13/0 | 1.000000 |
| mqm.same_seam.fluency | paired_chain | SCORED | 44.000000/13/3.384615 | 37.000000/13/2.846154 | 13 | 0.538462 | 6/7/0 | 1.000000 |
| mqm.same_seam.omission | paired_chain | SCORED | 0.000000/13/0.000000 | 2.000000/13/0.153846 | 13 | -0.153846 | 2/11/0 | 1.000000 |
| mqm.same_seam.penalty | paired_chain | SCORED | 12.000000/13/0.923077 | 41.000000/13/3.153846 | 13 | -2.230769 | 9/3/1 | 1.000000 |
| text_layer.searchable | page | SCORED | 8.000000/8/1.000000 | 8.000000/8/1.000000 | 8 | 0.000000 | 0/8/0 | 1.000000 |
| text_layer.selectable | page | SCORED | 8.000000/8/1.000000 | 8.000000/8/1.000000 | 8 | 0.000000 | 0/8/0 | 1.000000 |
| project.article_ir | project_specific_item | N_A_UNSUPPORTED_BASELINE | 0.000000/1/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project.repair | project_specific_item | N_A_UNSUPPORTED_BASELINE | 1.000000/1/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project.hitl | project_specific_item | N_A_UNSUPPORTED_BASELINE | 13.000000/14/0.928571 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.loaded | source_occurrence | N_A_UNSUPPORTED_BASELINE | 20/20/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.prompt | source_occurrence | N_A_UNSUPPORTED_BASELINE | 19/20/0.950000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.raw_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 19/20/0.950000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.final_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 18/20/0.900000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.structural | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0/1/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.visible | human_decision_item | N_A_UNSUPPORTED_BASELINE | 1/1/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.structural | human_decision_item | N_A_UNSUPPORTED_BASELINE | 3/3/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.visible | human_decision_item | N_A_UNSUPPORTED_BASELINE | 3/3/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |

## Courier-zh

| metric | unit | status | T5 n/d/score | baseline n/d/score | paired | delta | W/T/L | coverage |
|---|---|---|---|---|---:|---:|---:|---:|
| agent_proxy.page_visual.layout_quality | page | SCORED | 39.000000/8/4.875000 | 39.000000/8/4.875000 | 8 | 0.000000 | 1/6/1 | 1.000000 |
| layout.fixed_image_iou | fixed_element | SCORED | 5.000000/5/1.000000 | 5.000000/5/1.000000 | 5 | 0.000000 | 0/5/0 | 1.000000 |
| layout.reference_free_alignment | page | SCORED | 0.046043/8/0.005755 | 0.035348/8/0.004419 | 8 | 0.001337 | 1/0/7 | 1.000000 |
| layout.reference_free_overlap | page | SCORED | 1.247999/8/0.156000 | 1.143005/8/0.142876 | 8 | 0.013124 | 4/0/4 | 1.000000 |
| ltcr.cross_page | paired_cross_page_occurrence_pair | N_A_NO_PAIRED_ITEM | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0/0/0 | 0.000000 |
| mqm.same_seam.adequacy | paired_chain | SCORED | 39.000000/12/3.250000 | 37.000000/12/3.083333 | 12 | 0.166667 | 3/8/1 | 1.000000 |
| mqm.same_seam.boundary_break | paired_chain | SCORED | 2.000000/12/0.166667 | 7.000000/12/0.583333 | 12 | -0.416667 | 7/3/2 | 1.000000 |
| mqm.same_seam.coherence | paired_chain | SCORED | 46.000000/12/3.833333 | 34.000000/12/2.833333 | 12 | 1.000000 | 8/2/2 | 1.000000 |
| mqm.same_seam.duplication | paired_chain | SCORED | 0.000000/12/0.000000 | 5.000000/12/0.416667 | 12 | -0.416667 | 5/7/0 | 1.000000 |
| mqm.same_seam.fluency | paired_chain | SCORED | 42.000000/12/3.500000 | 30.000000/12/2.500000 | 12 | 1.000000 | 9/2/1 | 1.000000 |
| mqm.same_seam.omission | paired_chain | SCORED | 5.000000/12/0.416667 | 0.000000/12/0.000000 | 12 | 0.416667 | 0/7/5 | 1.000000 |
| mqm.same_seam.penalty | paired_chain | SCORED | 31.000000/12/2.583333 | 43.000000/12/3.583333 | 12 | -1.000000 | 7/1/4 | 1.000000 |
| text_layer.searchable | page | SCORED | 8.000000/8/1.000000 | 8.000000/8/1.000000 | 8 | 0.000000 | 0/8/0 | 1.000000 |
| text_layer.selectable | page | SCORED | 8.000000/8/1.000000 | 8.000000/8/1.000000 | 8 | 0.000000 | 0/8/0 | 1.000000 |
| project.article_ir | project_specific_item | N_A_UNSUPPORTED_BASELINE | 0.000000/1/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project.repair | project_specific_item | N_A_UNSUPPORTED_BASELINE | 1.000000/1/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project.hitl | project_specific_item | N_A_UNSUPPORTED_BASELINE | N/A/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.loaded | source_occurrence | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.prompt | source_occurrence | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.raw_strict | source_occurrence | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.final_strict | source_occurrence | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.structural | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0/8/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.visible | human_decision_item | N_A_UNSUPPORTED_BASELINE | 8/8/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.structural | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.visible | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |

## FD-en-v2

| metric | unit | status | T5 n/d/score | baseline n/d/score | paired | delta | W/T/L | coverage |
|---|---|---|---|---|---:|---:|---:|---:|
| agent_proxy.page_visual.layout_quality | page | SCORED | 43.000000/9/4.777778 | 43.500000/9/4.833333 | 9 | -0.055556 | 0/8/1 | 1.000000 |
| layout.fixed_image_iou | fixed_element | SCORED | 27.000000/27/1.000000 | 27.000000/27/1.000000 | 27 | 0.000000 | 0/27/0 | 1.000000 |
| layout.reference_free_alignment | page | SCORED | 0.038577/9/0.004286 | 0.051362/9/0.005707 | 9 | -0.001421 | 5/0/4 | 1.000000 |
| layout.reference_free_overlap | page | SCORED | 3.209491/9/0.356610 | 3.063048/9/0.340339 | 9 | 0.016271 | 2/3/4 | 1.000000 |
| ltcr.cross_page | paired_cross_page_occurrence_pair | SCORED | 38.000000/38/1.000000 | 38.000000/38/1.000000 | 38 | 0.000000 | 0/38/0 | 1.000000 |
| mqm.same_seam.adequacy | paired_chain | SCORED | 10.000000/3/3.333333 | 11.000000/3/3.666667 | 3 | -0.333333 | 0/2/1 | 1.000000 |
| mqm.same_seam.boundary_break | paired_chain | SCORED | 0.000000/3/0.000000 | 0.000000/3/0.000000 | 3 | 0.000000 | 0/3/0 | 1.000000 |
| mqm.same_seam.coherence | paired_chain | SCORED | 12.000000/3/4.000000 | 12.000000/3/4.000000 | 3 | 0.000000 | 0/3/0 | 1.000000 |
| mqm.same_seam.duplication | paired_chain | SCORED | 0.000000/3/0.000000 | 0.000000/3/0.000000 | 3 | 0.000000 | 0/3/0 | 1.000000 |
| mqm.same_seam.fluency | paired_chain | SCORED | 10.000000/3/3.333333 | 10.000000/3/3.333333 | 3 | 0.000000 | 0/3/0 | 1.000000 |
| mqm.same_seam.omission | paired_chain | SCORED | 0.000000/3/0.000000 | 0.000000/3/0.000000 | 3 | 0.000000 | 0/3/0 | 1.000000 |
| mqm.same_seam.penalty | paired_chain | SCORED | 3.000000/3/1.000000 | 2.000000/3/0.666667 | 3 | 0.333333 | 0/2/1 | 1.000000 |
| text_layer.searchable | page | SCORED | 9.000000/9/1.000000 | 9.000000/9/1.000000 | 9 | 0.000000 | 0/9/0 | 1.000000 |
| text_layer.selectable | page | SCORED | 9.000000/9/1.000000 | 9.000000/9/1.000000 | 9 | 0.000000 | 0/9/0 | 1.000000 |
| project.article_ir | project_specific_item | N_A_UNSUPPORTED_BASELINE | 0.000000/1/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project.repair | project_specific_item | N_A_UNSUPPORTED_BASELINE | 1.000000/1/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project.hitl | project_specific_item | N_A_UNSUPPORTED_BASELINE | 5.000000/5/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.loaded | source_occurrence | N_A_UNSUPPORTED_BASELINE | 14/14/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.prompt | source_occurrence | N_A_UNSUPPORTED_BASELINE | 13/14/0.928571 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.raw_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 13/14/0.928571 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.final_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 14/14/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.structural | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0/1/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.visible | human_decision_item | N_A_UNSUPPORTED_BASELINE | 1/1/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.structural | human_decision_item | N_A_UNSUPPORTED_BASELINE | 1/1/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.visible | human_decision_item | N_A_UNSUPPORTED_BASELINE | 1/1/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |

## HuaweiTech-zh

| metric | unit | status | T5 n/d/score | baseline n/d/score | paired | delta | W/T/L | coverage |
|---|---|---|---|---|---:|---:|---:|---:|
| agent_proxy.page_visual.layout_quality | page | SCORED | 26.500000/6/4.416667 | 26.000000/6/4.333333 | 6 | 0.083333 | 1/5/0 | 1.000000 |
| layout.fixed_image_iou | fixed_element | SCORED | 12.000000/13/0.923077 | 12.000000/13/0.923077 | 13 | 0.000000 | 0/13/0 | 1.000000 |
| layout.reference_free_alignment | page | SCORED | 0.038966/6/0.006494 | 0.039438/6/0.006573 | 6 | -0.000079 | 3/0/3 | 1.000000 |
| layout.reference_free_overlap | page | SCORED | 2.687498/6/0.447916 | 2.646913/6/0.441152 | 6 | 0.006764 | 3/0/3 | 1.000000 |
| ltcr.cross_page | paired_cross_page_occurrence_pair | SCORED | 30.000000/41/0.731707 | 30.000000/41/0.731707 | 41 | 0.000000 | 0/41/0 | 1.000000 |
| mqm.same_seam.adequacy | paired_chain | N_A_NO_CHAIN | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0/0/0 | 0.000000 |
| mqm.same_seam.boundary_break | paired_chain | N_A_NO_CHAIN | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0/0/0 | 0.000000 |
| mqm.same_seam.coherence | paired_chain | N_A_NO_CHAIN | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0/0/0 | 0.000000 |
| mqm.same_seam.duplication | paired_chain | N_A_NO_CHAIN | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0/0/0 | 0.000000 |
| mqm.same_seam.fluency | paired_chain | N_A_NO_CHAIN | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0/0/0 | 0.000000 |
| mqm.same_seam.omission | paired_chain | N_A_NO_CHAIN | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0/0/0 | 0.000000 |
| mqm.same_seam.penalty | paired_chain | N_A_NO_CHAIN | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0/0/0 | 0.000000 |
| text_layer.searchable | page | SCORED | 6.000000/6/1.000000 | 6.000000/6/1.000000 | 6 | 0.000000 | 0/6/0 | 1.000000 |
| text_layer.selectable | page | SCORED | 6.000000/6/1.000000 | 6.000000/6/1.000000 | 6 | 0.000000 | 0/6/0 | 1.000000 |
| project.article_ir | project_specific_item | N_A_UNSUPPORTED_BASELINE | 0.000000/1/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project.repair | project_specific_item | N_A_UNSUPPORTED_BASELINE | 1.000000/1/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project.hitl | project_specific_item | N_A_UNSUPPORTED_BASELINE | 9.000000/9/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.loaded | source_occurrence | N_A_UNSUPPORTED_BASELINE | 39/39/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.prompt | source_occurrence | N_A_UNSUPPORTED_BASELINE | 34/39/0.871795 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.raw_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 33/39/0.846154 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.final_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 33/39/0.846154 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.structural | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0/6/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.visible | human_decision_item | N_A_UNSUPPORTED_BASELINE | 6/6/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.structural | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.visible | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |

## ITU-zh

| metric | unit | status | T5 n/d/score | baseline n/d/score | paired | delta | W/T/L | coverage |
|---|---|---|---|---|---:|---:|---:|---:|
| agent_proxy.page_visual.layout_quality | page | SCORED | 39.000000/8/4.875000 | 39.000000/8/4.875000 | 8 | 0.000000 | 1/6/1 | 1.000000 |
| layout.fixed_image_iou | fixed_element | SCORED | 17.000000/17/1.000000 | 17.000000/17/1.000000 | 17 | 0.000000 | 0/17/0 | 1.000000 |
| layout.reference_free_alignment | page | SCORED | 0.037204/8/0.004651 | 0.041018/8/0.005127 | 8 | -0.000477 | 6/0/2 | 1.000000 |
| layout.reference_free_overlap | page | SCORED | 2.283686/8/0.285461 | 2.281424/8/0.285178 | 8 | 0.000283 | 4/1/3 | 1.000000 |
| ltcr.cross_page | paired_cross_page_occurrence_pair | SCORED | 129.000000/146/0.883562 | 142.000000/146/0.972603 | 146 | -0.089041 | 4/125/17 | 1.000000 |
| mqm.same_seam.adequacy | paired_chain | SCORED | 3.000000/1/3.000000 | 4.000000/1/4.000000 | 1 | -1.000000 | 0/0/1 | 1.000000 |
| mqm.same_seam.boundary_break | paired_chain | SCORED | 0.000000/1/0.000000 | 0.000000/1/0.000000 | 1 | 0.000000 | 0/1/0 | 1.000000 |
| mqm.same_seam.coherence | paired_chain | SCORED | 4.000000/1/4.000000 | 4.000000/1/4.000000 | 1 | 0.000000 | 0/1/0 | 1.000000 |
| mqm.same_seam.duplication | paired_chain | SCORED | 0.000000/1/0.000000 | 0.000000/1/0.000000 | 1 | 0.000000 | 0/1/0 | 1.000000 |
| mqm.same_seam.fluency | paired_chain | SCORED | 3.000000/1/3.000000 | 4.000000/1/4.000000 | 1 | -1.000000 | 0/0/1 | 1.000000 |
| mqm.same_seam.omission | paired_chain | SCORED | 0.000000/1/0.000000 | 0.000000/1/0.000000 | 1 | 0.000000 | 0/1/0 | 1.000000 |
| mqm.same_seam.penalty | paired_chain | SCORED | 2.000000/1/2.000000 | 0.000000/1/0.000000 | 1 | 2.000000 | 0/0/1 | 1.000000 |
| text_layer.searchable | page | SCORED | 8.000000/8/1.000000 | 8.000000/8/1.000000 | 8 | 0.000000 | 0/8/0 | 1.000000 |
| text_layer.selectable | page | SCORED | 8.000000/8/1.000000 | 8.000000/8/1.000000 | 8 | 0.000000 | 0/8/0 | 1.000000 |
| project.article_ir | project_specific_item | N_A_UNSUPPORTED_BASELINE | 0.000000/1/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project.repair | project_specific_item | N_A_UNSUPPORTED_BASELINE | 1.000000/1/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project.hitl | project_specific_item | N_A_UNSUPPORTED_BASELINE | 9.000000/11/0.818182 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.loaded | source_occurrence | N_A_UNSUPPORTED_BASELINE | 44/51/0.862745 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.prompt | source_occurrence | N_A_UNSUPPORTED_BASELINE | 37/51/0.725490 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.raw_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 35/51/0.686275 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.final_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 38/51/0.745098 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.structural | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0/8/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.visible | human_decision_item | N_A_UNSUPPORTED_BASELINE | 8/8/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.structural | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.visible | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |

## Vogue-en

| metric | unit | status | T5 n/d/score | baseline n/d/score | paired | delta | W/T/L | coverage |
|---|---|---|---|---|---:|---:|---:|---:|
| agent_proxy.page_visual.layout_quality | page | SCORED | 14.000000/3/4.666667 | 14.000000/3/4.666667 | 3 | 0.000000 | 0/3/0 | 1.000000 |
| layout.fixed_image_iou | fixed_element | SCORED | 4.999997/5/0.999999 | 4.999997/5/0.999999 | 5 | 0.000000 | 0/5/0 | 1.000000 |
| layout.reference_free_alignment | page | SCORED | 0.001204/2/0.000602 | 0.001767/2/0.000884 | 2 | -0.000281 | 1/1/0 | 1.000000 |
| layout.reference_free_overlap | page | SCORED | 0.673584/3/0.224528 | 0.324421/3/0.108140 | 3 | 0.116388 | 0/2/1 | 1.000000 |
| ltcr.cross_page | paired_cross_page_occurrence_pair | N_A_NO_PAIRED_ITEM | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0/0/0 | 0.000000 |
| mqm.same_seam.adequacy | paired_chain | N_A_NO_CHAIN | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0/0/0 | 0.000000 |
| mqm.same_seam.boundary_break | paired_chain | N_A_NO_CHAIN | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0/0/0 | 0.000000 |
| mqm.same_seam.coherence | paired_chain | N_A_NO_CHAIN | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0/0/0 | 0.000000 |
| mqm.same_seam.duplication | paired_chain | N_A_NO_CHAIN | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0/0/0 | 0.000000 |
| mqm.same_seam.fluency | paired_chain | N_A_NO_CHAIN | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0/0/0 | 0.000000 |
| mqm.same_seam.omission | paired_chain | N_A_NO_CHAIN | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0/0/0 | 0.000000 |
| mqm.same_seam.penalty | paired_chain | N_A_NO_CHAIN | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0/0/0 | 0.000000 |
| text_layer.searchable | page | SCORED | 2.000000/3/0.666667 | 2.000000/3/0.666667 | 3 | 0.000000 | 0/3/0 | 1.000000 |
| text_layer.selectable | page | SCORED | 2.000000/2/1.000000 | 2.000000/2/1.000000 | 2 | 0.000000 | 0/2/0 | 1.000000 |
| project.article_ir | project_specific_item | N_A_UNSUPPORTED_BASELINE | 1.000000/1/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project.repair | project_specific_item | N_A_UNSUPPORTED_BASELINE | 1.000000/1/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project.hitl | project_specific_item | N_A_UNSUPPORTED_BASELINE | 6.000000/6/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.loaded | source_occurrence | N_A_UNSUPPORTED_BASELINE | 7/7/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.prompt | source_occurrence | N_A_UNSUPPORTED_BASELINE | 6/7/0.857143 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.raw_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 6/7/0.857143 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.final_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 7/7/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.structural | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.visible | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.structural | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.visible | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |

## WIPO-zh

| metric | unit | status | T5 n/d/score | baseline n/d/score | paired | delta | W/T/L | coverage |
|---|---|---|---|---|---:|---:|---:|---:|
| agent_proxy.page_visual.layout_quality | page | SCORED | 29.000000/6/4.833333 | 30.000000/6/5.000000 | 6 | -0.166667 | 0/4/2 | 1.000000 |
| layout.fixed_image_iou | fixed_element | SCORED | 10.000000/14/0.714286 | 10.000000/14/0.714286 | 14 | 0.000000 | 0/14/0 | 1.000000 |
| layout.reference_free_alignment | page | SCORED | 0.020317/6/0.003386 | 0.017878/6/0.002980 | 6 | 0.000407 | 2/1/3 | 1.000000 |
| layout.reference_free_overlap | page | SCORED | 5.277531/6/0.879589 | 5.086984/6/0.847831 | 6 | 0.031758 | 1/2/3 | 1.000000 |
| ltcr.cross_page | paired_cross_page_occurrence_pair | SCORED | 6.000000/10/0.600000 | 9.000000/10/0.900000 | 10 | -0.300000 | 1/5/4 | 1.000000 |
| mqm.same_seam.adequacy | paired_chain | SCORED | 7.000000/2/3.500000 | 6.000000/2/3.000000 | 2 | 0.500000 | 1/1/0 | 1.000000 |
| mqm.same_seam.boundary_break | paired_chain | SCORED | 1.000000/2/0.500000 | 1.000000/2/0.500000 | 2 | 0.000000 | 0/2/0 | 1.000000 |
| mqm.same_seam.coherence | paired_chain | SCORED | 8.000000/2/4.000000 | 6.000000/2/3.000000 | 2 | 1.000000 | 1/1/0 | 1.000000 |
| mqm.same_seam.duplication | paired_chain | SCORED | 0.000000/2/0.000000 | 0.000000/2/0.000000 | 2 | 0.000000 | 0/2/0 | 1.000000 |
| mqm.same_seam.fluency | paired_chain | SCORED | 7.000000/2/3.500000 | 6.000000/2/3.000000 | 2 | 0.500000 | 1/1/0 | 1.000000 |
| mqm.same_seam.omission | paired_chain | SCORED | 0.000000/2/0.000000 | 0.000000/2/0.000000 | 2 | 0.000000 | 0/2/0 | 1.000000 |
| mqm.same_seam.penalty | paired_chain | SCORED | 5.000000/2/2.500000 | 5.000000/2/2.500000 | 2 | 0.000000 | 0/2/0 | 1.000000 |
| text_layer.searchable | page | SCORED | 6.000000/6/1.000000 | 6.000000/6/1.000000 | 6 | 0.000000 | 0/6/0 | 1.000000 |
| text_layer.selectable | page | SCORED | 6.000000/6/1.000000 | 6.000000/6/1.000000 | 6 | 0.000000 | 0/6/0 | 1.000000 |
| project.article_ir | project_specific_item | N_A_UNSUPPORTED_BASELINE | 0.000000/1/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project.repair | project_specific_item | N_A_UNSUPPORTED_BASELINE | 1.000000/1/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project.hitl | project_specific_item | N_A_UNSUPPORTED_BASELINE | 9.000000/10/0.900000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.loaded | source_occurrence | N_A_UNSUPPORTED_BASELINE | 20/21/0.952381 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.prompt | source_occurrence | N_A_UNSUPPORTED_BASELINE | 18/21/0.857143 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.raw_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 14/21/0.666667 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.final_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 18/21/0.857143 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.structural | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0/6/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.visible | human_decision_item | N_A_UNSUPPORTED_BASELINE | 6/6/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.structural | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.visible | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |

## bull-zh

| metric | unit | status | T5 n/d/score | baseline n/d/score | paired | delta | W/T/L | coverage |
|---|---|---|---|---|---:|---:|---:|---:|
| agent_proxy.page_visual.layout_quality | page | SCORED | 44.000000/9/4.888889 | 44.000000/9/4.888889 | 9 | 0.000000 | 1/7/1 | 1.000000 |
| layout.fixed_image_iou | fixed_element | SCORED | 7565.160702/12111/0.624652 | 7565.160702/12111/0.624652 | 12111 | 0.000000 | 0/12111/0 | 1.000000 |
| layout.reference_free_alignment | page | SCORED | 0.023022/9/0.002558 | 0.010495/9/0.001166 | 9 | 0.001392 | 2/0/7 | 1.000000 |
| layout.reference_free_overlap | page | SCORED | 21.094903/9/2.343878 | 21.000684/9/2.333409 | 9 | 0.010469 | 4/1/4 | 1.000000 |
| ltcr.cross_page | paired_cross_page_occurrence_pair | SCORED | 218.000000/408/0.534314 | 253.000000/408/0.620098 | 408 | -0.085784 | 70/233/105 | 1.000000 |
| mqm.same_seam.adequacy | paired_chain | SCORED | 16.000000/5/3.200000 | 18.000000/5/3.600000 | 5 | -0.400000 | 2/0/3 | 1.000000 |
| mqm.same_seam.boundary_break | paired_chain | SCORED | 1.000000/5/0.200000 | 2.000000/5/0.400000 | 5 | -0.200000 | 2/2/1 | 1.000000 |
| mqm.same_seam.coherence | paired_chain | SCORED | 18.000000/5/3.600000 | 16.000000/5/3.200000 | 5 | 0.400000 | 2/2/1 | 1.000000 |
| mqm.same_seam.duplication | paired_chain | SCORED | 0.000000/5/0.000000 | 2.000000/5/0.400000 | 5 | -0.400000 | 2/3/0 | 1.000000 |
| mqm.same_seam.fluency | paired_chain | SCORED | 16.000000/5/3.200000 | 15.000000/5/3.000000 | 5 | 0.200000 | 2/1/2 | 1.000000 |
| mqm.same_seam.omission | paired_chain | SCORED | 1.000000/5/0.200000 | 0.000000/5/0.000000 | 5 | 0.200000 | 0/4/1 | 1.000000 |
| mqm.same_seam.penalty | paired_chain | SCORED | 8.000000/5/1.600000 | 11.000000/5/2.200000 | 5 | -0.600000 | 2/1/2 | 1.000000 |
| text_layer.searchable | page | SCORED | 9.000000/9/1.000000 | 9.000000/9/1.000000 | 9 | 0.000000 | 0/9/0 | 1.000000 |
| text_layer.selectable | page | SCORED | 9.000000/9/1.000000 | 9.000000/9/1.000000 | 9 | 0.000000 | 0/9/0 | 1.000000 |
| project.article_ir | project_specific_item | N_A_UNSUPPORTED_BASELINE | 0.000000/1/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project.repair | project_specific_item | N_A_UNSUPPORTED_BASELINE | 1.000000/1/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project.hitl | project_specific_item | N_A_UNSUPPORTED_BASELINE | 9.000000/11/0.818182 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.loaded | source_occurrence | N_A_UNSUPPORTED_BASELINE | 82/82/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.prompt | source_occurrence | N_A_UNSUPPORTED_BASELINE | 78/82/0.951220 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.raw_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 66/82/0.804878 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.final_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 63/82/0.768293 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.structural | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0/9/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.visible | human_decision_item | N_A_UNSUPPORTED_BASELINE | 9/9/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.structural | human_decision_item | N_A_UNSUPPORTED_BASELINE | 2/2/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.visible | human_decision_item | N_A_UNSUPPORTED_BASELINE | 2/2/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |

## fd-zh

| metric | unit | status | T5 n/d/score | baseline n/d/score | paired | delta | W/T/L | coverage |
|---|---|---|---|---|---:|---:|---:|---:|
| agent_proxy.page_visual.layout_quality | page | SCORED | 29.000000/6/4.833333 | 28.500000/6/4.750000 | 6 | 0.083333 | 1/5/0 | 1.000000 |
| layout.fixed_image_iou | fixed_element | SCORED | 21.999997/22/1.000000 | 21.999997/22/1.000000 | 22 | 0.000000 | 0/22/0 | 1.000000 |
| layout.reference_free_alignment | page | SCORED | 0.006619/6/0.001103 | 0.004049/6/0.000675 | 6 | 0.000428 | 2/0/4 | 1.000000 |
| layout.reference_free_overlap | page | SCORED | 4.214737/6/0.702456 | 3.653305/6/0.608884 | 6 | 0.093572 | 1/0/5 | 1.000000 |
| ltcr.cross_page | paired_cross_page_occurrence_pair | SCORED | 11.000000/28/0.392857 | 22.000000/28/0.785714 | 28 | -0.392857 | 0/17/11 | 1.000000 |
| mqm.same_seam.adequacy | paired_chain | SCORED | 9.000000/3/3.000000 | 11.000000/3/3.666667 | 3 | -0.666667 | 0/1/2 | 1.000000 |
| mqm.same_seam.boundary_break | paired_chain | SCORED | 0.000000/3/0.000000 | 0.000000/3/0.000000 | 3 | 0.000000 | 0/3/0 | 1.000000 |
| mqm.same_seam.coherence | paired_chain | SCORED | 12.000000/3/4.000000 | 11.000000/3/3.666667 | 3 | 0.333333 | 1/2/0 | 1.000000 |
| mqm.same_seam.duplication | paired_chain | SCORED | 0.000000/3/0.000000 | 1.000000/3/0.333333 | 3 | -0.333333 | 1/2/0 | 1.000000 |
| mqm.same_seam.fluency | paired_chain | SCORED | 11.000000/3/3.666667 | 10.000000/3/3.333333 | 3 | 0.333333 | 1/1/1 | 1.000000 |
| mqm.same_seam.omission | paired_chain | SCORED | 1.000000/3/0.333333 | 0.000000/3/0.000000 | 3 | 0.333333 | 0/2/1 | 1.000000 |
| mqm.same_seam.penalty | paired_chain | SCORED | 7.000000/3/2.333333 | 1.000000/3/0.333333 | 3 | 2.000000 | 0/1/2 | 1.000000 |
| text_layer.searchable | page | SCORED | 6.000000/6/1.000000 | 6.000000/6/1.000000 | 6 | 0.000000 | 0/6/0 | 1.000000 |
| text_layer.selectable | page | SCORED | 6.000000/6/1.000000 | 6.000000/6/1.000000 | 6 | 0.000000 | 0/6/0 | 1.000000 |
| project.article_ir | project_specific_item | N_A_UNSUPPORTED_BASELINE | 0.000000/1/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project.repair | project_specific_item | N_A_UNSUPPORTED_BASELINE | 1.000000/1/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project.hitl | project_specific_item | N_A_UNSUPPORTED_BASELINE | 38.000000/46/0.826087 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.loaded | source_occurrence | N_A_UNSUPPORTED_BASELINE | 52/56/0.928571 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.prompt | source_occurrence | N_A_UNSUPPORTED_BASELINE | 48/56/0.857143 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.raw_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 37/56/0.660714 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.final_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 42/56/0.750000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.structural | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0/6/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.visible | human_decision_item | N_A_UNSUPPORTED_BASELINE | 6/6/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.structural | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.visible | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
