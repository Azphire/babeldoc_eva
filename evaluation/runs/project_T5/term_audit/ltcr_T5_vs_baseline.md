# T5 vs baseline cross-page LTCR

LTCR below measures only equality of observed target spans across frozen cross-page source-occurrence pairs. Prescribed-target compliance is reported separately.

## Document micro results

| document | direction | frozen | T5 scorable | T5 LTCR | baseline scorable | baseline LTCR | paired | paired delta | W/T/L |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ABB-zh | ZH_TO_EN | 38 | 38 | 1.000000 | 26 | 0.769231 | 26 | 0.230769 | 6/20/0 |
| AramcoWorld-en-v2 | EN_TO_ZH | 7 | 5 | 1.000000 | 5 | 0.400000 | 4 | 0.750000 | 3/1/0 |
| CERNCourier-en | EN_TO_ZH | 44 | 4 | 0.750000 | 28 | 0.250000 | 4 | 0.000000 | 0/4/0 |
| Courier-en | EN_TO_ZH | 13 | 10 | 0.900000 | 13 | 0.769231 | 10 | -0.100000 | 0/9/1 |
| Courier-zh | ZH_TO_EN | 0 | 0 | N/A | 0 | N/A | 0 | N/A | 0/0/0 |
| FD-en-v2 | EN_TO_ZH | 38 | 38 | 1.000000 | 38 | 1.000000 | 38 | 0.000000 | 0/38/0 |
| HuaweiTech-zh | ZH_TO_EN | 74 | 52 | 0.788462 | 63 | 0.825397 | 41 | 0.000000 | 0/41/0 |
| ITU-zh | ZH_TO_EN | 268 | 226 | 0.907080 | 162 | 0.975309 | 146 | -0.089041 | 4/125/17 |
| Vogue-en | EN_TO_ZH | 0 | 0 | N/A | 0 | N/A | 0 | N/A | 0/0/0 |
| WIPO-zh | ZH_TO_EN | 14 | 14 | 0.714286 | 10 | 0.900000 | 10 | -0.300000 | 1/5/4 |
| bull-zh | ZH_TO_EN | 480 | 462 | 0.541126 | 408 | 0.620098 | 408 | -0.085784 | 70/233/105 |
| fd-zh | ZH_TO_EN | 33 | 33 | 0.424242 | 28 | 0.785714 | 28 | -0.392857 | 0/17/11 |

## Corpus

Frozen pairs: 1009; T5 scorable 882 (coverage 0.874133, LTCR 0.695011); baseline scorable 781 (coverage 0.774034, LTCR 0.731114).

Paired intersection: 715 pairs; T5 LTCR 0.662937; baseline LTCR 0.738462; delta -0.075524; W/T/L 84/493/138.

## ABB-zh

### ABB 评论 -> ABB Review

Source pages: 2;3;4;5;6;8; status: SCORED; frozen pairs: 38; paired delta: 0.230769.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:ABB-zh:e20dcbf91c00:occurrence:0001 | 2 | ABB Review / ALIGNED / STRICT_LITERAL | ABB Review / ALIGNED / STRICT_LITERAL |
| term:ABB-zh:e20dcbf91c00:occurrence:0002 | 3 | ABB Review / ALIGNED / A_B_C_REVIEW | ABB Review / ALIGNED / A_B_C_REVIEW |
| term:ABB-zh:e20dcbf91c00:occurrence:0003 | 3 | ABB Review / ALIGNED / A_B_C_REVIEW | ABB Review / ALIGNED / A_B_C_REVIEW |
| term:ABB-zh:e20dcbf91c00:occurrence:0004 | 3 | ABB Review / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:ABB-zh:e20dcbf91c00:occurrence:0005 | 3 | ABB Review / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:ABB-zh:e20dcbf91c00:occurrence:0006 | 4 | ABB Review / ALIGNED / STRICT_LITERAL | ABB Review / ALIGNED / A_B_C_REVIEW |
| term:ABB-zh:e20dcbf91c00:occurrence:0007 | 5 | ABB Review / ALIGNED / STRICT_LITERAL | ABB Review / ALIGNED / STRICT_LITERAL |
| term:ABB-zh:e20dcbf91c00:occurrence:0008 | 6 | ABB Review / ALIGNED / A_B_C_REVIEW | ABB Review / ALIGNED / STRICT_LITERAL |
| term:ABB-zh:e20dcbf91c00:occurrence:0009 | 8 | ABB Review / ALIGNED / A_B_C_REVIEW | ABB Review / ALIGNED / A_B_C_REVIEW |
| term:ABB-zh:e20dcbf91c00:occurrence:0010 | 8 | ABB Review / ALIGNED / A_B_C_REVIEW | this issue of ABB Review / ALIGNED / A_B_C_REVIEW |

T5 38/38 (coverage 1.000000); baseline 20/26 (coverage 0.684211); paired W/T/L 6/20/0.

## AramcoWorld-en-v2

### Hagia Sophia -> 圣索菲亚大教堂

Source pages: 8; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:AramcoWorld-en-v2:2d4f7cec053a:occurrence:0001 | 8 | 圣索菲亚大教堂 / ALIGNED / STRICT_LITERAL | 圣索菲亚大教堂 / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### ADIL ZHAN ANAY -> 阿迪勒赞·阿奈

Source pages: none; status: N_A_ZERO_SOURCE_OCCURRENCE; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### Al Juhani -> 阿尔·朱哈尼

Source pages: 5;7; status: SCORED; frozen pairs: 6; paired delta: 1.000000.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:AramcoWorld-en-v2:53bc5c2728d3:occurrence:0001 | 5 | 阿尔·朱哈尼 / ALIGNED / A_B_C_REVIEW | Al Juhani / ALIGNED / A_B_C_REVIEW |
| term:AramcoWorld-en-v2:53bc5c2728d3:occurrence:0002 | 5 | 阿尔·朱哈尼 / ALIGNED / A_B_C_REVIEW | Al Juhani / ALIGNED / A_B_C_REVIEW |
| term:AramcoWorld-en-v2:53bc5c2728d3:occurrence:0003 | 5 | 阿尔·朱哈尼 / ALIGNED / A_B_C_REVIEW | Al Juhani / ALIGNED / A_B_C_REVIEW |
| term:AramcoWorld-en-v2:53bc5c2728d3:occurrence:0004 | 5 | N/A / NOT_SCORABLE / A_B_C_REVIEW | 阿尔·朱哈尼 / ALIGNED / A_B_C_REVIEW |
| term:AramcoWorld-en-v2:53bc5c2728d3:occurrence:0005 | 5 | 阿尔·朱哈尼 / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:AramcoWorld-en-v2:53bc5c2728d3:occurrence:0006 | 5 | N/A / NOT_SCORABLE / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:AramcoWorld-en-v2:53bc5c2728d3:occurrence:0007 | 7 | 阿尔·朱哈尼 / ALIGNED / STRICT_LITERAL | 阿尔·朱哈尼 / ALIGNED / A_B_C_REVIEW |

T5 4/4 (coverage 0.666667); baseline 1/4 (coverage 0.666667); paired W/T/L 3/0/0.

### B A K H O D I R B A LTAY E V -> 巴霍迪尔·巴尔塔耶夫

Source pages: none; status: N_A_ZERO_SOURCE_OCCURRENCE; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### David S. Powers -> 大卫·S·鲍尔斯

Source pages: 9; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:AramcoWorld-en-v2:84eac5f425b2:occurrence:0001 | 9 | 大卫·S·鲍尔斯 / ALIGNED / STRICT_LITERAL | David S. Powers / ALIGNED / A_B_C_REVIEW |
| term:AramcoWorld-en-v2:84eac5f425b2:occurrence:0002 | 9 | 大卫·S·鲍尔斯 / ALIGNED / STRICT_LITERAL | David S. Powers / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### Islamic Ecumene -> 伊斯兰普世文明圈

Source pages: 9; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:AramcoWorld-en-v2:bd69a6ddc041:occurrence:0001 | 9 | 伊斯兰普世文明圈 / ALIGNED / A_B_C_REVIEW | 伊斯兰世界 / ALIGNED / A_B_C_REVIEW |
| term:AramcoWorld-en-v2:bd69a6ddc041:occurrence:0002 | 9 | 伊斯兰普世文明圈 / ALIGNED / A_B_C_REVIEW | 伊斯兰世界 / ALIGNED / A_B_C_REVIEW |
| term:AramcoWorld-en-v2:bd69a6ddc041:occurrence:0003 | 9 | 伊斯兰普世文明圈 / ALIGNED / A_B_C_REVIEW | 伊斯兰世界 / ALIGNED / A_B_C_REVIEW |
| term:AramcoWorld-en-v2:bd69a6ddc041:occurrence:0004 | 9 | 伊斯兰普世文明圈 / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### Registan -> 雷吉斯坦

Source pages: 3;4; status: SCORED; frozen pairs: 1; paired delta: 0.000000.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:AramcoWorld-en-v2:c64b6e0ee0fb:occurrence:0001 | 3 | 雷吉斯坦 / ALIGNED / STRICT_LITERAL | 列吉斯坦 / ALIGNED / A_B_C_REVIEW |
| term:AramcoWorld-en-v2:c64b6e0ee0fb:occurrence:0002 | 4 | 雷吉斯坦 / ALIGNED / STRICT_LITERAL | 列吉斯坦 / ALIGNED / A_B_C_REVIEW |

T5 1/1 (coverage 1.000000); baseline 1/1 (coverage 1.000000); paired W/T/L 0/1/0.

### The Hejaz Railway -> 希贾兹铁路

Source pages: 6; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:AramcoWorld-en-v2:c818b467c700:occurrence:0001 | 6 | 希贾兹铁路 / ALIGNED / STRICT_LITERAL | 《The Hejaz Railway》 / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### Eric Tagliacozzo -> 埃里克·塔利亚科佐

Source pages: 9; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:AramcoWorld-en-v2:d3939f703aa2:occurrence:0001 | 9 | 埃里克·塔利亚科佐 / ALIGNED / A_B_C_REVIEW | Eric Tagliacozzo / ALIGNED / A_B_C_REVIEW |
| term:AramcoWorld-en-v2:d3939f703aa2:occurrence:0002 | 9 | 埃里克·塔利亚科佐 / ALIGNED / A_B_C_REVIEW | Eric Tagliacozzo / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### Bear & Company -> Bear & Company

