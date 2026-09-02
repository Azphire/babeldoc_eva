# T5 vs baseline by document

Scores use paired atomic items. Unsupported project-only metrics retain a typed N/A and do not receive a synthetic delta.

## ABB-zh

| metric | unit | status | T5 n/d/score | baseline n/d/score | paired | delta | W/T/L | coverage |
|---|---|---|---|---|---:|---:|---:|---:|
| agent_proxy.page_visual.layout_quality | page | N_A_EXCLUDED_BY_PLAN | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0/0/0 | 0.000000 |
| layout.fixed_image_iou | fixed_element | SCORED | 15.000000/17/0.882353 | 15.000000/17/0.882353 | 17 | 0.000000 | 0/17/0 | 1.000000 |
| layout.reference_free_alignment | page | SCORED | 0.035648/9/0.003961 | 0.041049/9/0.004561 | 9 | -0.000600 | 6/1/2 | 1.000000 |
| layout.reference_free_overlap | page | SCORED | 1.993281/9/0.221476 | 2.235814/9/0.248424 | 9 | -0.026948 | 6/3/0 | 1.000000 |
| ltcr.cross_page | paired_cross_page_occurrence_pair | SCORED | 14.000000/14/1.000000 | 14.000000/14/1.000000 | 14 | 0.000000 | 0/14/0 | 1.000000 |
| mqm.same_seam.adequacy | paired_chain | SCORED | 5.000000/2/2.500000 | 7.000000/2/3.500000 | 2 | -1.000000 | 0/1/1 | 1.000000 |
| mqm.same_seam.boundary_break | paired_chain | SCORED | 1.000000/2/0.500000 | 0.000000/2/0.000000 | 2 | 0.500000 | 0/1/1 | 1.000000 |
| mqm.same_seam.coherence | paired_chain | SCORED | 7.000000/2/3.500000 | 8.000000/2/4.000000 | 2 | -0.500000 | 0/1/1 | 1.000000 |
| mqm.same_seam.duplication | paired_chain | SCORED | 0.000000/2/0.000000 | 0.000000/2/0.000000 | 2 | 0.000000 | 0/2/0 | 1.000000 |
| mqm.same_seam.fluency | paired_chain | SCORED | 6.000000/2/3.000000 | 6.000000/2/3.000000 | 2 | 0.000000 | 0/2/0 | 1.000000 |
| mqm.same_seam.omission | paired_chain | SCORED | 0.000000/2/0.000000 | 0.000000/2/0.000000 | 2 | 0.000000 | 0/2/0 | 1.000000 |
| mqm.same_seam.penalty | paired_chain | SCORED | 7.000000/2/3.500000 | 2.000000/2/1.000000 | 2 | 2.500000 | 0/0/2 | 1.000000 |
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
| decision.page_kind.visible | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0/9/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.structural | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.visible | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |

## AramcoWorld-en-v2

