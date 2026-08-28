# E01 single-arm evaluation report

## Dataset and directions

The evaluated arm is `gpt4o_terms` only. The frozen source set contains 12 magazine PDFs and 85 pages: en->zh=5 documents, zh->en=7 documents. Source hashes and per-document run metadata are recorded in `run_summary.json`.

## Run completion

BabelDOC translation terminal states: SUCCESS=12. P05/P06/P07 values were aggregated without rescoring or changing any atomic result. The final ledger contains 47302 atomic contributions; ledger terminal states are NOT_EVALUABLE=2640, N_A_NO_CASE=215, SCORED=44447.

## Deterministic PDF and layout results

Continuous page/document measurements use a document-equal macro above the document level. Atomic proportions are recomputed from unrounded numerator/denominator contributions. Missing or ambiguous evidence remains non-numeric.

| Metric | Status | Overall value | Coverage | Aggregation |
| --- | --- | --- | --- | --- |
| conservation.fixed_asset_presence | SCORED | 0.787501 | 1 | micro |
| conservation.formula_placeholder | SCORED | 0 | 1 | micro |
| conservation.page_count | SCORED | 1 | 1 | micro |
| conservation.page_dimensions | SCORED | 1 | 1 | micro |
| conservation.reading_order | SCORED | 0.356771 | 0.175023 | micro |
| conservation.source_to_translation | SCORED | 0.517998 | 1 | micro |
| defects.final_deterministic_census | SCORED | 30.0289 | 1 | document_macro |
| glossary.final_pdf_strict_compliance | SCORED | 0.85124 | 0.412969 | micro |
| glossary.loader_delivery | SCORED | 1 | 1 | micro |
| glossary.prompt_delivery | SCORED | 1 | 0.542662 | micro |
| glossary.raw_strict_compliance | SCORED | 0.868217 | 0.440273 | micro |
| layout.alignment | SCORED | 0.0699133 | 0.976471 | document_macro |
| layout.fixed_asset_position | SCORED | 0.660892 | 1 | micro |
| layout.fixed_image_iou | SCORED | 0.921278 | 1 | document_macro |
| layout.overlap | SCORED | 0.00858571 | 0.988235 | document_macro |
| layout.primary_grid_preservation | NOT_EVALUABLE | N/A | 0 | micro |
| ltcr.cross_page | SCORED | 1 | 0.30303 | micro |
| ltcr.document | SCORED | 1 | 0.378378 | micro |
| mid_unit_column_break_rate | SCORED | 0.636364 | 0.6875 | micro |
| mid_unit_page_break_rate | SCORED | 1 | 0.333333 | micro |
| seam.capture | SCORED | 0.285714 | 0.56 | micro |
| seam.negative_false_join | SCORED | 0.142857 | 0.388889 | micro |
| seam.output_completeness | SCORED | 1 | 0.56 | micro |
| text_layer.searchable | SCORED | 0.988235 | 1 | micro |
| text_layer.selectable | SCORED | 1 | 0.988235 | micro |

Document values and their coverage are in `metrics_by_document.csv`; direction values are in `metrics_by_direction.csv`.

## Seams and continuity

Positive seam capture and output completeness, negative false joins, and page/column mid-unit boundary rates are reported as distinct metrics. They are not combined into a single score. Ambiguous tracking or mapping evidence remains `NOT_EVALUABLE` and reduces coverage.

## LTCR

P05 strict-literal LTCR and P07 Agent-proxy LTCR are separate sources. Agent-proxy pair values use only pairs with two reliable final spans; unavailable pairs remain `NOT_EVALUABLE` in the ledger and do not become zero.

## Prescribed terminology compliance

Loader delivery, request-prompt delivery, raw strict compliance, and final-PDF strict compliance retain separate evidence layers. P07 variant-compliance values are labelled `AGENT_PROXY` and do not inherit raw decisions into final-PDF decisions.

## Automated GPT-4o MQM

The 25 fixed positive-seam packets were scored by the `AUTOMATED_GPT4O` source. The 0–4 components, penalty, and categorical rates remain separate:

| Metric | Status | Overall value | Coverage |
| --- | --- | --- | --- |
| automated_gpt4o.mqm.adequacy | SCORED | 2 | 1 |
| automated_gpt4o.mqm.boundary_break_rate | SCORED | 0.4 | 1 |
| automated_gpt4o.mqm.coherence | SCORED | 2.12 | 1 |
| automated_gpt4o.mqm.duplication_rate | SCORED | 0 | 1 |
| automated_gpt4o.mqm.fluency | SCORED | 3.2 | 1 |
| automated_gpt4o.mqm.omission_rate | SCORED | 0.72 | 1 |
| automated_gpt4o.mqm.penalty | SCORED | 5.92 | 1 |