Source pages: 8; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:AramcoWorld-en-v2:f44c026c9dd0:occurrence:0001 | 8 | Bear & Company / ALIGNED / STRICT_LITERAL | Bear & Company / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

## CERNCourier-en

### SLAC -> SLAC国家加速器实验室

Source pages: 4; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:CERNCourier-en:0ede38339e19:occurrence:0001 | 4 | SLAC国家加速器实验室 / ALIGNED / A_B_C_REVIEW | SLAC / ALIGNED / A_B_C_REVIEW |
| term:CERNCourier-en:0ede38339e19:occurrence:0002 | 4 | SLAC国家加速器实验室 / ALIGNED / A_B_C_REVIEW | SLAC / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### Hanna Dahl -> 汉娜·达尔

Source pages: 2; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:CERNCourier-en:124885912c03:occurrence:0001 | 2 | 汉娜·达尔 / ALIGNED / A_B_C_REVIEW | Hanna Dahl / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### Tonia Batten -> 托尼娅·巴滕

Source pages: 2; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:CERNCourier-en:145ef13f3380:occurrence:0001 | 2 | 托尼娅·巴滕 / ALIGNED / A_B_C_REVIEW | Tonia Batten / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### quark–gluon plasma -> 夸克-胶子等离子体

Source pages: 4; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:CERNCourier-en:21c4ad1a7c4e:occurrence:0001 | 4 | 夸克-胶子等离子体 / ALIGNED / A_B_C_REVIEW | 夸克-胶子等离子体 / ALIGNED / STRICT_LITERAL |
| term:CERNCourier-en:21c4ad1a7c4e:occurrence:0002 | 4 | 夸克-胶子等离子体 / ALIGNED / A_B_C_REVIEW | 夸克-胶子等离子体 / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### Chloe Beaumier-Martin -> 克洛伊·博米耶-马丁

Source pages: 2; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:CERNCourier-en:4529d5949590:occurrence:0001 | 2 | 克洛伊·博米耶-马丁 / ALIGNED / A_B_C_REVIEW | Chloe Beaumier-Martin / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### Barbara Storaci -> 芭芭拉·斯托拉奇

Source pages: 2; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:CERNCourier-en:4e622309b561:occurrence:0001 | 2 | 芭芭拉·斯托拉奇 / ALIGNED / A_B_C_REVIEW | Barbara Storaci / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### Davide De Biasio -> 达维德·德·比亚西奥

Source pages: 1; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:CERNCourier-en:5615e3bd09df:occurrence:0001 | 1 | 达维德·德·比亚西奥 / ALIGNED / STRICT_LITERAL | DAVIDE DE BIASIO / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### Tiffany Angus -> 蒂芙尼·安格斯

Source pages: 2; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:CERNCourier-en:79318eb97cc6:occurrence:0001 | 2 | 蒂芙尼·安格斯 / ALIGNED / A_B_C_REVIEW | Tiffany Angus / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### CERNCOURIER -> CERNCOURIER

Source pages: 1;2;3;4; status: SCORED; frozen pairs: 44; paired delta: 0.000000.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:CERNCourier-en:b82236c6b0d5:occurrence:0001 | 1 | CERNCOURIER / ALIGNED / A_B_C_REVIEW | CERN快报 / ALIGNED / A_B_C_REVIEW |
| term:CERNCourier-en:b82236c6b0d5:occurrence:0002 | 1 | CERNCOURIER / ALIGNED / A_B_C_REVIEW | CERN快报 / ALIGNED / A_B_C_REVIEW |
| term:CERNCourier-en:b82236c6b0d5:occurrence:0003 | 1 | CERNCOURIER / ALIGNED / A_B_C_REVIEW | CERN快报 / ALIGNED / A_B_C_REVIEW |
| term:CERNCourier-en:b82236c6b0d5:occurrence:0004 | 1 | CERN快报 / ALIGNED / A_B_C_REVIEW | cerncourier.com / ALIGNED / A_B_C_REVIEW |
| term:CERNCourier-en:b82236c6b0d5:occurrence:0005 | 2 | CERNCOURIER / ALIGNED / A_B_C_REVIEW | CERN快报 / ALIGNED / A_B_C_REVIEW |
| term:CERNCourier-en:b82236c6b0d5:occurrence:0006 | 2 | N/A / NOT_SCORABLE / A_B_C_REVIEW | CERNCOURIER / ALIGNED / STRICT_LITERAL |
| term:CERNCourier-en:b82236c6b0d5:occurrence:0007 | 3 | N/A / NOT_SCORABLE / A_B_C_REVIEW | CERNCOURIER / ALIGNED / STRICT_LITERAL |
| term:CERNCourier-en:b82236c6b0d5:occurrence:0008 | 3 | N/A / NOT_SCORABLE / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:CERNCourier-en:b82236c6b0d5:occurrence:0009 | 4 | N/A / NOT_SCORABLE / A_B_C_REVIEW | cerncourier.com / ALIGNED / A_B_C_REVIEW |
| term:CERNCourier-en:b82236c6b0d5:occurrence:0010 | 4 | N/A / NOT_SCORABLE / A_B_C_REVIEW | CERNCOURIER / ALIGNED / STRICT_LITERAL |
| term:CERNCourier-en:b82236c6b0d5:occurrence:0011 | 4 | N/A / NOT_SCORABLE / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |

T5 3/4 (coverage 0.090909); baseline 7/28 (coverage 0.636364); paired W/T/L 0/4/0.

### Paul Dirksen -> 保罗·德克森

Source pages: 2; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:CERNCourier-en:bf3fa328c0cd:occurrence:0001 | 2 | 保罗·德克森 / ALIGNED / A_B_C_REVIEW | Paul Dirksen / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### HERA -> HERA

Source pages: 4; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:CERNCourier-en:c7bd0733df86:occurrence:0001 | 4 | HERA / ALIGNED / A_B_C_REVIEW | HERA / ALIGNED / A_B_C_REVIEW |
| term:CERNCourier-en:c7bd0733df86:occurrence:0002 | 4 | HERA / ALIGNED / A_B_C_REVIEW | HERA / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### Marco Marchetto -> 马尔科·马尔凯托

Source pages: 2; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:CERNCourier-en:cc2ba6bd4724:occurrence:0001 | 2 | 马尔科·马尔凯托 / ALIGNED / A_B_C_REVIEW | Marco Marchetto / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### ERNCOURIER -> ERNCOURIER

Source pages: none; status: N_A_ZERO_SOURCE_OCCURRENCE; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### ISABELLE -> ISABELLE

Source pages: 4; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:CERNCourier-en:fa88de024364:occurrence:0001 | 4 | ISABELLE / ALIGNED / A_B_C_REVIEW | ISABELLE / ALIGNED / A_B_C_REVIEW |
| term:CERNCourier-en:fa88de024364:occurrence:0002 | 4 | ISABELLE / ALIGNED / A_B_C_REVIEW | ISABELLE / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

## Courier-en

### The UNESCO Courier -> 联合国教科文组织《信使》

Source pages: 2;4;6;7; status: SCORED; frozen pairs: 9; paired delta: 0.000000.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:Courier-en:112e584f7651:occurrence:0001 | 2 | 联合国教科文组织《信使》 / ALIGNED / STRICT_LITERAL | 联合国教科文组织《信使》 / ALIGNED / STRICT_LITERAL |
| term:Courier-en:112e584f7651:occurrence:0002 | 4 | 联合国教科文组织《信使》 / ALIGNED / STRICT_LITERAL | 联合国教科文组织《信使》 / ALIGNED / STRICT_LITERAL |
| term:Courier-en:112e584f7651:occurrence:0003 | 6 | 联合国教科文组织《信使》 / ALIGNED / STRICT_LITERAL | 联合国教科文组织《信使》 / ALIGNED / STRICT_LITERAL |
| term:Courier-en:112e584f7651:occurrence:0004 | 6 | N/A / OMITTED / A_B_C_REVIEW | The UNESCO Courier / ALIGNED / A_B_C_REVIEW |
| term:Courier-en:112e584f7651:occurrence:0005 | 7 | 联合国教科文组织《信使》 / ALIGNED / STRICT_LITERAL | 联合国教科文组织《信使》 / ALIGNED / STRICT_LITERAL |

T5 6/6 (coverage 0.666667); baseline 6/9 (coverage 1.000000); paired W/T/L 0/6/0.

### Anna Ruohonen -> 安娜·罗霍宁

Source pages: 1; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:Courier-en:1c4bef8cc9d6:occurrence:0001 | 1 | 安娜·罗霍宁 / ALIGNED / A_B_C_REVIEW | 安娜·罗霍宁 / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### Du Junzhi -> 杜俊志

Source pages: 1; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:Courier-en:2903605d5cdd:occurrence:0001 | 1 | 杜俊志 / ALIGNED / A_B_C_REVIEW | 杜俊志 / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### CourierT H E UNESCO -> 联合国教科文组织《信使》

Source pages: none; status: N_A_ZERO_SOURCE_OCCURRENCE; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### Ora Marek-Martinez -> 奥拉·马雷克-马丁内斯

Source pages: 1; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:Courier-en:301c9e2e3d99:occurrence:0001 | 1 | 奥拉·马雷克-马丁内斯 / ALIGNED / STRICT_LITERAL | 奥拉·马雷克-马丁内斯 / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### Marcelo Silva de Sousa -> 马塞洛·席尔瓦·德·索萨

Source pages: 1;5; status: SCORED; frozen pairs: 1; paired delta: -1.000000.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:Courier-en:53a7493849f6:occurrence:0001 | 1 | 马塞洛·席尔瓦·德·索萨 / ALIGNED / A_B_C_REVIEW | 马塞洛·席尔瓦·德·索萨 / ALIGNED / A_B_C_REVIEW |
| term:Courier-en:53a7493849f6:occurrence:0002 | 5 | 马塞洛·席尔瓦·
德·索萨 / ALIGNED / A_B_C_REVIEW | 马塞洛·席尔瓦·德·索萨 / ALIGNED / A_B_C_REVIEW |

T5 0/1 (coverage 1.000000); baseline 1/1 (coverage 1.000000); paired W/T/L 0/0/1.

### David Jefferson -> 大卫·杰斐逊

Source pages: 1;7; status: SCORED; frozen pairs: 1; paired delta: 0.000000.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:Courier-en:53e8f64ec3cb:occurrence:0001 | 1 | 大卫·杰斐逊 / ALIGNED / STRICT_LITERAL | 大卫·杰斐逊 / ALIGNED / A_B_C_REVIEW |
| term:Courier-en:53e8f64ec3cb:occurrence:0002 | 7 | 大卫·杰斐逊 / ALIGNED / STRICT_LITERAL | 大卫·杰斐逊 / ALIGNED / STRICT_LITERAL |