| metric | unit | status | T5 n/d/score | baseline n/d/score | paired | delta | W/T/L | coverage |
|---|---|---|---|---|---:|---:|---:|---:|
| agent_proxy.page_visual.layout_quality | page | N_A_EXCLUDED_BY_PLAN | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0/0/0 | 0.000000 |
| layout.fixed_image_iou | fixed_element | SCORED | 38.000000/77/0.493506 | 73.994977/77/0.960974 | 77 | -0.467467 | 0/41/36 | 1.000000 |
| layout.reference_free_alignment | page | SCORED | 0.012701/9/0.001411 | 0.012436/9/0.001382 | 9 | 0.000029 | 4/0/5 | 1.000000 |
| layout.reference_free_overlap | page | SCORED | 2.371536/9/0.263504 | 4.399171/9/0.488797 | 9 | -0.225293 | 6/0/3 | 1.000000 |
| ltcr.cross_page | paired_cross_page_occurrence_pair | SCORED | 5.000000/5/1.000000 | 5.000000/5/1.000000 | 5 | 0.000000 | 0/5/0 | 1.000000 |
| mqm.same_seam.adequacy | paired_chain | SCORED | 15.000000/4/3.750000 | 14.000000/4/3.500000 | 4 | 0.250000 | 1/2/1 | 1.000000 |
| mqm.same_seam.boundary_break | paired_chain | SCORED | 0.000000/4/0.000000 | 1.000000/4/0.250000 | 4 | -0.250000 | 1/3/0 | 1.000000 |
| mqm.same_seam.coherence | paired_chain | SCORED | 16.000000/4/4.000000 | 13.000000/4/3.250000 | 4 | 0.750000 | 1/3/0 | 1.000000 |
| mqm.same_seam.duplication | paired_chain | SCORED | 0.000000/4/0.000000 | 0.000000/4/0.000000 | 4 | 0.000000 | 0/4/0 | 1.000000 |
| mqm.same_seam.fluency | paired_chain | SCORED | 14.000000/4/3.500000 | 12.000000/4/3.000000 | 4 | 0.500000 | 2/1/1 | 1.000000 |
| mqm.same_seam.omission | paired_chain | SCORED | 0.000000/4/0.000000 | 0.000000/4/0.000000 | 4 | 0.000000 | 0/4/0 | 1.000000 |
| mqm.same_seam.penalty | paired_chain | SCORED | 3.000000/4/0.750000 | 7.000000/4/1.750000 | 4 | -1.000000 | 2/0/2 | 1.000000 |
| text_layer.searchable | page | SCORED | 9.000000/9/1.000000 | 9.000000/9/1.000000 | 9 | 0.000000 | 0/9/0 | 1.000000 |
| text_layer.selectable | page | SCORED | 9.000000/9/1.000000 | 9.000000/9/1.000000 | 9 | 0.000000 | 0/9/0 | 1.000000 |
| project.article_ir | project_specific_item | N_A_UNSUPPORTED_BASELINE | 0.000000/1/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project.repair | project_specific_item | N_A_UNSUPPORTED_BASELINE | 1.000000/1/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project.hitl | project_specific_item | N_A_UNSUPPORTED_BASELINE | 10.000000/10/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.loaded | source_occurrence | N_A_UNSUPPORTED_BASELINE | 20/20/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.prompt | source_occurrence | N_A_UNSUPPORTED_BASELINE | 20/20/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.raw_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 20/20/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.final_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 20/20/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.structural | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.visible | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.structural | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.visible | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |

## CERNCourier-en

| metric | unit | status | T5 n/d/score | baseline n/d/score | paired | delta | W/T/L | coverage |
|---|---|---|---|---|---:|---:|---:|---:|
| agent_proxy.page_visual.layout_quality | page | N_A_EXCLUDED_BY_PLAN | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0/0/0 | 0.000000 |
| layout.fixed_image_iou | fixed_element | SCORED | 38.000000/40/0.950000 | 38.000000/40/0.950000 | 40 | 0.000000 | 0/40/0 | 1.000000 |
| layout.reference_free_alignment | page | SCORED | 0.003178/4/0.000794 | 0.004319/4/0.001080 | 4 | -0.000285 | 3/0/1 | 1.000000 |
| layout.reference_free_overlap | page | SCORED | 1.581290/4/0.395323 | 1.770922/4/0.442731 | 4 | -0.047408 | 3/0/1 | 1.000000 |
| ltcr.cross_page | paired_cross_page_occurrence_pair | SCORED | 3.000000/3/1.000000 | 0.000000/3/0.000000 | 3 | 1.000000 | 3/0/0 | 1.000000 |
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
| decision.term.final_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 19/27/0.703704 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.structural | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0/1/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.visible | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0/1/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.structural | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.visible | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |

## Courier-en

