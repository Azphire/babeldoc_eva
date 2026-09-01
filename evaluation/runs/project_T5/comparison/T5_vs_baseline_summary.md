# T5 vs baseline 配对汇总

仅比较相同文档、相同页面和同定义指标；Overlap/Alignment 越低越好，fixed IoU/page_visual 越高越好。

| document | metric | win | tie | loss | N/A |
|---|---|---:|---:|---:|---:|
| ABB-zh | alignment | 6 | 0 | 3 | 0 |
| ABB-zh | fixed_iou | 0 | 8 | 0 | 1 |
| ABB-zh | overlap | 4 | 3 | 2 | 0 |
| ABB-zh | page_visual | 2 | 5 | 2 | 0 |
| ALL | alignment | 41 | 2 | 41 | 1 |
| ALL | fixed_iou | 0 | 74 | 1 | 10 |
| ALL | overlap | 33 | 14 | 38 | 0 |
| ALL | page_visual | 9 | 66 | 10 | 0 |
| AramcoWorld-en-v2 | alignment | 4 | 0 | 5 | 0 |
| AramcoWorld-en-v2 | fixed_iou | 0 | 8 | 1 | 0 |
| AramcoWorld-en-v2 | overlap | 4 | 0 | 5 | 0 |
| AramcoWorld-en-v2 | page_visual | 1 | 8 | 0 | 0 |
| CERNCourier-en | alignment | 3 | 0 | 1 | 0 |
| CERNCourier-en | fixed_iou | 0 | 4 | 0 | 0 |
| CERNCourier-en | overlap | 3 | 0 | 1 | 0 |
| CERNCourier-en | page_visual | 0 | 3 | 1 | 0 |
| Courier-en | alignment | 6 | 0 | 2 | 0 |
| Courier-en | fixed_iou | 0 | 5 | 0 | 3 |
| Courier-en | overlap | 3 | 2 | 3 | 0 |
| Courier-en | page_visual | 1 | 6 | 1 | 0 |
| Courier-zh | alignment | 1 | 0 | 7 | 0 |
| Courier-zh | fixed_iou | 0 | 5 | 0 | 3 |
| Courier-zh | overlap | 4 | 0 | 4 | 0 |
| Courier-zh | page_visual | 1 | 6 | 1 | 0 |
| FD-en-v2 | alignment | 5 | 0 | 4 | 0 |
| FD-en-v2 | fixed_iou | 0 | 9 | 0 | 0 |
| FD-en-v2 | overlap | 2 | 3 | 4 | 0 |
| FD-en-v2 | page_visual | 0 | 8 | 1 | 0 |
| HuaweiTech-zh | alignment | 3 | 0 | 3 | 0 |
| HuaweiTech-zh | fixed_iou | 0 | 5 | 0 | 1 |
| HuaweiTech-zh | overlap | 3 | 0 | 3 | 0 |
| HuaweiTech-zh | page_visual | 1 | 5 | 0 | 0 |
| ITU-zh | alignment | 6 | 0 | 2 | 0 |
| ITU-zh | fixed_iou | 0 | 8 | 0 | 0 |
| ITU-zh | overlap | 4 | 1 | 3 | 0 |
| ITU-zh | page_visual | 1 | 6 | 1 | 0 |
| Vogue-en | alignment | 1 | 1 | 0 | 1 |
| Vogue-en | fixed_iou | 0 | 3 | 0 | 0 |
| Vogue-en | overlap | 0 | 2 | 1 | 0 |
| Vogue-en | page_visual | 0 | 3 | 0 | 0 |
| WIPO-zh | alignment | 2 | 1 | 3 | 0 |
| WIPO-zh | fixed_iou | 0 | 6 | 0 | 0 |
| WIPO-zh | overlap | 1 | 2 | 3 | 0 |
| WIPO-zh | page_visual | 0 | 4 | 2 | 0 |
| bull-zh | alignment | 2 | 0 | 7 | 0 |
| bull-zh | fixed_iou | 0 | 8 | 0 | 1 |
| bull-zh | overlap | 4 | 1 | 4 | 0 |
| bull-zh | page_visual | 1 | 7 | 1 | 0 |
| fd-zh | alignment | 2 | 0 | 4 | 0 |
| fd-zh | fixed_iou | 0 | 5 | 0 | 1 |
| fd-zh | overlap | 1 | 0 | 5 | 0 |
| fd-zh | page_visual | 1 | 5 | 0 | 0 |

同接缝 MQM 的逐条与汇总差值见 `../baseline_same_seams/mqm_paired_comparison.md`。
project-only ArticleIR、decision、classification、typography、drop-cap 与 repair 指标不制造 baseline 差值。