T5 1/1 (coverage 1.000000); baseline 1/1 (coverage 1.000000); paired W/T/L 0/1/0.

### Sisco Auala -> 西斯科·阿瓦拉

Source pages: 1; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:Courier-en:71a088cbbb82:occurrence:0001 | 1 | 西斯科·阿瓦拉 / ALIGNED / A_B_C_REVIEW | 西斯科·阿瓦拉 / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### Chimamanda Ngozi Adichie -> 奇玛曼达·恩戈兹·阿迪契

Source pages: 1; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:Courier-en:72eb3847e211:occurrence:0001 | 1 | 奇玛曼达·恩戈兹·阿迪契 / ALIGNED / A_B_C_REVIEW | 奇玛曼达·恩戈兹·阿迪契 / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### Jim Al-Khalili -> 吉姆·艾尔-哈利利

Source pages: 1; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:Courier-en:a275eebfefb6:occurrence:0001 | 1 | 吉姆·艾尔-哈利利 / ALIGNED / A_B_C_REVIEW | 吉姆·艾尔-哈利利 / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### Yang Sha -> 杨沙

Source pages: 1; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:Courier-en:aad87d86651b:occurrence:0001 | 1 | 杨沙 / ALIGNED / A_B_C_REVIEW | 杨沙 / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### Lagipoiva Cherelle Jackson -> 拉吉波伊瓦·谢雷尔·杰克逊

Source pages: 1;2; status: SCORED; frozen pairs: 1; paired delta: 0.000000.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:Courier-en:c858fe6a01ee:occurrence:0001 | 1 | 拉吉波伊瓦·谢雷尔·杰克逊 / ALIGNED / STRICT_LITERAL | 拉吉波伊瓦·谢雷尔·杰克逊 / ALIGNED / STRICT_LITERAL |
| term:Courier-en:c858fe6a01ee:occurrence:0002 | 2 | 拉吉波伊瓦·谢雷尔·杰克逊 / ALIGNED / STRICT_LITERAL | 拉吉波伊瓦·谢雷尔·杰克逊 / ALIGNED / STRICT_LITERAL |

T5 1/1 (coverage 1.000000); baseline 1/1 (coverage 1.000000); paired W/T/L 0/1/0.

### Daniel Robinson -> 丹尼尔·罗宾逊

Source pages: 1;7; status: SCORED; frozen pairs: 1; paired delta: 0.000000.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:Courier-en:eb64ce33f160:occurrence:0001 | 1 | 丹尼尔·罗宾逊 / ALIGNED / A_B_C_REVIEW | 丹尼尔·罗宾逊 / ALIGNED / A_B_C_REVIEW |
| term:Courier-en:eb64ce33f160:occurrence:0002 | 7 | 丹尼尔·罗宾逊 / ALIGNED / A_B_C_REVIEW | 丹尼尔·罗宾逊 / ALIGNED / A_B_C_REVIEW |

T5 1/1 (coverage 1.000000); baseline 1/1 (coverage 1.000000); paired W/T/L 0/1/0.

### Katerina Markelova -> 卡特琳娜·马尔可洛娃

Source pages: none; status: N_A_ZERO_SOURCE_OCCURRENCE; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

## FD-en-v2

### S M Ali Abbas -> S·M·阿里·阿巴斯

Source pages: 5; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:FD-en-v2:0d265286889e:occurrence:0001 | 5 | S·M·阿里·阿巴斯 / ALIGNED / A_B_C_REVIEW | S·M·阿里·阿巴斯 / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### Masthead -> 报头

Source pages: 5; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:FD-en-v2:5012b3daf537:occurrence:0001 | 5 | 报头 / ALIGNED / STRICT_LITERAL | 报头 / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### Huong (Vanessa) Le -> 香（凡妮莎）·黎

Source pages: 5; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:FD-en-v2:71ca635ce663:occurrence:0001 | 5 | 香（凡妮莎）·黎 / ALIGNED / A_B_C_REVIEW | 香（凡妮莎）·黎 / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### F&D -> F&D

Source pages: 3;5;6;7;8;9; status: SCORED; frozen pairs: 38; paired delta: 0.000000.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:FD-en-v2:7c527d7acdce:occurrence:0001 | 3 | F&D / ALIGNED / STRICT_LITERAL | F&D / ALIGNED / A_B_C_REVIEW |
| term:FD-en-v2:7c527d7acdce:occurrence:0002 | 5 | F&D / ALIGNED / A_B_C_REVIEW | F&D / ALIGNED / A_B_C_REVIEW |
| term:FD-en-v2:7c527d7acdce:occurrence:0003 | 5 | F&D / ALIGNED / A_B_C_REVIEW | F&D / ALIGNED / A_B_C_REVIEW |
| term:FD-en-v2:7c527d7acdce:occurrence:0004 | 6 | F&D / ALIGNED / STRICT_LITERAL | F&D / ALIGNED / A_B_C_REVIEW |
| term:FD-en-v2:7c527d7acdce:occurrence:0005 | 7 | F&D / ALIGNED / STRICT_LITERAL | F&D / ALIGNED / A_B_C_REVIEW |
| term:FD-en-v2:7c527d7acdce:occurrence:0006 | 8 | F&D / ALIGNED / STRICT_LITERAL | F&D / ALIGNED / A_B_C_REVIEW |
| term:FD-en-v2:7c527d7acdce:occurrence:0007 | 9 | F&D / ALIGNED / A_B_C_REVIEW | F&D / ALIGNED / A_B_C_REVIEW |
| term:FD-en-v2:7c527d7acdce:occurrence:0008 | 9 | F&D / ALIGNED / A_B_C_REVIEW | F&D / ALIGNED / A_B_C_REVIEW |
| term:FD-en-v2:7c527d7acdce:occurrence:0009 | 9 | F&D / ALIGNED / A_B_C_REVIEW | F&D / ALIGNED / A_B_C_REVIEW |
| term:FD-en-v2:7c527d7acdce:occurrence:0010 | 9 | F&D / ALIGNED / A_B_C_REVIEW | F&D / ALIGNED / A_B_C_REVIEW |

T5 38/38 (coverage 1.000000); baseline 38/38 (coverage 1.000000); paired W/T/L 0/38/0.

### 2communiqué -> 二号公报

Source pages: 5; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:FD-en-v2:b697e9845de3:occurrence:0001 | 5 | 二号公报 / ALIGNED / A_B_C_REVIEW | 二号
公报 / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

## HuaweiTech-zh

### 中国电信 -> China Telecom

Source pages: 1;4; status: SCORED; frozen pairs: 1; paired delta: 0.000000.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:HuaweiTech-zh:0684c4f2a2f9:occurrence:0001 | 1 | China Telecom / ALIGNED / STRICT_LITERAL | China Telecom / ALIGNED / STRICT_LITERAL |
| term:HuaweiTech-zh:0684c4f2a2f9:occurrence:0002 | 4 | China Telecom / ALIGNED / STRICT_LITERAL | China Telecom / ALIGNED / STRICT_LITERAL |

T5 1/1 (coverage 1.000000); baseline 1/1 (coverage 1.000000); paired W/T/L 0/1/0.

### 华为技术有限公司 -> Huawei Technologies Co., Ltd.

Source pages: 1; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:HuaweiTech-zh:4ef9ef9358b4:occurrence:0001 | 1 | Huawei Technologies Co., Ltd. / ALIGNED / A_B_C_REVIEW | Huawei Technologies Co., Ltd. / ALIGNED / A_B_C_REVIEW |
| term:HuaweiTech-zh:4ef9ef9358b4:occurrence:0002 | 1 | Huawei Technologies Co., Ltd. / ALIGNED / A_B_C_REVIEW | Huawei Technologies Co., Ltd. / ALIGNED / A_B_C_REVIEW |
| term:HuaweiTech-zh:4ef9ef9358b4:occurrence:0003 | 1 | Huawei Technologies Co., Ltd. / ALIGNED / A_B_C_REVIEW | Huawei Technologies Co., Ltd. / ALIGNED / A_B_C_REVIEW |
| term:HuaweiTech-zh:4ef9ef9358b4:occurrence:0004 | 1 | Huawei Technologies Co., Ltd. / ALIGNED / A_B_C_REVIEW | Huawei Technologies Co., Ltd. / ALIGNED / A_B_C_REVIEW |
| term:HuaweiTech-zh:4ef9ef9358b4:occurrence:0005 | 1 | Huawei Technologies Co., Ltd. / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### HuaweiTech -> HuaweiTech

Source pages: 1;4;5;6; status: SCORED; frozen pairs: 24; paired delta: 0.000000.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:HuaweiTech-zh:623b110e2122:occurrence:0001 | 1 | HuaweiTech / ALIGNED / A_B_C_REVIEW | HuaweiTech / ALIGNED / A_B_C_REVIEW |
| term:HuaweiTech-zh:623b110e2122:occurrence:0002 | 1 | HuaweiTech / ALIGNED / A_B_C_REVIEW | HuaweiTech / ALIGNED / A_B_C_REVIEW |
| term:HuaweiTech-zh:623b110e2122:occurrence:0003 | 4 | HuaweiTech / ALIGNED / A_B_C_REVIEW | HuaweiTech / ALIGNED / A_B_C_REVIEW |
| term:HuaweiTech-zh:623b110e2122:occurrence:0004 | 4 | N/A / NOT_SCORABLE / A_B_C_REVIEW | HuaweiTech / ALIGNED / A_B_C_REVIEW |
| term:HuaweiTech-zh:623b110e2122:occurrence:0005 | 5 | N/A / NOT_SCORABLE / A_B_C_REVIEW | HuaweiTech / ALIGNED / A_B_C_REVIEW |
| term:HuaweiTech-zh:623b110e2122:occurrence:0006 | 5 | N/A / NOT_SCORABLE / A_B_C_REVIEW | HuaweiTech / ALIGNED / A_B_C_REVIEW |
| term:HuaweiTech-zh:623b110e2122:occurrence:0007 | 6 | N/A / NOT_SCORABLE / A_B_C_REVIEW | HuaweiTech / ALIGNED / A_B_C_REVIEW |
| term:HuaweiTech-zh:623b110e2122:occurrence:0008 | 6 | N/A / NOT_SCORABLE / A_B_C_REVIEW | HuaweiTech / ALIGNED / A_B_C_REVIEW |