## Agent proxy scoring and agreement

The independent `AGENT_PROXY` results are a separate source from automated GPT-4o scoring. They are not represented as reviewer ratings from people.

| Metric | Status | Overall value | Coverage |
| --- | --- | --- | --- |
| agent_proxy.boundary_capture_rate | SCORED | 0.0181818 | 1 |
| agent_proxy.drop_cap_keep_compliance | SCORED | 1 | 1 |
| agent_proxy.glossary.final_variant_compliance | SCORED | 0.972696 | 1 |
| agent_proxy.glossary.raw_variant_compliance | SCORED | 0.955975 | 0.542662 |
| agent_proxy.ltcr.cross_page | SCORED | 0.897704 | 1 |
| agent_proxy.ltcr.document | SCORED | 0.916485 | 1 |
| agent_proxy.mid_unit_not_severed_rate | SCORED | 0.391304 | 0.69697 |
| agent_proxy.page_kind_preservation | SCORED | 0.830189 | 1 |
| agent_proxy.seam_adequacy_score | SCORED | 71.86 | 1 |
| agent_proxy.seam_boundary_break_rate | SCORED | 0.68 | 1 |
| agent_proxy.seam_boundary_integrity_score | SCORED | 47.42 | 1 |
| agent_proxy.seam_coherence_score | SCORED | 65.9 | 1 |
| agent_proxy.seam_duplication_rate | SCORED | 0.12 | 1 |
| agent_proxy.seam_duplication_score | SCORED | 93.7 | 1 |
| agent_proxy.seam_fluency_score | SCORED | 73.38 | 1 |
| agent_proxy.seam_mqm | SCORED | 63.84 | 1 |
| agent_proxy.seam_omission_rate | SCORED | 0.48 | 1 |
| agent_proxy.seam_omission_score | SCORED | 71.1 | 1 |
| agent_proxy.term_alignment_rate | SCORED | 0.925 | 0.97561 |
| agent_proxy.visual_layout_quality | SCORED | 3.13021 | 1 |

Across the same 25 seam packets, Agent-proxy MQM versus negative automated penalty Pearson correlation is 0.30865. This is a descriptive agreement statistic, not evidence that the two sources are interchangeable.

## Capability N/A

The capability probe records 5 mechanisms as `N_A_UNSUPPORTED`; their scores are blank and they are excluded from means and ranking. The supported adjacent cross-page/cross-column state is not treated as an article-level arbitrary-length mechanism. Full evidence is in `capability_matrix.csv`.

## Pathology cases

| Category | Cases | Maximum severity | Documents |
| --- | --- | --- | --- |
| broken_glyph_fragment_cluster | 5 | 1 | CERNCourier-en;Courier-zh;HuaweiTech-zh;fd-zh |
| missing_duplicate_content | 2 | 1 | WIPO-zh |
| overlap_collision_overflow | 5 | 1070 | AramcoWorld-en-v2;CERNCourier-en;HuaweiTech-zh;bull-zh |
| reading_grid_discontinuity | 5 | 37 | CERNCourier-en;FD-en-v2;HuaweiTech-zh;fd-zh |
| seam_omission_boundary_break | 5 | 6 | Courier-en;Courier-zh |
| terminology_non_compliance | 5 | 3 | bull-zh;fd-zh |
| untranslated_residue | 5 | 14 | AramcoWorld-en-v2;CERNCourier-en;FD-en-v2;Vogue-en |

The cases describe visible evidence and plausible visible causes only; they do not claim access to unrecorded upstream internal state.

## Single-arm conclusion boundary

This rev.11 run contains only `gpt4o_terms` with model `gpt-4o`. No historical translation was read, inventoried, or compared for this aggregation. Accordingly, the report provides no paired delta, baseline ranking, cross-system comparison, or causal claim.

## Data failures and coverage

All 12 translation PDFs completed, but some metric items lack uniquely recoverable tracking, reading-order anchors, term spans, or layout mappings. Those limitations are reported through `NOT_EVALUABLE` and coverage in `coverage_and_failures.csv`, never as numeric zero. `N_A_NO_CASE` denotes an empty frozen denominator, while `N_A_UNSUPPORTED` denotes an absent upstream capability.