| metric | unit | status | T5 n/d/score | baseline n/d/score | paired | delta | W/T/L | coverage |
|---|---|---|---|---|---:|---:|---:|---:|
| agent_proxy.page_visual.layout_quality | page | N_A_EXCLUDED_BY_PLAN | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0/0/0 | 0.000000 |
| layout.fixed_image_iou | fixed_element | SCORED | 5.000000/5/1.000000 | 5.000000/5/1.000000 | 5 | 0.000000 | 0/5/0 | 1.000000 |
| layout.reference_free_alignment | page | SCORED | 0.049094/8/0.006137 | 0.059493/8/0.007437 | 8 | -0.001300 | 6/0/2 | 1.000000 |
| layout.reference_free_overlap | page | SCORED | 0.661840/8/0.082730 | 0.813349/8/0.101669 | 8 | -0.018939 | 4/2/2 | 1.000000 |
| ltcr.cross_page | paired_cross_page_occurrence_pair | SCORED | 9.000000/9/1.000000 | 9.000000/9/1.000000 | 9 | 0.000000 | 0/9/0 | 1.000000 |
| mqm.same_seam.adequacy | paired_chain | SCORED | 49.000000/13/3.769231 | 38.000000/13/2.923077 | 13 | 0.846154 | 9/4/0 | 1.000000 |
| mqm.same_seam.boundary_break | paired_chain | SCORED | 0.000000/13/0.000000 | 5.000000/13/0.384615 | 13 | -0.384615 | 5/8/0 | 1.000000 |
| mqm.same_seam.coherence | paired_chain | SCORED | 52.000000/13/4.000000 | 41.000000/13/3.153846 | 13 | 0.846154 | 7/6/0 | 1.000000 |
| mqm.same_seam.duplication | paired_chain | SCORED | 0.000000/13/0.000000 | 0.000000/13/0.000000 | 13 | 0.000000 | 0/13/0 | 1.000000 |
| mqm.same_seam.fluency | paired_chain | SCORED | 44.000000/13/3.384615 | 34.000000/13/2.615385 | 13 | 0.769231 | 9/4/0 | 1.000000 |
| mqm.same_seam.omission | paired_chain | SCORED | 0.000000/13/0.000000 | 3.000000/13/0.230769 | 13 | -0.230769 | 3/10/0 | 1.000000 |
| mqm.same_seam.penalty | paired_chain | SCORED | 12.000000/13/0.923077 | 51.000000/13/3.923077 | 13 | -3.000000 | 9/3/1 | 1.000000 |
| text_layer.searchable | page | SCORED | 8.000000/8/1.000000 | 8.000000/8/1.000000 | 8 | 0.000000 | 0/8/0 | 1.000000 |
| text_layer.selectable | page | SCORED | 8.000000/8/1.000000 | 8.000000/8/1.000000 | 8 | 0.000000 | 0/8/0 | 1.000000 |
| project.article_ir | project_specific_item | N_A_UNSUPPORTED_BASELINE | 0.000000/1/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project.repair | project_specific_item | N_A_UNSUPPORTED_BASELINE | 1.000000/1/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project.hitl | project_specific_item | N_A_UNSUPPORTED_BASELINE | 13.000000/14/0.928571 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.loaded | source_occurrence | N_A_UNSUPPORTED_BASELINE | 20/20/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.prompt | source_occurrence | N_A_UNSUPPORTED_BASELINE | 19/20/0.950000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.raw_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 19/20/0.950000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.final_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 17/20/0.850000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.structural | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0/1/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.visible | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0/1/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.structural | human_decision_item | N_A_UNSUPPORTED_BASELINE | 3/3/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.visible | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0/3/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |

## Courier-zh