T5 2/2 (coverage 0.083333); baseline 24/24 (coverage 1.000000); paired W/T/L 0/2/0.

### 中国联通 -> China Unicom

Source pages: 2;4; status: SCORED; frozen pairs: 1; paired delta: 0.000000.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:HuaweiTech-zh:7b88db321092:occurrence:0001 | 2 | China Unicom / ALIGNED / STRICT_LITERAL | China Unicom / ALIGNED / STRICT_LITERAL |
| term:HuaweiTech-zh:7b88db321092:occurrence:0002 | 4 | China Unicom / ALIGNED / STRICT_LITERAL | China Unicom / ALIGNED / STRICT_LITERAL |

T5 1/1 (coverage 1.000000); baseline 1/1 (coverage 1.000000); paired W/T/L 0/1/0.

### 华为 -> Huawei

Source pages: 1;2; status: SCORED; frozen pairs: 44; paired delta: 0.000000.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:HuaweiTech-zh:82eaaba81d9d:occurrence:0001 | 1 | HuaweiTech / ALIGNED / A_B_C_REVIEW | HuaweiTech / ALIGNED / A_B_C_REVIEW |
| term:HuaweiTech-zh:82eaaba81d9d:occurrence:0002 | 1 | Huawei / ALIGNED / A_B_C_REVIEW | Huawei / ALIGNED / A_B_C_REVIEW |
| term:HuaweiTech-zh:82eaaba81d9d:occurrence:0003 | 1 | Huawei / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:HuaweiTech-zh:82eaaba81d9d:occurrence:0004 | 1 | Huawei / ALIGNED / A_B_C_REVIEW | Huawei / ALIGNED / A_B_C_REVIEW |
| term:HuaweiTech-zh:82eaaba81d9d:occurrence:0005 | 2 | Huawei / ALIGNED / A_B_C_REVIEW | Huawei / ALIGNED / A_B_C_REVIEW |
| term:HuaweiTech-zh:82eaaba81d9d:occurrence:0006 | 2 | Huawei / ALIGNED / A_B_C_REVIEW | Huawei / ALIGNED / A_B_C_REVIEW |
| term:HuaweiTech-zh:82eaaba81d9d:occurrence:0007 | 2 | Huawei / ALIGNED / A_B_C_REVIEW | Huawei / ALIGNED / A_B_C_REVIEW |
| term:HuaweiTech-zh:82eaaba81d9d:occurrence:0008 | 2 | Huawei / ALIGNED / A_B_C_REVIEW | Huawei / ALIGNED / A_B_C_REVIEW |
| term:HuaweiTech-zh:82eaaba81d9d:occurrence:0009 | 2 | Huawei / ALIGNED / A_B_C_REVIEW | Huawei / ALIGNED / A_B_C_REVIEW |
| term:HuaweiTech-zh:82eaaba81d9d:occurrence:0010 | 2 | Huawei / ALIGNED / A_B_C_REVIEW | Huawei / ALIGNED / A_B_C_REVIEW |
| term:HuaweiTech-zh:82eaaba81d9d:occurrence:0011 | 2 | Huawei / ALIGNED / A_B_C_REVIEW | Huawei / ALIGNED / A_B_C_REVIEW |
| term:HuaweiTech-zh:82eaaba81d9d:occurrence:0012 | 2 | Huawei / ALIGNED / A_B_C_REVIEW | Huawei / ALIGNED / A_B_C_REVIEW |
| term:HuaweiTech-zh:82eaaba81d9d:occurrence:0013 | 2 | Huawei / ALIGNED / A_B_C_REVIEW | Huawei / ALIGNED / A_B_C_REVIEW |
| term:HuaweiTech-zh:82eaaba81d9d:occurrence:0014 | 2 | Huawei / ALIGNED / A_B_C_REVIEW | Huawei / ALIGNED / A_B_C_REVIEW |
| term:HuaweiTech-zh:82eaaba81d9d:occurrence:0015 | 2 | Huawei / ALIGNED / A_B_C_REVIEW | Huawei / ALIGNED / A_B_C_REVIEW |

T5 33/44 (coverage 1.000000); baseline 22/33 (coverage 0.750000); paired W/T/L 0/33/0.

### 中国信通院 -> CAICT

Source pages: 4; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:HuaweiTech-zh:89654a489e0a:occurrence:0001 | 4 | CAICT / ALIGNED / STRICT_LITERAL | CAICT / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 中国移动 -> China Mobile

Source pages: 2;4; status: SCORED; frozen pairs: 1; paired delta: 0.000000.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:HuaweiTech-zh:8d0fc70cea91:occurrence:0001 | 2 | China Mobile / ALIGNED / STRICT_LITERAL | China Mobile / ALIGNED / STRICT_LITERAL |
| term:HuaweiTech-zh:8d0fc70cea91:occurrence:0002 | 4 | China Mobile / ALIGNED / STRICT_LITERAL | China Mobile / ALIGNED / STRICT_LITERAL |

T5 1/1 (coverage 1.000000); baseline 1/1 (coverage 1.000000); paired W/T/L 0/1/0.

### 中国信息通信研究院 -> China Academy of Information and Communications Technology

Source pages: 2;4;5; status: SCORED; frozen pairs: 3; paired delta: 0.000000.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:HuaweiTech-zh:9c319a3a8dd2:occurrence:0001 | 2 | China Academy of Information and Communications Technology / ALIGNED / A_B_C_REVIEW | China Academy of Information and Communications Technology / ALIGNED / A_B_C_REVIEW |
| term:HuaweiTech-zh:9c319a3a8dd2:occurrence:0002 | 4 | China Academy of Information and Communications Technology / ALIGNED / A_B_C_REVIEW | China Academy of Information and Communications Technology / ALIGNED / A_B_C_REVIEW |
| term:HuaweiTech-zh:9c319a3a8dd2:occurrence:0003 | 5 | China Academy of Information and Communications Technology / ALIGNED / A_B_C_REVIEW | China Academy of Information and Communications Technology / ALIGNED / A_B_C_REVIEW |

T5 3/3 (coverage 1.000000); baseline 3/3 (coverage 1.000000); paired W/T/L 0/3/0.

### 中国通信学会 -> China Institute of Communications

Source pages: 2; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:HuaweiTech-zh:b244ea4495ac:occurrence:0001 | 2 | China Institute of Communications / ALIGNED / A_B_C_REVIEW | China Institute of Communications / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

## ITU-zh

### 阿卜杜勒·法塔赫·塞西 -> Abdel Fattah el-Sisi

Source pages: 4; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:ITU-zh:271d89da206f:occurrence:0001 | 4 | Abdel Fattah el-Sisi / ALIGNED / STRICT_LITERAL | Abdel Fattah el-Sisi / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 安东尼奥·古特雷斯 -> António Guterres

Source pages: 4; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:ITU-zh:39163014f29b:occurrence:0001 | 4 | António 
Guterres / ALIGNED / A_B_C_REVIEW | António Guterres / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 国际电联无线电通信局 -> the ITU Radiocommunication Bureau

Source pages: 2;3;6; status: SCORED; frozen pairs: 5; paired delta: 0.800000.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:ITU-zh:46c593bcfd66:occurrence:0001 | 2 | the ITU Radiocommunication Bureau / ALIGNED / A_B_C_REVIEW | ITU Radiocommunication Bureau / ALIGNED / A_B_C_REVIEW |
| term:ITU-zh:46c593bcfd66:occurrence:0002 | 3 | the ITU Radiocommunication Bureau / ALIGNED / A_B_C_REVIEW | ITU Radiocommunication Bureau / ALIGNED / A_B_C_REVIEW |
| term:ITU-zh:46c593bcfd66:occurrence:0003 | 6 | the ITU Radiocommunication Bureau / ALIGNED / A_B_C_REVIEW | the ITU Radiocommunication Bureau / ALIGNED / STRICT_LITERAL |
| term:ITU-zh:46c593bcfd66:occurrence:0004 | 6 | the ITU Radiocommunication Bureau / ALIGNED / A_B_C_REVIEW | the ITU Radiocommunication Bureau / ALIGNED / STRICT_LITERAL |

T5 5/5 (coverage 1.000000); baseline 1/5 (coverage 1.000000); paired W/T/L 4/1/0.

### 国际电联 -> ITU

