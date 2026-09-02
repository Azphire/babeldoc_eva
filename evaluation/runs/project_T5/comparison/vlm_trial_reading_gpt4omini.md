# T5 GPT-5.6 Sol multimodal trial-reading comparison

This blind comparison measures the first-read experience of an ordinary target-language magazine reader. It uses a GPT-5.6 Sol multimodal judge with two independent order-swapped reviews. Candidate identity was fixed within each publication and reversed between R1 and R2.

Source-only boundary annotators inspected source page images and non-authoritative ArticleIR/chain/page-kind machine hints. They labeled reading pages and adjacent boundaries before translated candidates were reviewed. Normal page endings and natural continuation were protected from page-level penalties; continuity was scored only on the later page of a `same_article` boundary.

## Corpus and primary scores

- Input: 85 pages; 85 scorable; 0 not scorable.
- VTR-Page project/baseline/delta: 3.964706 / 3.117647 / 0.847059.
- Page win/tie/loss: 64 / 12 / 9.
- VTR-Flow project/baseline/delta: 4.456522 / 3.688406 / 0.768116.
- Flow win/tie/loss: 8 / 13 / 2; valid boundaries 23; N/A 50 ({"new_article_or_section": 50}).
- Order-swap instability: 22/85 (0.258824).
- Adjudication: 82/85 pages (0.964706).

## Page dimensions

| dimension | project | baseline | delta |
|---|---:|---:|---:|
| legibility_comfort | 4.152941 | 3.435294 | 0.717647 |
| navigation_reading_order | 3.976471 | 3.329412 | 0.647059 |
| local_language_readability | 3.764706 | 2.823529 | 0.941176 |
| editorial_integration | 4.176471 | 3.282353 | 0.894118 |
| overall_readability | 3.964706 | 3.117647 | 0.847059 |

## Results by publication

| document | direction | pages | VTR-Page P/B/delta | VTR-Flow P/B/delta | page W/T/L |
|---|---|---:|---|---|---|
| ABB-zh | zh-en | 9 | 4.222222 / 2.666667 / 1.555556 | 4.000000 / 4.000000 / 0.000000 | 8 / 1 / 0 |
| AramcoWorld-en-v2 | en-zh | 9 | 4.111111 / 3.444444 / 0.666667 | 5.000000 / 3.500000 / 1.500000 | 5 / 3 / 1 |
| CERNCourier-en | en-zh | 4 | 3.250000 / 3.500000 / -0.250000 | N/A / N/A / N/A | 1 / 1 / 2 |
| Courier-en | en-zh | 8 | 3.875000 / 3.500000 / 0.375000 | 4.777778 / 3.666667 / 1.111111 | 5 / 2 / 1 |
| Courier-zh | zh-en | 8 | 3.500000 / 2.750000 / 0.750000 | 4.000000 / 2.333333 / 1.666667 | 7 / 0 / 1 |
| FD-en-v2 | en-zh | 9 | 4.000000 / 3.555556 / 0.444444 | 4.000000 / 4.000000 / 0.000000 | 6 / 1 / 2 |
| HuaweiTech-zh | zh-en | 6 | 4.166667 / 3.333333 / 0.833333 | 5.000000 / 4.000000 / 1.000000 | 6 / 0 / 0 |
| ITU-zh | zh-en | 8 | 4.375000 / 3.375000 / 1.000000 | 4.888889 / 4.888889 / 0.000000 | 7 / 1 / 0 |
| Vogue-en | en-zh | 3 | 3.000000 / 2.666667 / 0.333333 | N/A / N/A / N/A | 1 / 1 / 1 |
| WIPO-zh | zh-en | 6 | 4.833333 / 3.000000 / 1.833333 | 4.875000 / 2.541667 / 2.333333 | 5 / 1 / 0 |
| bull-zh | zh-en | 9 | 3.666667 / 2.888889 / 0.777778 | 4.000000 / 4.666667 / -0.666667 | 7 / 1 / 1 |
| fd-zh | zh-en | 6 | 3.833333 / 2.500000 / 1.333333 | 3.500000 / 4.500000 / -1.000000 | 6 / 0 / 0 |

## T5 atomic micro-averages by direction

The direction rows average atomic pages and valid atomic `same_article` boundaries directly; publication means are not averaged.

| direction | pages | VTR-Page P/B/delta | valid flow | VTR-Flow P/B/delta |
|---|---:|---|---:|---|
| en-zh | 33 | 3.818182 / 3.424242 / 0.393939 | 6 | 4.722222 / 3.666667 / 1.055556 |
| zh-en | 52 | 4.057692 / 2.923077 / 1.134615 | 17 | 4.362745 / 3.696078 / 0.666667 |

## N/A, uncertainty, and observable evidence

Source-only labels retained 0 unclear pages and 0 unclear adjacent boundaries. These continuity boundaries remain N/A and are never forced to a verdict.

- `ABB-zh` page 1: {"baseline": ["A huge Chinese title replaces the expected English cover title, and a long Chinese BabelDOC notice runs across the top margin.", "The remaining ABB masthead, photographs, and English section key stay clear, but the added top line and language mismatch disrupt the cover hierarchy."], "project": ["The large English title 'Comment' and red 'innovation' label are crisp, widely spaced, and immediately readable.", "The three photographs, page numbers, ABB masthead, and section-range key form a balanced, finished cover."]}
- `ABB-zh` page 2: {"baseline": ["The image grid and page numbers remain clear, but the lower-left teaser is a prominent Chinese phrase amid otherwise English labels.", "Capitalization and wording vary between 'Selected Innovation Stories', 'Advanced filters', and the Chinese protection label."], "project": ["Three image-led story teasers are separated by generous whitespace and paired with clearly placed page numbers 06, 30, and 62.", "All teaser labels are English; only the lower-case styling of labels such as 'advanced filter' feels slightly less polished."]}
- `ABB-zh` page 3: {"baseline": ["Chinese section headings and footer labels are mixed with English entries on an English-target page.", "Multiple contents entries run together without clear line separation, including the optimization list and the page-79 items, which makes scanning destinations difficult."], "project": ["The contents page has a clear two-column structure, bold section headings, red dividers, and readable page numbers.", "Several long entries wrap unevenly and the two explanatory blocks at the bottom are very small, but the English hierarchy remains understandable."]}

## Limitations

GPT-5.6 Sol is a black-box multimodal judge, and recognition of small Chinese type can still affect judgments. This result measures target-reader trial-reading experience. MQM, terminology evaluation, and deterministic layout metrics continue to perform their distinct measurement roles and were not shown to readers. NEA and nuclear each contain one publication and therefore support only descriptive single-publication comparisons; neither is combined with T5 or with the other single-publication group.
