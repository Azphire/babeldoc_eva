# ALL project vs GPT-4o-mini baseline

This report covers all 14 documents. Translation model is controlled at GPT-4o-mini on the baseline arm; MQM and terminology semantic alignment use GPT-5.6-luna with medium reasoning on both arms.

VLM and image-dependent proxy handlers are excluded by plan and recorded as `N_A_EXCLUDED_BY_PLAN`; they do not enter deltas, wins, losses, or overall scores.

The project arm still differs structurally through ArticleIR, cross-page joint translation, repair, and HITL. This run removes only the translation-model mismatch.

## Overall micro-aggregated paired metrics

| metric | unit | project | baseline | paired | delta | W/T/L |
|---|---|---:|---:|---:|---:|---:|
| conservation.fixed_asset_presence | fixed_element | 0.771029 | 0.773626 | 13862 | -0.002597 | 0/13826/36 |
| conservation.page_count | document | 1.000000 | 1.000000 | 14 | 0.000000 | 0/14/0 |
| conservation.page_dimensions | page | 1.000000 | 1.000000 | 145 | 0.000000 | 0/145/0 |
| defects.final_deterministic_census | target_page_diagnostic | 52.131034 | 22.268966 | 145 | 29.862069 | 43/61/41 |
| layout.fixed_asset_position | fixed_element | 0.658202 | 0.660799 | 13862 | -0.002597 | 0/13826/36 |
| layout.fixed_image_iou | fixed_element | 0.609303 | 0.611900 | 13862 | -0.002597 | 0/13826/36 |
| layout.reference_free_alignment | target_page | 0.003732 | 0.003470 | 143 | 0.000262 | 65/3/75 |
| layout.reference_free_overlap | target_page | 0.559665 | 0.561220 | 144 | -0.001556 | 60/17/67 |
| ltcr.cross_page | cross_page_occurrence_pair | 0.705926 | 0.727544 | 5366 | -0.021618 | 524/4202/640 |
| mqm.same_seam.adequacy | project_chain | 3.421053 | 3.065789 | 76 | 0.355263 | 32/32/12 |
| mqm.same_seam.boundary_break | project_chain | 0.078947 | 0.315789 | 76 | -0.236842 | 21/52/3 |
| mqm.same_seam.coherence | project_chain | 3.881579 | 3.210526 | 76 | 0.671053 | 31/41/4 |
| mqm.same_seam.duplication | project_chain | 0.000000 | 0.105263 | 76 | -0.105263 | 8/68/0 |
| mqm.same_seam.fluency | project_chain | 3.368421 | 2.855263 | 76 | 0.513158 | 35/36/5 |
| mqm.same_seam.omission | project_chain | 0.197368 | 0.171053 | 76 | 0.026316 | 8/58/10 |
| mqm.same_seam.penalty | project_chain | 1.736842 | 3.315789 | 76 | -1.578947 | 40/17/19 |
| term.semantic_compliance | source_occurrence | 0.990331 | 0.997238 | 724 | -0.006906 | 0/719/5 |
| term.strict_compliance | source_occurrence | 0.755525 | 0.754144 | 724 | 0.001381 | 65/595/64 |
| text_layer.searchable | page | 0.986207 | 0.986207 | 145 | 0.000000 | 0/145/0 |
| text_layer.selectable | page | 1.000000 | 1.000000 | 143 | 0.000000 | 0/143/0 |

## Direction summaries

Direction values are direct atomic-unit micro aggregates, never means of document means. See [metrics_by_direction.csv](metrics_by_direction.csv).

## Per-document and evidence

See [metrics_by_document.csv](metrics_by_document.csv), [term occurrence evidence](term_occurrences_all.csv), and each batch comparison directory:

- [T5](../T5/comparison/)
- [NEA](../NEA/comparison/)
- [NUCLEAR](../NUCLEAR/comparison/)

## Old GPT-4o baseline sensitivity

The public-metric old/new baseline difference is in [old_gpt4o_vs_new_gpt4omini.csv](old_gpt4o_vs_new_gpt4omini.csv). Unit counts are shown because historical runs do not always expose an identical atomic intersection.

## Failures and typed N/A

There are 8007 non-scored ledger rows, including planned VLM exclusions and unsupported baseline-only capabilities. See [failures_and_na.csv](failures_and_na.csv).