Source pages: 1;2;3;4;5;7;8; status: SCORED; frozen pairs: 227; paired delta: -0.134921.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:ITU-zh:4fb4f7ec6458:occurrence:0001 | 1 | ITU / ALIGNED / A_B_C_REVIEW | ITU / ALIGNED / STRICT_LITERAL |
| term:ITU-zh:4fb4f7ec6458:occurrence:0002 | 2 | ITU / ALIGNED / A_B_C_REVIEW | ITU / ALIGNED / A_B_C_REVIEW |
| term:ITU-zh:4fb4f7ec6458:occurrence:0003 | 2 | ITU / ALIGNED / A_B_C_REVIEW | ITU / ALIGNED / A_B_C_REVIEW |
| term:ITU-zh:4fb4f7ec6458:occurrence:0004 | 3 | ITU / ALIGNED / A_B_C_REVIEW | ITU / ALIGNED / A_B_C_REVIEW |
| term:ITU-zh:4fb4f7ec6458:occurrence:0005 | 3 | ITU / ALIGNED / A_B_C_REVIEW | ITU / ALIGNED / A_B_C_REVIEW |
| term:ITU-zh:4fb4f7ec6458:occurrence:0006 | 3 | ITU / ALIGNED / A_B_C_REVIEW | ITU / ALIGNED / A_B_C_REVIEW |
| term:ITU-zh:4fb4f7ec6458:occurrence:0007 | 3 | ITU / ALIGNED / A_B_C_REVIEW | ITU / ALIGNED / A_B_C_REVIEW |
| term:ITU-zh:4fb4f7ec6458:occurrence:0008 | 3 | ITU / ALIGNED / A_B_C_REVIEW | ITU / ALIGNED / A_B_C_REVIEW |
| term:ITU-zh:4fb4f7ec6458:occurrence:0009 | 3 | ITU / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:ITU-zh:4fb4f7ec6458:occurrence:0010 | 4 | International Telecommunication Union / ALIGNED / A_B_C_REVIEW | ITU / ALIGNED / A_B_C_REVIEW |
| term:ITU-zh:4fb4f7ec6458:occurrence:0011 | 4 | ITU / ALIGNED / STRICT_LITERAL | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:ITU-zh:4fb4f7ec6458:occurrence:0012 | 5 | ITU / ALIGNED / A_B_C_REVIEW | ITU / ALIGNED / A_B_C_REVIEW |
| term:ITU-zh:4fb4f7ec6458:occurrence:0013 | 5 | ITU / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:ITU-zh:4fb4f7ec6458:occurrence:0014 | 7 | ITU / ALIGNED / A_B_C_REVIEW | ITU / ALIGNED / A_B_C_REVIEW |
| term:ITU-zh:4fb4f7ec6458:occurrence:0015 | 7 | ITU / ALIGNED / A_B_C_REVIEW | ITU / ALIGNED / A_B_C_REVIEW |
| term:ITU-zh:4fb4f7ec6458:occurrence:0016 | 7 | N/A / NOT_SCORABLE / A_B_C_REVIEW | ITU / ALIGNED / A_B_C_REVIEW |
| term:ITU-zh:4fb4f7ec6458:occurrence:0017 | 8 | ITU / ALIGNED / A_B_C_REVIEW | ITU / ALIGNED / A_B_C_REVIEW |
| term:ITU-zh:4fb4f7ec6458:occurrence:0018 | 8 | ITU / ALIGNED / A_B_C_REVIEW | ITU / ALIGNED / A_B_C_REVIEW |
| term:ITU-zh:4fb4f7ec6458:occurrence:0019 | 8 | ITU / ALIGNED / A_B_C_REVIEW | ITU / ALIGNED / A_B_C_REVIEW |
| term:ITU-zh:4fb4f7ec6458:occurrence:0020 | 8 | ITU / ALIGNED / A_B_C_REVIEW | ITU / ALIGNED / A_B_C_REVIEW |
| term:ITU-zh:4fb4f7ec6458:occurrence:0021 | 8 | ITU / ALIGNED / A_B_C_REVIEW | ITU / ALIGNED / A_B_C_REVIEW |
| term:ITU-zh:4fb4f7ec6458:occurrence:0022 | 8 | ITU / ALIGNED / A_B_C_REVIEW | ITU / ALIGNED / A_B_C_REVIEW |
| term:ITU-zh:4fb4f7ec6458:occurrence:0023 | 8 | ITU / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:ITU-zh:4fb4f7ec6458:occurrence:0024 | 8 | ITU / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |

T5 185/206 (coverage 0.907489); baseline 142/142 (coverage 0.625551); paired W/T/L 0/109/17.

### 世界无线电通信大会 -> World Radiocommunication Conference

Source pages: 1;2;3;7; status: SCORED; frozen pairs: 9; paired delta: 0.000000.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:ITU-zh:702f9259cc94:occurrence:0001 | 1 | World Radiocommunication Conference / ALIGNED / A_B_C_REVIEW | World Radiocommunication Conference / ALIGNED / A_B_C_REVIEW |
| term:ITU-zh:702f9259cc94:occurrence:0002 | 2 | World Radiocommunication Conference / ALIGNED / STRICT_LITERAL | World Radiocommunication Conference / ALIGNED / STRICT_LITERAL |
| term:ITU-zh:702f9259cc94:occurrence:0003 | 3 | World Radiocommunication Conference / ALIGNED / STRICT_LITERAL | World Radiocommunication Conference / ALIGNED / A_B_C_REVIEW |
| term:ITU-zh:702f9259cc94:occurrence:0004 | 3 | World Radiocommunication Conference / ALIGNED / A_B_C_REVIEW | World Radiocommunication Conference / ALIGNED / A_B_C_REVIEW |
| term:ITU-zh:702f9259cc94:occurrence:0005 | 7 | World Radiocommunication Conference / ALIGNED / A_B_C_REVIEW | World Radiocommunication Conference / ALIGNED / STRICT_LITERAL |

T5 9/9 (coverage 1.000000); baseline 9/9 (coverage 1.000000); paired W/T/L 0/9/0.

### 马尼维奇 -> Maniewicz

Source pages: 8; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:ITU-zh:773c03f20244:occurrence:0001 | 8 | Maniewicz / ALIGNED / STRICT_LITERAL | Maniewicz / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 马里奥·马尼维奇 -> Mario Maniewicz

Source pages: 2;3; status: SCORED; frozen pairs: 2; paired delta: 0.000000.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:ITU-zh:a13dc2dd58f1:occurrence:0001 | 2 | Mario Maniewicz / ALIGNED / A_B_C_REVIEW | Mario Maniewicz / ALIGNED / A_B_C_REVIEW |
| term:ITU-zh:a13dc2dd58f1:occurrence:0002 | 2 | Mario Maniewicz / ALIGNED / A_B_C_REVIEW | Mario Maniewicz / ALIGNED / A_B_C_REVIEW |
| term:ITU-zh:a13dc2dd58f1:occurrence:0003 | 3 | Mario Maniewicz / ALIGNED / A_B_C_REVIEW | Mario Maniewicz / ALIGNED / A_B_C_REVIEW |

T5 2/2 (coverage 1.000000); baseline 2/2 (coverage 1.000000); paired W/T/L 0/2/0.

### 马里奥•马尼维奇 -> Mario Maniewicz

Source pages: 6;7; status: SCORED; frozen pairs: 4; paired delta: 0.000000.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:ITU-zh:babc5749000d:occurrence:0001 | 6 | Mario • Maniewicz / ALIGNED / A_B_C_REVIEW | Mario • Maniewicz / ALIGNED / A_B_C_REVIEW |
| term:ITU-zh:babc5749000d:occurrence:0002 | 6 | Mario • Maniewicz / ALIGNED / A_B_C_REVIEW | Mario • Maniewicz / ALIGNED / A_B_C_REVIEW |
| term:ITU-zh:babc5749000d:occurrence:0003 | 7 | Mario • Maniewicz / ALIGNED / A_B_C_REVIEW | Mario • Maniewicz / ALIGNED / A_B_C_REVIEW |
| term:ITU-zh:babc5749000d:occurrence:0004 | 7 | Mario • Maniewicz / ALIGNED / A_B_C_REVIEW | Mario • Maniewicz / ALIGNED / A_B_C_REVIEW |

T5 4/4 (coverage 1.000000); baseline 4/4 (coverage 1.000000); paired W/T/L 0/4/0.

### 国际电联新闻杂志 -> ITU News Magazine

Source pages: 2;3;4;5;6;7;8; status: SCORED; frozen pairs: 21; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:ITU-zh:e19e86666250:occurrence:0001 | 2 | N/A / OMITTED / A_B_C_REVIEW | N/A / OMITTED / A_B_C_REVIEW |
| term:ITU-zh:e19e86666250:occurrence:0002 | 3 | N/A / OMITTED / A_B_C_REVIEW | N/A / OMITTED / A_B_C_REVIEW |
| term:ITU-zh:e19e86666250:occurrence:0003 | 4 | N/A / OMITTED / A_B_C_REVIEW | N/A / OMITTED / A_B_C_REVIEW |
| term:ITU-zh:e19e86666250:occurrence:0004 | 5 | N/A / OMITTED / A_B_C_REVIEW | N/A / OMITTED / A_B_C_REVIEW |
| term:ITU-zh:e19e86666250:occurrence:0005 | 6 | N/A / OMITTED / A_B_C_REVIEW | N/A / OMITTED / A_B_C_REVIEW |
| term:ITU-zh:e19e86666250:occurrence:0006 | 7 | N/A / OMITTED / A_B_C_REVIEW | N/A / OMITTED / A_B_C_REVIEW |
| term:ITU-zh:e19e86666250:occurrence:0007 | 8 | N/A / OMITTED / A_B_C_REVIEW | N/A / OMITTED / A_B_C_REVIEW |

T5 0/0 (coverage 0.000000); baseline 0/0 (coverage 0.000000); paired W/T/L 0/0/0.

### 无线电规则 -> Radio Regulations

Source pages: 7; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:ITU-zh:ece96e9d18d9:occurrence:0001 | 7 | Radio Regulations / ALIGNED / STRICT_LITERAL | Radio Regulations / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 埃及通信和信息技术部 -> the Egyptian Ministry of Communications and Information Technology

Source pages: none; status: N_A_ZERO_SOURCE_OCCURRENCE; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

## Vogue-en

### VO GU E -> VOGUE

Source pages: none; status: N_A_ZERO_SOURCE_OCCURRENCE; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### Yohana Lebasi -> 约哈娜·勒巴西

Source pages: 3; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:Vogue-en:54fc3daaa29b:occurrence:0001 | 3 | 约哈娜·勒巴西 / ALIGNED / A_B_C_REVIEW | Yohana Lebasi / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### Gabby Thomas -> 加比·托马斯

Source pages: 3; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:Vogue-en:7c17cc1a607f:occurrence:0001 | 3 | 加比·托马斯 / ALIGNED / A_B_C_REVIEW | Gabby Thomas / ALIGNED / A_B_C_REVIEW |
| term:Vogue-en:7c17cc1a607f:occurrence:0002 | 3 | 加比·托马斯 / ALIGNED / A_B_C_REVIEW | Gabby Thomas / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### Angel Reese -> 安吉尔·里斯

Source pages: 3; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:Vogue-en:d2fc88b99a8d:occurrence:0001 | 3 | 安吉尔·里斯 / ALIGNED / A_B_C_REVIEW | Angel Reese / ALIGNED / A_B_C_REVIEW |
| term:Vogue-en:d2fc88b99a8d:occurrence:0002 | 3 | 安吉尔·里斯 / ALIGNED / A_B_C_REVIEW | Angel Reese / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### Norman Jean Roy -> 诺曼·让·罗伊

Source pages: none; status: N_A_ZERO_SOURCE_OCCURRENCE; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### Julia Sarr-Jamois -> 朱莉娅·萨尔-雅莫瓦

Source pages: 3; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:Vogue-en:f2fbee1320ab:occurrence:0001 | 3 | 朱莉娅·萨尔-雅莫瓦 / ALIGNED / STRICT_LITERAL | Julia Sarr-Jamois / ALIGNED / A_B_C_REVIEW |
| term:Vogue-en:f2fbee1320ab:occurrence:0002 | 3 | 朱莉娅·萨尔-雅莫瓦 / ALIGNED / A_B_C_REVIEW | JULIA SARR-JAMOIS / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

## WIPO-zh

### 东加勒比音乐版权集体组织 -> Eastern Caribbean Collective Organisation for Music Rights