| metric | unit | status | T5 n/d/score | baseline n/d/score | paired | delta | W/T/L | coverage |
|---|---|---|---|---|---:|---:|---:|---:|
| agent_proxy.page_visual.layout_quality | page | N_A_EXCLUDED_BY_PLAN | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0/0/0 | 0.000000 |
| layout.fixed_image_iou | fixed_element | SCORED | 5.000000/5/1.000000 | 5.000000/5/1.000000 | 5 | 0.000000 | 0/5/0 | 1.000000 |
| layout.reference_free_alignment | page | SCORED | 0.046043/8/0.005755 | 0.037787/8/0.004723 | 8 | 0.001032 | 3/0/5 | 1.000000 |
| layout.reference_free_overlap | page | SCORED | 1.247999/8/0.156000 | 1.186542/8/0.148318 | 8 | 0.007682 | 4/0/4 | 1.000000 |
| ltcr.cross_page | paired_cross_page_occurrence_pair | N_A_NO_PAIRED_ITEM | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0/0/0 | 0.000000 |
| mqm.same_seam.adequacy | paired_chain | SCORED | 41.000000/13/3.153846 | 32.000000/13/2.461538 | 13 | 0.692308 | 8/3/2 | 1.000000 |
| mqm.same_seam.boundary_break | paired_chain | SCORED | 2.000000/13/0.153846 | 8.000000/13/0.615385 | 13 | -0.461538 | 6/7/0 | 1.000000 |
| mqm.same_seam.coherence | paired_chain | SCORED | 50.000000/13/3.846154 | 33.000000/13/2.538462 | 13 | 1.307692 | 10/3/0 | 1.000000 |
| mqm.same_seam.duplication | paired_chain | SCORED | 0.000000/13/0.000000 | 4.000000/13/0.307692 | 13 | -0.307692 | 4/9/0 | 1.000000 |
| mqm.same_seam.fluency | paired_chain | SCORED | 45.000000/13/3.461538 | 33.000000/13/2.538462 | 13 | 0.923077 | 8/5/0 | 1.000000 |
| mqm.same_seam.omission | paired_chain | SCORED | 6.000000/13/0.461538 | 2.000000/13/0.153846 | 13 | 0.307692 | 1/7/5 | 1.000000 |
| mqm.same_seam.penalty | paired_chain | SCORED | 37.000000/13/2.846154 | 73.000000/13/5.615385 | 13 | -2.769231 | 9/1/3 | 1.000000 |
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
| decision.page_kind.visible | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0/8/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.structural | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.visible | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |

## FD-en-v2

