# nuclear GPT-5.6 Sol multimodal trial-reading comparison

This blind comparison measures the first-read experience of an ordinary target-language magazine reader. It uses a GPT-5.6 Sol multimodal judge with two independent order-swapped reviews. Candidate identity was fixed within each publication and reversed between R1 and R2.

Source-only boundary annotators inspected source page images and non-authoritative ArticleIR/chain/page-kind machine hints. They labeled reading pages and adjacent boundaries before translated candidates were reviewed. Normal page endings and natural continuation were protected from page-level penalties; continuity was scored only on the later page of a `same_article` boundary.

## Corpus and primary scores

- Input: 36 pages; 35 scorable; 1 not scorable.
- VTR-Page project/baseline/delta: 4.085714 / 2.971429 / 1.114286.
- Page win/tie/loss: 28 / 7 / 0.
- VTR-Flow project/baseline/delta: 4.461538 / 4.205128 / 0.256410.
- Flow win/tie/loss: 3 / 10 / 0; valid boundaries 13; N/A 22 ({"new_article_or_section": 20, "non_reading_or_blank": 2}).
- Order-swap instability: 12/35 (0.342857).
- Adjudication: 35/36 pages (0.972222).

## Page dimensions

| dimension | project | baseline | delta |
|---|---:|---:|---:|
| legibility_comfort | 4.114286 | 3.571429 | 0.542857 |
| navigation_reading_order | 4.114286 | 3.628571 | 0.485714 |
| local_language_readability | 3.742857 | 2.771429 | 0.971429 |
| editorial_integration | 4.142857 | 3.628571 | 0.514286 |
| overall_readability | 4.085714 | 2.971429 | 1.114286 |

## Results by publication

| document | direction | pages | VTR-Page P/B/delta | VTR-Flow P/B/delta | page W/T/L |
|---|---|---:|---|---|---|
| nuclear-fuel-cycle-bulletin-zh | zh-en | 36 | 4.085714 / 2.971429 / 1.114286 | 4.461538 / 4.205128 / 0.256410 | 28 / 7 / 0 |

## N/A, uncertainty, and observable evidence

Source-only labels retained 0 unclear pages and 0 unclear adjacent boundaries. These continuity boundaries remain N/A and are never forced to a verdict.

- `nuclear-fuel-cycle-bulletin-zh` page 1: {"baseline": ["The cover image and large blue-magenta title remain crisp and immediately navigable.", "A Chinese repository notice and Chinese issue text remain visible, and the all-lowercase cover title makes the English edition feel unfinished."], "project": ["The cover image and large title are crisp, high contrast, and immediately navigable.", "The Title Case English headline and clean subtitle read naturally; only tiny Chinese issue text remains at the edge."]}
- `nuclear-fuel-cycle-bulletin-zh` page 2: {"baseline": ["The quiz, three thumbnail captions, and two-column contents are readable, but repeated dots and small crowded entries slow scanning.", "A Chinese parenthetical remains in the contents area, while most surrounding English is understandable."], "project": ["The quiz, thumbnails, and contents columns are cleanly separated and easy to scan.", "English headings and entries are generally natural, with only a small Chinese parenthetical remaining."]}
- `nuclear-fuel-cycle-bulletin-zh` page 3: {"baseline": ["The portrait sidebar is integrated cleanly, but the dense two-column body has awkwardly split lines such as 'the the/me'.", "The opening contains visible Chinese text and phrases such as '2026 year 10 month', making continuous English reading difficult."], "project": ["The heading, byline, portrait sidebar, and two-column article have a clear finished-magazine hierarchy.", "The opening and body are coherent English with only minor mechanical date phrasing."]}

## Limitations

GPT-5.6 Sol is a black-box multimodal judge, and recognition of small Chinese type can still affect judgments. This result measures target-reader trial-reading experience. MQM, terminology evaluation, and deterministic layout metrics continue to perform their distinct measurement roles and were not shown to readers. NEA and nuclear each contain one publication and therefore support only descriptive single-publication comparisons; neither is combined with T5 or with the other single-publication group.