Source pages: 3; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:WIPO-zh:09c17ac1a718:occurrence:0001 | 3 | Eastern Caribbean Collective Organisation for Music Rights / ALIGNED / A_B_C_REVIEW | Eastern Caribbean Collective Organisation for Music Rights (ECCO) / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 世界知识产权组织 -> World Intellectual Property Organization

Source pages: 2; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:WIPO-zh:13bee7361e5d:occurrence:0001 | 2 | World Intellectual Property Organization / ALIGNED / A_B_C_REVIEW | World Intellectual Property Organization / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### WIPO杂志 -> WIPO Magazine

Source pages: 3;5; status: SCORED; frozen pairs: 1; paired delta: 0.000000.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:WIPO-zh:7e3c8b7ef788:occurrence:0001 | 3 | WIPO Magazine / ALIGNED / A_B_C_REVIEW | WIPO Magazine / ALIGNED / A_B_C_REVIEW |
| term:WIPO-zh:7e3c8b7ef788:occurrence:0002 | 5 | WIPO Magazine / ALIGNED / A_B_C_REVIEW | WIPO Magazine / ALIGNED / A_B_C_REVIEW |

T5 1/1 (coverage 1.000000); baseline 1/1 (coverage 1.000000); paired W/T/L 0/1/0.

### 泰勒•斯威夫特 -> Taylor Swift

Source pages: 5;6; status: SCORED; frozen pairs: 1; paired delta: 1.000000.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:WIPO-zh:857b3bba6c66:occurrence:0001 | 5 | Taylor Swift / ALIGNED / A_B_C_REVIEW | Taylor• Swift / ALIGNED / A_B_C_REVIEW |
| term:WIPO-zh:857b3bba6c66:occurrence:0002 | 6 | Taylor Swift / ALIGNED / A_B_C_REVIEW | Taylor • Swift / ALIGNED / A_B_C_REVIEW |

T5 1/1 (coverage 1.000000); baseline 0/1 (coverage 1.000000); paired W/T/L 1/0/0.

### 知识产权青年大使 -> IP Youth Ambassador

Source pages: 1; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:WIPO-zh:a032066ee58e:occurrence:0001 | 1 | Youth Ambassador for the WIPO / ALIGNED / A_B_C_REVIEW | Youth Ambassador for Intellectual Property / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 产权组织 -> WIPO

Source pages: 1;2; status: SCORED; frozen pairs: 4; paired delta: 0.000000.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:WIPO-zh:a31b5db849b4:occurrence:0001 | 1 | WIPO / ALIGNED / A_B_C_REVIEW | WIPO / ALIGNED / A_B_C_REVIEW |
| term:WIPO-zh:a31b5db849b4:occurrence:0002 | 1 | WIPO / ALIGNED / A_B_C_REVIEW | WIPO / ALIGNED / A_B_C_REVIEW |
| term:WIPO-zh:a31b5db849b4:occurrence:0003 | 2 | WIPO / ALIGNED / A_B_C_REVIEW | WIPO / ALIGNED / A_B_C_REVIEW |
| term:WIPO-zh:a31b5db849b4:occurrence:0004 | 2 | WIPO / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |

T5 4/4 (coverage 1.000000); baseline 2/2 (coverage 0.500000); paired W/T/L 0/2/0.

### 维珍唱片 -> Virgin Records

Source pages: 2; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:WIPO-zh:aef6eda23ad8:occurrence:0001 | 2 | Virgin Records / ALIGNED / A_B_C_REVIEW | Virgin Records / ALIGNED / A_B_C_REVIEW |
| term:WIPO-zh:aef6eda23ad8:occurrence:0002 | 2 | Virgin Records / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 蕾哈娜 -> Rihanna

Source pages: 5; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:WIPO-zh:b29ec1b7cca3:occurrence:0001 | 5 | Rihanna / ALIGNED / STRICT_LITERAL | Rihanna / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 索卡 -> soca

Source pages: 1;2; status: SCORED; frozen pairs: 8; paired delta: -0.666667.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:WIPO-zh:c3baa49c4551:occurrence:0001 | 1 | soca / ALIGNED / A_B_C_REVIEW | soca / ALIGNED / A_B_C_REVIEW |
| term:WIPO-zh:c3baa49c4551:occurrence:0002 | 1 | Soca / ALIGNED / A_B_C_REVIEW | Soca / ALIGNED / A_B_C_REVIEW |
| term:WIPO-zh:c3baa49c4551:occurrence:0003 | 2 | soca / ALIGNED / A_B_C_REVIEW | soca / ALIGNED / A_B_C_REVIEW |
| term:WIPO-zh:c3baa49c4551:occurrence:0004 | 2 | Soka / ALIGNED / A_B_C_REVIEW | Soca / ALIGNED / A_B_C_REVIEW |
| term:WIPO-zh:c3baa49c4551:occurrence:0005 | 2 | Soka / ALIGNED / A_B_C_REVIEW | Soca / ALIGNED / A_B_C_REVIEW |
| term:WIPO-zh:c3baa49c4551:occurrence:0006 | 2 | soca / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |

T5 4/8 (coverage 1.000000); baseline 6/6 (coverage 0.750000); paired W/T/L 0/2/4.

### 布鲁内尔大学 -> Brunel University London

Source pages: 6; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:WIPO-zh:f73236812300:occurrence:0001 | 6 | Brunel University London / ALIGNED / STRICT_LITERAL | Brunel University London / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

## bull-zh

### 不扩散核武器条约 -> Treaty on the Non-Proliferation of Nuclear Weapons

Source pages: none; status: N_A_ZERO_SOURCE_OCCURRENCE; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 阿布杜斯·萨拉姆国际理论物理中心 -> Abdus Salam International Centre for Theoretical Physics

Source pages: none; status: N_A_ZERO_SOURCE_OCCURRENCE; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 拉斐尔·马里亚诺·格罗西 -> Rafael Mariano Grossi

Source pages: 3; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:bull-zh:3b2352dfd1eb:occurrence:0001 | 3 | Rafael · Mariano · Grossi / ALIGNED / A_B_C_REVIEW | Rafael·Mariano·Grossi / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 核安保综合支助计划 -> Integrated Nuclear Security Support Plan

Source pages: 3;8;9; status: SCORED; frozen pairs: 59; paired delta: -0.204082.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:bull-zh:3f9b5c9e48fe:occurrence:0001 | 3 | Integrated Nuclear Security Support Plan / ALIGNED / A_B_C_REVIEW | Integrated Nuclear Security Support Plan / ALIGNED / STRICT_LITERAL |
| term:bull-zh:3f9b5c9e48fe:occurrence:0002 | 8 | Comprehensive Nuclear Security Support Plan / ALIGNED / A_B_C_REVIEW | Integrated Nuclear Security Support Plan / ALIGNED / STRICT_LITERAL |
| term:bull-zh:3f9b5c9e48fe:occurrence:0003 | 8 | Integrated Nuclear Security Support Plan / ALIGNED / A_B_C_REVIEW | Integrated Nuclear Security Support Plan / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:3f9b5c9e48fe:occurrence:0004 | 8 | Integrated Nuclear Security Support Plan / ALIGNED / A_B_C_REVIEW | Integrated Nuclear Security Support Plan / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:3f9b5c9e48fe:occurrence:0005 | 8 | Integrated Nuclear Security Support Plan / ALIGNED / STRICT_LITERAL | Integrated Nuclear Security Support Plan / ALIGNED / STRICT_LITERAL |
| term:bull-zh:3f9b5c9e48fe:occurrence:0006 | 8 | Integrated Nuclear Security Support Plan / ALIGNED / STRICT_LITERAL | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:bull-zh:3f9b5c9e48fe:occurrence:0007 | 9 | Integrated Nuclear Security Support Plan / ALIGNED / A_B_C_REVIEW | Integrated Nuclear Security Support Plan / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:3f9b5c9e48fe:occurrence:0008 | 9 | Integrated Nuclear Security Support Plan / ALIGNED / A_B_C_REVIEW | Integrated Nuclear Security Support Plan / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:3f9b5c9e48fe:occurrence:0009 | 9 | Integrated Nuclear Security Support Plan / ALIGNED / A_B_C_REVIEW | Integrated Nuclear Security Support Plan / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:3f9b5c9e48fe:occurrence:0010 | 9 | Integrated Nuclear Security Support Plan / ALIGNED / A_B_C_REVIEW | Integrated Nuclear Security Support Plan / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:3f9b5c9e48fe:occurrence:0011 | 9 | Integrated Nuclear Security Support Plan / ALIGNED / A_B_C_REVIEW | Integrated Nuclear Security Support Plan / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:3f9b5c9e48fe:occurrence:0012 | 9 | Integrated Nuclear Security Support Plan / ALIGNED / A_B_C_REVIEW | Integrated Nuclear Security Support Plan / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:3f9b5c9e48fe:occurrence:0013 | 9 | Integrated Nuclear Security Support Plan / ALIGNED / A_B_C_REVIEW | Integrated Nuclear Security Support Plan / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:3f9b5c9e48fe:occurrence:0014 | 9 | Integrated Nuclear Security Support Plan / ALIGNED / A_B_C_REVIEW | Integrated Nuclear Security Support Plan / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:3f9b5c9e48fe:occurrence:0015 | 9 | Integrated Nuclear Security Support Plan / ALIGNED / A_B_C_REVIEW | Integrated Nuclear Security Support Plan / ALIGNED / A_B_C_REVIEW |

T5 49/59 (coverage 1.000000); baseline 49/49 (coverage 0.830508); paired W/T/L 0/39/10.

### 中国国家核安保技术中心 -> State Nuclear Security Technology Center

Source pages: 4; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:bull-zh:6658ca8328e9:occurrence:0001 | 4 | State Nuclear Security Technology Center / ALIGNED / A_B_C_REVIEW | State Nuclear Security Technology Center / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 维也纳国际中心 -> Vienna International Centre

Source pages: 2; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:bull-zh:671e58ec1221:occurrence:0001 | 2 | Vienna International Centre / ALIGNED / A_B_C_REVIEW | Vienna International Centre / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:671e58ec1221:occurrence:0002 | 2 | Vienna International Centre / ALIGNED / A_B_C_REVIEW | Vienna International Centre / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 国际原子能机构 -> International Atomic Energy Agency