| metric | unit | status | T5 n/d/score | baseline n/d/score | paired | delta | W/T/L | coverage |
|---|---|---|---|---|---:|---:|---:|---:|
| agent_proxy.page_visual.layout_quality | page | N_A_EXCLUDED_BY_PLAN | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0/0/0 | 0.000000 |
| layout.fixed_image_iou | fixed_element | SCORED | 27.000000/27/1.000000 | 27.000000/27/1.000000 | 27 | 0.000000 | 0/27/0 | 1.000000 |
| layout.reference_free_alignment | page | SCORED | 0.038577/9/0.004286 | 0.034003/9/0.003778 | 9 | 0.000508 | 5/1/3 | 1.000000 |
| layout.reference_free_overlap | page | SCORED | 3.209491/9/0.356610 | 3.156072/9/0.350675 | 9 | 0.005935 | 2/4/3 | 1.000000 |
| ltcr.cross_page | paired_cross_page_occurrence_pair | SCORED | 26.000000/26/1.000000 | 26.000000/26/1.000000 | 26 | 0.000000 | 0/26/0 | 1.000000 |
| mqm.same_seam.adequacy | paired_chain | SCORED | 10.000000/3/3.333333 | 11.000000/3/3.666667 | 3 | -0.333333 | 0/2/1 | 1.000000 |
| mqm.same_seam.boundary_break | paired_chain | SCORED | 0.000000/3/0.000000 | 0.000000/3/0.000000 | 3 | 0.000000 | 0/3/0 | 1.000000 |
| mqm.same_seam.coherence | paired_chain | SCORED | 12.000000/3/4.000000 | 12.000000/3/4.000000 | 3 | 0.000000 | 0/3/0 | 1.000000 |
| mqm.same_seam.duplication | paired_chain | SCORED | 0.000000/3/0.000000 | 0.000000/3/0.000000 | 3 | 0.000000 | 0/3/0 | 1.000000 |
| mqm.same_seam.fluency | paired_chain | SCORED | 10.000000/3/3.333333 | 10.000000/3/3.333333 | 3 | 0.000000 | 0/3/0 | 1.000000 |
| mqm.same_seam.omission | paired_chain | SCORED | 0.000000/3/0.000000 | 0.000000/3/0.000000 | 3 | 0.000000 | 0/3/0 | 1.000000 |
| mqm.same_seam.penalty | paired_chain | SCORED | 3.000000/3/1.000000 | 3.000000/3/1.000000 | 3 | 0.000000 | 1/1/1 | 1.000000 |
| text_layer.searchable | page | SCORED | 9.000000/9/1.000000 | 9.000000/9/1.000000 | 9 | 0.000000 | 0/9/0 | 1.000000 |
| text_layer.selectable | page | SCORED | 9.000000/9/1.000000 | 9.000000/9/1.000000 | 9 | 0.000000 | 0/9/0 | 1.000000 |
| project.article_ir | project_specific_item | N_A_UNSUPPORTED_BASELINE | 0.000000/1/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project.repair | project_specific_item | N_A_UNSUPPORTED_BASELINE | 1.000000/1/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project.hitl | project_specific_item | N_A_UNSUPPORTED_BASELINE | 5.000000/5/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.loaded | source_occurrence | N_A_UNSUPPORTED_BASELINE | 14/14/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.prompt | source_occurrence | N_A_UNSUPPORTED_BASELINE | 13/14/0.928571 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.raw_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 13/14/0.928571 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.final_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 13/14/0.928571 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.structural | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0/1/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.visible | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0/1/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.structural | human_decision_item | N_A_UNSUPPORTED_BASELINE | 1/1/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.visible | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0/1/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |

## HuaweiTech-zh

| metric | unit | status | T5 n/d/score | baseline n/d/score | paired | delta | W/T/L | coverage |
|---|---|---|---|---|---:|---:|---:|---:|
| agent_proxy.page_visual.layout_quality | page | N_A_EXCLUDED_BY_PLAN | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0/0/0 | 0.000000 |
| layout.fixed_image_iou | fixed_element | SCORED | 12.000000/13/0.923077 | 12.000000/13/0.923077 | 13 | 0.000000 | 0/13/0 | 1.000000 |
| layout.reference_free_alignment | page | SCORED | 0.038966/6/0.006494 | 0.037951/6/0.006325 | 6 | 0.000169 | 2/0/4 | 1.000000 |
| layout.reference_free_overlap | page | SCORED | 2.687498/6/0.447916 | 2.559811/6/0.426635 | 6 | 0.021281 | 2/0/4 | 1.000000 |
| ltcr.cross_page | paired_cross_page_occurrence_pair | SCORED | 35.000000/35/1.000000 | 35.000000/35/1.000000 | 35 | 0.000000 | 0/35/0 | 1.000000 |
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
| decision.page_kind.visible | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0/6/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.structural | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.visible | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |

## ITU-zh

