# NEA GPT-5.6 Sol multimodal trial-reading comparison

This blind comparison measures the first-read experience of an ordinary target-language magazine reader. It uses a GPT-5.6 Sol multimodal judge with two independent order-swapped reviews. Candidate identity was fixed within each publication and reversed between R1 and R2.

Source-only boundary annotators inspected source page images and non-authoritative ArticleIR/chain/page-kind machine hints. They labeled reading pages and adjacent boundaries before translated candidates were reviewed. Normal page endings and natural continuation were protected from page-level penalties; continuity was scored only on the later page of a `same_article` boundary.

## Corpus and primary scores

- Input: 24 pages; 24 scorable; 0 not scorable.
- VTR-Page project/baseline/delta: 3.625000 / 3.541667 / 0.083333.
- Page win/tie/loss: 16 / 1 / 7.
- VTR-Flow project/baseline/delta: 4.541667 / 4.729167 / -0.187500.
- Flow win/tie/loss: 0 / 14 / 2; valid boundaries 16; N/A 7 ({"new_article_or_section": 7}).
- Order-swap instability: 19/24 (0.791667).
- Adjudication: 24/24 pages (1.000000).

## Page dimensions

| dimension | project | baseline | delta |
|---|---:|---:|---:|
| legibility_comfort | 3.916667 | 3.875000 | 0.041667 |
| navigation_reading_order | 3.583333 | 3.750000 | -0.166667 |
| local_language_readability | 3.583333 | 3.250000 | 0.333333 |
| editorial_integration | 3.708333 | 3.708333 | 0.000000 |
| overall_readability | 3.625000 | 3.541667 | 0.083333 |

## Results by publication

| document | direction | pages | VTR-Page P/B/delta | VTR-Flow P/B/delta | page W/T/L |
|---|---|---:|---|---|---|
| NEA_Arts-whole-en | en-zh | 24 | 3.625000 / 3.541667 / 0.083333 | 4.541667 / 4.729167 / -0.187500 | 16 / 1 / 7 |

## N/A, uncertainty, and observable evidence

Source-only labels retained 0 unclear pages and 0 unclear adjacent boundaries. These continuity boundaries remain N/A and are never forced to a verdict.

- `NEA_Arts-whole-en` page 1: {"baseline": ["页顶出现一行深色文件名/路径样文字，封面下半部又有英文词、中文碎片和红色描边多重碰撞。", "中文副题尚可读，但主标题层级被重叠字形破坏，视线难以确定标题顺序。"], "project": ["白色刊名与中文期号清楚，但下半部超大英文词与“在／和”互相叠压，封面标题阅读受阻。", "中文副题“艺术的治愈力量”完整可辨，主图与刊名仍形成明确封面入口。"]}
- `NEA_Arts-whole-en` page 2: {"baseline": ["三栏结构和目录数字清楚，正文段落也没有遮挡或裁切。", "目录与工作人员栏混入PALOMA LOSADA、MICHAEL GALLANT、Don Ball等英文姓名，中文阅读节奏略受打断。"], "project": ["目录、前言和右侧机构信息分区清楚，字号与留白足以连续阅读。", "作者和工作人员姓名采用中文音译，正文段落连贯，仅右栏较密。"]}
- `NEA_Arts-whole-en` page 3: {"baseline": ["照片与底部双栏正文清楚，正文没有裁切。", "巨大中文“治疗的选择”压在英文HEALING字样上，标题字母被拆散，虽然副题较完整但主标题难扫读。"], "project": ["照片、导语与双栏正文均可辨，正文行距舒适。", "主标题处“O／选择为／H／HEALING”多层交叠，副题还出现“项目项目概览”的重复，标题入口混乱。"]}

## Limitations

GPT-5.6 Sol is a black-box multimodal judge, and recognition of small Chinese type can still affect judgments. This result measures target-reader trial-reading experience. MQM, terminology evaluation, and deterministic layout metrics continue to perform their distinct measurement roles and were not shown to readers. NEA and nuclear each contain one publication and therefore support only descriptive single-publication comparisons; neither is combined with T5 or with the other single-publication group.