Source pages: 1;2;3;5;7;8;9; status: SCORED; frozen pairs: 165; paired delta: -0.174757.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:bull-zh:70a85a294075:occurrence:0001 | 1 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:70a85a294075:occurrence:0002 | 1 | N/A / NOT_SCORABLE / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:bull-zh:70a85a294075:occurrence:0003 | 2 | IAEA Bulletin / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:70a85a294075:occurrence:0004 | 2 | IAEA Bulletin / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:70a85a294075:occurrence:0005 | 2 | IAEA Bulletin / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:70a85a294075:occurrence:0006 | 2 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:70a85a294075:occurrence:0007 | 2 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:70a85a294075:occurrence:0008 | 3 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:70a85a294075:occurrence:0009 | 3 | IAEA Bulletin / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:70a85a294075:occurrence:0010 | 3 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:70a85a294075:occurrence:0011 | 3 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:bull-zh:70a85a294075:occurrence:0012 | 5 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / STRICT_LITERAL |
| term:bull-zh:70a85a294075:occurrence:0013 | 7 | IAEA Bulletin / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:70a85a294075:occurrence:0014 | 7 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:bull-zh:70a85a294075:occurrence:0015 | 8 | IAEA / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / STRICT_LITERAL |
| term:bull-zh:70a85a294075:occurrence:0016 | 8 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / STRICT_LITERAL |
| term:bull-zh:70a85a294075:occurrence:0017 | 8 | International Atomic Energy Agency / ALIGNED / STRICT_LITERAL | IAEA / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:70a85a294075:occurrence:0018 | 8 | International Atomic Energy Agency / ALIGNED / STRICT_LITERAL | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:bull-zh:70a85a294075:occurrence:0019 | 9 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:70a85a294075:occurrence:0020 | 9 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW |

T5 53/147 (coverage 0.890909); baseline 49/103 (coverage 0.624242); paired W/T/L 16/53/34.

### 国际原子能机构通报 -> IAEA Bulletin

Source pages: 2;3;4;5;6;7;8;9; status: SCORED; frozen pairs: 59; paired delta: 0.000000.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:bull-zh:9077e1cf42d5:occurrence:0001 | 2 | IAEA Bulletin / ALIGNED / A_B_C_REVIEW | IAEA Bulletin / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:9077e1cf42d5:occurrence:0002 | 2 | IAEA bulletin / ALIGNED / A_B_C_REVIEW | IAEA Bulletin / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:9077e1cf42d5:occurrence:0003 | 2 | IAEA Bulletin / ALIGNED / A_B_C_REVIEW | IAEA Bulletin / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:9077e1cf42d5:occurrence:0004 | 2 | IAEA Bulletin / ALIGNED / A_B_C_REVIEW | IAEA Bulletin / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:9077e1cf42d5:occurrence:0005 | 3 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:9077e1cf42d5:occurrence:0006 | 3 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:9077e1cf42d5:occurrence:0007 | 4 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / STRICT_LITERAL |
| term:bull-zh:9077e1cf42d5:occurrence:0008 | 5 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / STRICT_LITERAL |
| term:bull-zh:9077e1cf42d5:occurrence:0009 | 6 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / STRICT_LITERAL |
| term:bull-zh:9077e1cf42d5:occurrence:0010 | 7 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / STRICT_LITERAL |
| term:bull-zh:9077e1cf42d5:occurrence:0011 | 8 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / STRICT_LITERAL |
| term:bull-zh:9077e1cf42d5:occurrence:0012 | 9 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / STRICT_LITERAL |

T5 59/59 (coverage 1.000000); baseline 59/59 (coverage 1.000000); paired W/T/L 0/59/0.

### 核安保丛书 -> Nuclear Security Series

Source pages: 2;9; status: SCORED; frozen pairs: 1; paired delta: 0.000000.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:bull-zh:b14a426a5292:occurrence:0001 | 2 | Nuclear Security Series / ALIGNED / A_B_C_REVIEW | Nuclear Security Series / ALIGNED / STRICT_LITERAL |
| term:bull-zh:b14a426a5292:occurrence:0002 | 9 | Nuclear Security Series / ALIGNED / STRICT_LITERAL | Nuclear Security Series / ALIGNED / STRICT_LITERAL |

T5 1/1 (coverage 1.000000); baseline 1/1 (coverage 1.000000); paired W/T/L 0/1/0.

### 原子能机构 -> IAEA

Source pages: 2;3;9; status: SCORED; frozen pairs: 196; paired delta: -0.035714.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:bull-zh:e2c3f5407fc7:occurrence:0001 | 2 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:e2c3f5407fc7:occurrence:0002 | 2 | IAEA / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:e2c3f5407fc7:occurrence:0003 | 2 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:e2c3f5407fc7:occurrence:0004 | 2 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:e2c3f5407fc7:occurrence:0005 | 2 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:e2c3f5407fc7:occurrence:0006 | 2 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:e2c3f5407fc7:occurrence:0007 | 2 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:e2c3f5407fc7:occurrence:0008 | 2 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:e2c3f5407fc7:occurrence:0009 | 2 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:e2c3f5407fc7:occurrence:0010 | 2 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:e2c3f5407fc7:occurrence:0011 | 2 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA's / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:e2c3f5407fc7:occurrence:0012 | 2 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:e2c3f5407fc7:occurrence:0013 | 2 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:e2c3f5407fc7:occurrence:0014 | 2 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:e2c3f5407fc7:occurrence:0015 | 2 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA's / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:e2c3f5407fc7:occurrence:0016 | 2 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:e2c3f5407fc7:occurrence:0017 | 2 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:e2c3f5407fc7:occurrence:0018 | 2 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:e2c3f5407fc7:occurrence:0019 | 3 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:e2c3f5407fc7:occurrence:0020 | 3 | IAEA / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency's / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:e2c3f5407fc7:occurrence:0021 | 3 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:e2c3f5407fc7:occurrence:0022 | 3 | Agency / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:e2c3f5407fc7:occurrence:0023 | 3 | Agency / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:e2c3f5407fc7:occurrence:0024 | 3 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:e2c3f5407fc7:occurrence:0025 | 3 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA's / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:e2c3f5407fc7:occurrence:0026 | 3 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA's / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:e2c3f5407fc7:occurrence:0027 | 9 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW |
| term:bull-zh:e2c3f5407fc7:occurrence:0028 | 9 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |

T5 88/196 (coverage 1.000000); baseline 95/196 (coverage 1.000000); paired W/T/L 54/81/61.

### 核材料实物保护公约 -> Convention on the Physical Protection of Nuclear Material

Source pages: 9; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:bull-zh:ee4a069d1b4c:occurrence:0001 | 9 | Convention on the Physical Protection of Nuclear Material / ALIGNED / A_B_C_REVIEW | the Convention on the Physical Protection of Nuclear Material / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

## fd-zh

### 罗曼·杜瓦尔 -> Romain Duval

Source pages: 2;3;4; status: SCORED; frozen pairs: 3; paired delta: 0.000000.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:085e066d1ba7:occurrence:0001 | 2 | Romain Duval / ALIGNED / A_B_C_REVIEW | Romain Duval / ALIGNED / STRICT_LITERAL |
| term:fd-zh:085e066d1ba7:occurrence:0002 | 3 | Romain · Duval / ALIGNED / A_B_C_REVIEW | Romain·Duval / ALIGNED / A_B_C_REVIEW |
| term:fd-zh:085e066d1ba7:occurrence:0003 | 4 | Romain Duval / ALIGNED / STRICT_LITERAL | Romain Duval / ALIGNED / A_B_C_REVIEW |

T5 1/3 (coverage 1.000000); baseline 1/3 (coverage 1.000000); paired W/T/L 0/3/0.

### 乔吉娅·切基纳托 -> Giorgia Cecchinato

Source pages: 3; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:0a90380beeb8:occurrence:0001 | 3 | Giorgia Cecchinato / ALIGNED / STRICT_LITERAL | Giorgia Cecchinato / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 玛利亚·约瓦诺维奇 -> Maria Jovanović

Source pages: 3; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:140266a8f71c:occurrence:0001 | 3 | Maria Jovanović / ALIGNED / STRICT_LITERAL | Maria Jovanović / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 雷曼兄弟 -> Lehman Brothers

Source pages: 5; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:21853baabe55:occurrence:0001 | 5 | Lehman Brothers / ALIGNED / STRICT_LITERAL | Lehman Brothers / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 克莉丝汀·福布斯 -> Kristin Forbes

Source pages: 3; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:28e3c666cbcc:occurrence:0001 | 3 | Kristin Forbes / ALIGNED / A_B_C_REVIEW | Kristin Forbes / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 布拉德福德·德隆 -> Bradford DeLong

Source pages: 3; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:299dd283eade:occurrence:0001 | 3 | Bradford DeLong / ALIGNED / STRICT_LITERAL | Bradford DeLong / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 戴安·科伊尔 -> Diane Coyle

Source pages: 3; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:2eb08d13c6eb:occurrence:0001 | 3 | Diane Coyle / ALIGNED / A_B_C_REVIEW | Diane Coyle / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 尼古拉斯·克拉夫茨 -> Nicholas Crafts

Source pages: 2; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:38ebcaa89ad3:occurrence:0001 | 2 | Nicholas Crafts / ALIGNED / A_B_C_REVIEW | Nicholas Crafts / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 乔尔·莫基尔 -> Joel Mokyr

Source pages: 3; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:3cd9f1265b78:occurrence:0001 | 3 | Joel Mokyr / ALIGNED / STRICT_LITERAL | Joel Mokyr / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 马丁·奇哈克 -> Martin Čihák

Source pages: 2; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:400133729731:occurrence:0001 | 2 | Martin Čihák / ALIGNED / STRICT_LITERAL | Martin Čihák / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 卡米拉·伦德·安德森 -> Camilla Lund Andersen

Source pages: 3; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:40196d0bb35b:occurrence:0001 | 3 | Camilla Lund Anderson / ALIGNED / A_B_C_REVIEW | Camilla·Lund·Anderson / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 阿道尔夫·巴拉加斯 -> Adolfo Barajas

Source pages: 2; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:4259959b5afe:occurrence:0001 | 2 | Adolfo Barajas / ALIGNED / STRICT_LITERAL | Adolfo Barajas / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 托马斯·科西马诺 -> Thomas Cosimano

Source pages: none; status: N_A_ZERO_SOURCE_OCCURRENCE; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 拉特纳·萨海 -> Ratna Sahay

Source pages: 2; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:489b344a6907:occurrence:0001 | 2 | Ratna Sahay / ALIGNED / STRICT_LITERAL | Ratna Sahay / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 金融与发展 -> Finance & Development