| metric | unit | status | T5 n/d/score | baseline n/d/score | paired | delta | W/T/L | coverage |
|---|---|---|---|---|---:|---:|---:|---:|
| agent_proxy.page_visual.layout_quality | page | N_A_EXCLUDED_BY_PLAN | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0/0/0 | 0.000000 |
| layout.fixed_image_iou | fixed_element | SCORED | 17.000000/17/1.000000 | 17.000000/17/1.000000 | 17 | 0.000000 | 0/17/0 | 1.000000 |
| layout.reference_free_alignment | page | SCORED | 0.037204/8/0.004651 | 0.038174/8/0.004772 | 8 | -0.000121 | 4/0/4 | 1.000000 |
| layout.reference_free_overlap | page | SCORED | 2.283686/8/0.285461 | 2.126236/8/0.265780 | 8 | 0.019681 | 2/1/5 | 1.000000 |
| ltcr.cross_page | paired_cross_page_occurrence_pair | SCORED | 48.000000/113/0.424779 | 98.000000/113/0.867257 | 113 | -0.442478 | 0/63/50 | 1.000000 |
| mqm.same_seam.adequacy | paired_chain | SCORED | 3.000000/1/3.000000 | 4.000000/1/4.000000 | 1 | -1.000000 | 0/0/1 | 1.000000 |
| mqm.same_seam.boundary_break | paired_chain | SCORED | 0.000000/1/0.000000 | 0.000000/1/0.000000 | 1 | 0.000000 | 0/1/0 | 1.000000 |
| mqm.same_seam.coherence | paired_chain | SCORED | 4.000000/1/4.000000 | 4.000000/1/4.000000 | 1 | 0.000000 | 0/1/0 | 1.000000 |
| mqm.same_seam.duplication | paired_chain | SCORED | 0.000000/1/0.000000 | 0.000000/1/0.000000 | 1 | 0.000000 | 0/1/0 | 1.000000 |
| mqm.same_seam.fluency | paired_chain | SCORED | 3.000000/1/3.000000 | 3.000000/1/3.000000 | 1 | 0.000000 | 0/1/0 | 1.000000 |
| mqm.same_seam.omission | paired_chain | SCORED | 0.000000/1/0.000000 | 0.000000/1/0.000000 | 1 | 0.000000 | 0/1/0 | 1.000000 |
| mqm.same_seam.penalty | paired_chain | SCORED | 2.000000/1/2.000000 | 1.000000/1/1.000000 | 1 | 1.000000 | 0/0/1 | 1.000000 |
| text_layer.searchable | page | SCORED | 8.000000/8/1.000000 | 8.000000/8/1.000000 | 8 | 0.000000 | 0/8/0 | 1.000000 |
| text_layer.selectable | page | SCORED | 8.000000/8/1.000000 | 8.000000/8/1.000000 | 8 | 0.000000 | 0/8/0 | 1.000000 |
| project.article_ir | project_specific_item | N_A_UNSUPPORTED_BASELINE | 0.000000/1/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project.repair | project_specific_item | N_A_UNSUPPORTED_BASELINE | 1.000000/1/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project.hitl | project_specific_item | N_A_UNSUPPORTED_BASELINE | 9.000000/11/0.818182 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.loaded | source_occurrence | N_A_UNSUPPORTED_BASELINE | 44/51/0.862745 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.prompt | source_occurrence | N_A_UNSUPPORTED_BASELINE | 37/51/0.725490 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.raw_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 35/51/0.686275 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.final_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 20/51/0.392157 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.structural | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0/8/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.visible | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0/8/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.structural | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.visible | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |

## Vogue-en