Source pages: 1;2;3;4;5;6; status: SCORED; frozen pairs: 25; paired delta: -0.550000.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:53d4c087c69e:occurrence:0001 | 1 | Finance & Development / ALIGNED / A_B_C_REVIEW | Finance & Development / ALIGNED / STRICT_LITERAL |
| term:fd-zh:53d4c087c69e:occurrence:0002 | 2 | Finance & Development / ALIGNED / A_B_C_REVIEW | Finance & Development / ALIGNED / A_B_C_REVIEW |
| term:fd-zh:53d4c087c69e:occurrence:0003 | 2 | Finance and Development / ALIGNED / A_B_C_REVIEW | Finance & Development / ALIGNED / A_B_C_REVIEW |
| term:fd-zh:53d4c087c69e:occurrence:0004 | 2 | Finance and Development / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:fd-zh:53d4c087c69e:occurrence:0005 | 3 | Finance & Development / ALIGNED / STRICT_LITERAL | Finance & Development / ALIGNED / STRICT_LITERAL |
| term:fd-zh:53d4c087c69e:occurrence:0006 | 4 | Finance and Development / ALIGNED / A_B_C_REVIEW | Finance & Development / ALIGNED / STRICT_LITERAL |
| term:fd-zh:53d4c087c69e:occurrence:0007 | 5 | Finance and Development / ALIGNED / A_B_C_REVIEW | Finance & Development / ALIGNED / STRICT_LITERAL |
| term:fd-zh:53d4c087c69e:occurrence:0008 | 6 | Finance and Development / ALIGNED / A_B_C_REVIEW | Finance & Development / ALIGNED / STRICT_LITERAL |

T5 12/25 (coverage 1.000000); baseline 20/20 (coverage 0.800000); paired W/T/L 0/9/11.

### 埃斯瓦尔·普拉萨德 -> Eswar Prasad

Source pages: 2; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:5409161c11af:occurrence:0001 | 2 | Eswar Prasad / ALIGNED / A_B_C_REVIEW | Eswar Prasad / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 艾伦·格林斯潘 -> Alan Greenspan

Source pages: 3; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:58f77cfbb0ab:occurrence:0001 | 3 | Alan Greenspan / ALIGNED / A_B_C_REVIEW | Alan · Greenspan / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 塞利娜·罗雄 -> Céline Rochon

Source pages: 3; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:65bf3df8bd37:occurrence:0001 | 3 | Céline Rochon / ALIGNED / STRICT_LITERAL | Céline Rochon / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 弗朗西丝·西摩 -> Frances Seymour

Source pages: 3; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:67850fca5ca6:occurrence:0001 | 3 | Frances Seymour / ALIGNED / STRICT_LITERAL | Frances Seymour / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 埃里克·D. 古尔德 -> Eric D. Gould

Source pages: 2; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:6ce50e1864db:occurrence:0001 | 2 | Eric D. Gould / ALIGNED / A_B_C_REVIEW | Eric D. Gould / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### J. 布拉德福德·德隆 -> J. Bradford DeLong

Source pages: 2; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:73d35d72f107:occurrence:0001 | 2 | J. Bradford DeLong / ALIGNED / A_B_C_REVIEW | J. Bradford DeLong / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 塞巴斯蒂安·马拉比 -> Sebastian Mallaby

Source pages: none; status: N_A_ZERO_SOURCE_OCCURRENCE; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 黛安·科伊尔 -> Diane Coyle

Source pages: 2; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:7e568cd4f195:occurrence:0001 | 2 | Diane Coyle / ALIGNED / STRICT_LITERAL | Diane Coyle / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 阿提世·雷克斯·戈什 -> Atish Rex Ghosh

Source pages: 3; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:87d53e7fbca3:occurrence:0001 | 3 | Atish Rex Ghosh / ALIGNED / STRICT_LITERAL | Atish Rex Ghosh / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 古斯塔沃·阿德勒 -> Gustavo Adler

Source pages: 2;3;4; status: SCORED; frozen pairs: 3; paired delta: 0.000000.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:892fb752b924:occurrence:0001 | 2 | Gustavo Adler / ALIGNED / A_B_C_REVIEW | Gustavo Adler / ALIGNED / STRICT_LITERAL |
| term:fd-zh:892fb752b924:occurrence:0002 | 3 | Gustavo · Adler / ALIGNED / A_B_C_REVIEW | Gustavo·Adler / ALIGNED / A_B_C_REVIEW |
| term:fd-zh:892fb752b924:occurrence:0003 | 4 | Gustavo Adler / ALIGNED / STRICT_LITERAL | Gustavo Adler / ALIGNED / A_B_C_REVIEW |

T5 1/3 (coverage 1.000000); baseline 1/3 (coverage 1.000000); paired W/T/L 0/3/0.

### 安德鲁·梅森 -> Andrew Mason

Source pages: 2;3; status: SCORED; frozen pairs: 1; paired delta: 0.000000.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:8bfd3f54465c:occurrence:0001 | 2 | Andrew Mason / ALIGNED / A_B_C_REVIEW | Andrew Mason / ALIGNED / A_B_C_REVIEW |
| term:fd-zh:8bfd3f54465c:occurrence:0002 | 3 | Andrew · Mason / ALIGNED / A_B_C_REVIEW | Andrew·Mason / ALIGNED / A_B_C_REVIEW |

T5 0/1 (coverage 1.000000); baseline 0/1 (coverage 1.000000); paired W/T/L 0/1/0.

### 夏威夷大学马诺阿分校 -> the University of Hawaii at Manoa

Source pages: 3; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:9a8963570be6:occurrence:0001 | 3 | the University of Hawaii at Manoa / ALIGNED / STRICT_LITERAL | University of Hawaii at Manoa / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 康奈尔·富伦坎普 -> Connel Fullenkamp

Source pages: 3; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:9aaba92c37a8:occurrence:0001 | 3 | Conair Furlan Camp / ALIGNED / A_B_C_REVIEW | Connel Fullenkamp / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 华威大学 -> the University of Warwick

Source pages: 3; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:9f448ec10e6a:occurrence:0001 | 3 | the University of Warwick / ALIGNED / STRICT_LITERAL | the University of Warwick / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 拉尔夫·恰米 -> Ralph Chami

Source pages: 3; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:a1fd18a553d3:occurrence:0001 | 3 | Ralf Chami / ALIGNED / A_B_C_REVIEW | Ralph Chami / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 乔纳·布施 -> Jonah Busch

Source pages: 3; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:a5b06b3a7c70:occurrence:0001 | 3 | Jonah Busch / ALIGNED / STRICT_LITERAL | Jonah Busch / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 加州大学伯克利分校 -> the University of California, Berkeley

Source pages: none; status: N_A_ZERO_SOURCE_OCCURRENCE; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 佩恩表 -> Penn World Table

Source pages: 5; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:b799fc9a3614:occurrence:0001 | 5 | Penn World Table / ALIGNED / A_B_C_REVIEW | Penn World Table 9.0 / ALIGNED / A_B_C_REVIEW |
| term:fd-zh:b799fc9a3614:occurrence:0002 | 5 | Penn World Table / ALIGNED / A_B_C_REVIEW | Penn World Table 9.0 / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 尼古拉斯• 克拉夫茨 -> Nicholas Crafts

Source pages: 3; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:b8f04130123a:occurrence:0001 | 3 | Nicolas • Crafts / ALIGNED / A_B_C_REVIEW | Nicholas • Crafts / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 彼得·特敏 -> Peter Temin

Source pages: 3; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:c0762ac9f7ef:occurrence:0001 | 3 | Peter Temin / ALIGNED / STRICT_LITERAL | Peter Temin / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 亚历山大·海曾 -> Alexander Hijzen

Source pages: 2; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:c1fd59a5ef26:occurrence:0001 | 2 | Alexander Hijzen / ALIGNED / STRICT_LITERAL | Alexander Hijzen / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 玛丽·布尔西夸特 -> Marie Boursiquot

Source pages: 3; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:c35063c86cb0:occurrence:0001 | 3 | Marie Boursiquot / ALIGNED / STRICT_LITERAL | Marie Boursiquot / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 约翰·B. 泰勒 -> John B. Taylor

Source pages: 2; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:c67fd632b5f6:occurrence:0001 | 2 | John B. Taylor / ALIGNED / A_B_C_REVIEW | John B. Taylor / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 雷曼 -> Lehman

Source pages: 6; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:c97ddb1d8001:occurrence:0001 | 6 | Lehman / ALIGNED / STRICT_LITERAL | Lehman / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 詹姆斯·卡斯特 -> James Cust

Source pages: 3; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:ce41d48d7f90:occurrence:0001 | 3 | James Cust / ALIGNED / STRICT_LITERAL | James Cust / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 国际货币基金组织 -> International Monetary Fund

Source pages: 2; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:d2c3d08c5295:occurrence:0001 | 2 | International Monetary Fund / ALIGNED / STRICT_LITERAL | International Monetary Fund / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 罗伯特·索洛 -> Robert Solow

Source pages: 4; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:d75c958f248d:occurrence:0001 | 4 | Robert · Solow / ALIGNED / A_B_C_REVIEW | Robert·Solow / ALIGNED / A_B_C_REVIEW |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 曼切斯特大学 -> the University of Manchester

Source pages: none; status: N_A_ZERO_SOURCE_OCCURRENCE; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 罗纳德·李 -> Ronald Lee

Source pages: 2;3; status: SCORED; frozen pairs: 1; paired delta: 0.000000.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:f7a5eec277ff:occurrence:0001 | 2 | Ronald Lee / ALIGNED / STRICT_LITERAL | Ronald Lee / ALIGNED / STRICT_LITERAL |
| term:fd-zh:f7a5eec277ff:occurrence:0002 | 3 | Ronald · Lee / ALIGNED / A_B_C_REVIEW | Ronald·Lee / ALIGNED / A_B_C_REVIEW |

T5 0/1 (coverage 1.000000); baseline 0/1 (coverage 1.000000); paired W/T/L 0/1/0.

### 鲁德·德穆伊 -> Ruud de Mooij

Source pages: 2; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:f8351e73c8ea:occurrence:0001 | 2 | Ruud de Mooij / ALIGNED / A_B_C_REVIEW | Ruud de Mooij / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 大卫·曼利 -> David Manley

Source pages: 3; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:fd-zh:fb6d3386d28e:occurrence:0001 | 3 | David Manley / ALIGNED / A_B_C_REVIEW | David Manley / ALIGNED / STRICT_LITERAL |

T5 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.