| metric | unit | status | T5 n/d/score | baseline n/d/score | paired | delta | W/T/L | coverage |
|---|---|---|---|---|---:|---:|---:|---:|
| agent_proxy.page_visual.layout_quality | page | N_A_EXCLUDED_BY_PLAN | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0/0/0 | 0.000000 |
| layout.fixed_image_iou | fixed_element | SCORED | 4.999997/5/0.999999 | 4.999997/5/0.999999 | 5 | 0.000000 | 0/5/0 | 1.000000 |
| layout.reference_free_alignment | page | SCORED | 0.001204/2/0.000602 | 0.002968/2/0.001484 | 2 | -0.000882 | 2/0/0 | 1.000000 |
| layout.reference_free_overlap | page | SCORED | 0.673584/3/0.224528 | 0.998434/3/0.332811 | 3 | -0.108283 | 1/1/1 | 1.000000 |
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
| agent_proxy.page_visual.layout_quality | page | N_A_EXCLUDED_BY_PLAN | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0/0/0 | 0.000000 |
| layout.fixed_image_iou | fixed_element | SCORED | 10.000000/14/0.714286 | 10.000000/14/0.714286 | 14 | 0.000000 | 0/14/0 | 1.000000 |
| layout.reference_free_alignment | page | SCORED | 0.020317/6/0.003386 | 0.020751/6/0.003459 | 6 | -0.000072 | 2/1/3 | 1.000000 |
| layout.reference_free_overlap | page | SCORED | 5.277531/6/0.879589 | 5.103350/6/0.850558 | 6 | 0.029030 | 1/2/3 | 1.000000 |
| ltcr.cross_page | paired_cross_page_occurrence_pair | SCORED | 5.000000/10/0.500000 | 9.000000/10/0.900000 | 10 | -0.400000 | 0/6/4 | 1.000000 |
| mqm.same_seam.adequacy | paired_chain | SCORED | 7.000000/2/3.500000 | 7.000000/2/3.500000 | 2 | 0.000000 | 0/2/0 | 1.000000 |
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
| decision.term.final_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 17/21/0.809524 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.structural | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0/6/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.visible | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0/6/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.structural | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.visible | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |

## bull-zh

| metric | unit | status | T5 n/d/score | baseline n/d/score | paired | delta | W/T/L | coverage |
|---|---|---|---|---|---:|---:|---:|---:|
| agent_proxy.page_visual.layout_quality | page | N_A_EXCLUDED_BY_PLAN | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0/0/0 | 0.000000 |
| layout.fixed_image_iou | fixed_element | SCORED | 7565.160702/12111/0.624652 | 7565.160702/12111/0.624652 | 12111 | 0.000000 | 0/12111/0 | 1.000000 |
| layout.reference_free_alignment | page | SCORED | 0.023022/9/0.002558 | 0.021906/9/0.002434 | 9 | 0.000124 | 3/0/6 | 1.000000 |
| layout.reference_free_overlap | page | SCORED | 21.094903/9/2.343878 | 20.967045/9/2.329672 | 9 | 0.014206 | 3/1/5 | 1.000000 |
| ltcr.cross_page | paired_cross_page_occurrence_pair | SCORED | 263.000000/398/0.660804 | 298.000000/398/0.748744 | 398 | -0.087940 | 46/271/81 | 1.000000 |
| mqm.same_seam.adequacy | paired_chain | SCORED | 16.000000/5/3.200000 | 19.000000/5/3.800000 | 5 | -0.600000 | 1/1/3 | 1.000000 |
| mqm.same_seam.boundary_break | paired_chain | SCORED | 1.000000/5/0.200000 | 1.000000/5/0.200000 | 5 | 0.000000 | 1/3/1 | 1.000000 |
| mqm.same_seam.coherence | paired_chain | SCORED | 18.000000/5/3.600000 | 18.000000/5/3.600000 | 5 | 0.000000 | 1/3/1 | 1.000000 |
| mqm.same_seam.duplication | paired_chain | SCORED | 0.000000/5/0.000000 | 2.000000/5/0.400000 | 5 | -0.400000 | 2/3/0 | 1.000000 |
| mqm.same_seam.fluency | paired_chain | SCORED | 16.000000/5/3.200000 | 15.000000/5/3.000000 | 5 | 0.200000 | 1/3/1 | 1.000000 |
| mqm.same_seam.omission | paired_chain | SCORED | 1.000000/5/0.200000 | 0.000000/5/0.000000 | 5 | 0.200000 | 0/4/1 | 1.000000 |
| mqm.same_seam.penalty | paired_chain | SCORED | 8.000000/5/1.600000 | 8.000000/5/1.600000 | 5 | 0.000000 | 1/2/2 | 1.000000 |
| text_layer.searchable | page | SCORED | 9.000000/9/1.000000 | 9.000000/9/1.000000 | 9 | 0.000000 | 0/9/0 | 1.000000 |
| text_layer.selectable | page | SCORED | 9.000000/9/1.000000 | 9.000000/9/1.000000 | 9 | 0.000000 | 0/9/0 | 1.000000 |
| project.article_ir | project_specific_item | N_A_UNSUPPORTED_BASELINE | 0.000000/1/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project.repair | project_specific_item | N_A_UNSUPPORTED_BASELINE | 1.000000/1/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project.hitl | project_specific_item | N_A_UNSUPPORTED_BASELINE | 9.000000/11/0.818182 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.loaded | source_occurrence | N_A_UNSUPPORTED_BASELINE | 82/82/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.prompt | source_occurrence | N_A_UNSUPPORTED_BASELINE | 78/82/0.951220 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.raw_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 66/82/0.804878 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.term.final_strict | source_occurrence | N_A_UNSUPPORTED_BASELINE | 67/82/0.817073 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.structural | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0/9/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.page_kind.visible | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0/9/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.structural | human_decision_item | N_A_UNSUPPORTED_BASELINE | 2/2/1.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.visible | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0/2/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |

## fd-zh

| metric | unit | status | T5 n/d/score | baseline n/d/score | paired | delta | W/T/L | coverage |
|---|---|---|---|---|---:|---:|---:|---:|
| agent_proxy.page_visual.layout_quality | page | N_A_EXCLUDED_BY_PLAN | N/A/0/N/A | N/A/0/N/A | 0 | N/A | 0/0/0 | 0.000000 |
| layout.fixed_image_iou | fixed_element | SCORED | 21.999997/22/1.000000 | 21.999997/22/1.000000 | 22 | 0.000000 | 0/22/0 | 1.000000 |
| layout.reference_free_alignment | page | SCORED | 0.006619/6/0.001103 | 0.005812/6/0.000969 | 6 | 0.000135 | 3/0/3 | 1.000000 |
| layout.reference_free_overlap | page | SCORED | 4.214737/6/0.702456 | 3.809754/6/0.634959 | 6 | 0.067497 | 3/0/3 | 1.000000 |
| ltcr.cross_page | paired_cross_page_occurrence_pair | SCORED | 1.000000/6/0.166667 | 1.000000/6/0.166667 | 6 | 0.000000 | 0/6/0 | 1.000000 |
| mqm.same_seam.adequacy | paired_chain | SCORED | 9.000000/3/3.000000 | 9.000000/3/3.000000 | 3 | 0.000000 | 0/3/0 | 1.000000 |
| mqm.same_seam.boundary_break | paired_chain | SCORED | 0.000000/3/0.000000 | 0.000000/3/0.000000 | 3 | 0.000000 | 0/3/0 | 1.000000 |
| mqm.same_seam.coherence | paired_chain | SCORED | 12.000000/3/4.000000 | 11.000000/3/3.666667 | 3 | 0.333333 | 1/2/0 | 1.000000 |
| mqm.same_seam.duplication | paired_chain | SCORED | 0.000000/3/0.000000 | 0.000000/3/0.000000 | 3 | 0.000000 | 0/3/0 | 1.000000 |
| mqm.same_seam.fluency | paired_chain | SCORED | 11.000000/3/3.666667 | 11.000000/3/3.666667 | 3 | 0.000000 | 0/3/0 | 1.000000 |
| mqm.same_seam.omission | paired_chain | SCORED | 1.000000/3/0.333333 | 1.000000/3/0.333333 | 3 | 0.000000 | 0/3/0 | 1.000000 |
| mqm.same_seam.penalty | paired_chain | SCORED | 7.000000/3/2.333333 | 12.000000/3/4.000000 | 3 | -1.666667 | 1/2/0 | 1.000000 |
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
| decision.page_kind.visible | human_decision_item | N_A_UNSUPPORTED_BASELINE | 0/6/0.000000 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.structural | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| decision.drop_cap.visible | human_decision_item | N_A_NO_DECISION | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
