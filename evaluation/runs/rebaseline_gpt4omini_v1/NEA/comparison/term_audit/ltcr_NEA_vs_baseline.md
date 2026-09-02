# NEA vs baseline cross-page LTCR

LTCR below measures only equality of observed target spans across frozen cross-page source-occurrence pairs. The both-prescribed rates diagnose whether both occurrences also use the human-prescribed target; they never replace LTCR.

## Document micro results

| document | direction | frozen | NEA scorable | NEA LTCR | NEA both prescribed | baseline scorable | baseline LTCR | baseline both prescribed | paired | paired delta | W/T/L |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NEA_Arts-whole-en | EN_TO_ZH | 522 | 458 | 0.554585 | 0.532751 | 441 | 0.492063 | 0.462585 | 416 | 0.110577 | 96/270/50 |

## Corpus

Frozen pairs: 522; NEA scorable 458 (coverage 0.877395, LTCR 0.554585); baseline scorable 441 (coverage 0.844828, LTCR 0.492063).

Paired intersection: 416 pairs; NEA LTCR 0.588942; baseline LTCR 0.478365; delta 0.110577; W/T/L 96/270/50.

## NEA_Arts-whole-en

### Natural and Cultural Resources Recovery Support Function -> 自然与文化资源恢复支持职能

Source pages: 8; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:04ce2e8ff86a:occurrence:0001 | 8 | 自然与文化资源恢复支持职能 / ALIGNED / STRICT_LITERAL | 自然与文化资源恢复支持职能 / ALIGNED / STRICT_LITERAL |

NEA 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### NEA Office of Public Affairs -> NEA公共事务办公室

Source pages: 11;18; status: SCORED; frozen pairs: 1; paired delta: 0.000000.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:083f4c3d41e9:occurrence:0001 | 11 | NEA公共事务
办公室 / ALIGNED / A_B_C_REVIEW | NEA公共事务办公
室 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:083f4c3d41e9:occurrence:0002 | 18 | NEA公共事务办公室 / ALIGNED / A_B_C_REVIEW | NEA公共事务办公室 / ALIGNED / A_B_C_REVIEW |

NEA 0/1 (coverage 1.000000); baseline 0/1 (coverage 1.000000); paired W/T/L 0/1/0.

### The Healing Power of the Arts -> “艺术的疗愈力量”

Source pages: 1; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:0b917ca016f2:occurrence:0001 | 1 | 艺术的治愈力量 / ALIGNED / A_B_C_REVIEW | 艺术的疗愈力量 / ALIGNED / A_B_C_REVIEW |

NEA 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### Resounding Joy -> 回响之乐

Source pages: 4;5; status: SCORED; frozen pairs: 4; paired delta: 0.000000.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:10a95d89d768:occurrence:0001 | 4 | 回响之乐 / ALIGNED / A_B_C_REVIEW | 回响之乐 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:10a95d89d768:occurrence:0002 | 4 | 回响之乐 / ALIGNED / A_B_C_REVIEW | 回响之乐 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:10a95d89d768:occurrence:0003 | 5 | 回响之乐 / ALIGNED / A_B_C_REVIEW | 回响之乐 / ALIGNED / STRICT_LITERAL |
| term:NEA_Arts-whole-en:10a95d89d768:occurrence:0004 | 5 | N/A / NOT_SCORABLE / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |

NEA 2/2 (coverage 0.500000); baseline 2/2 (coverage 0.500000); paired W/T/L 0/2/0.

### Community Connections -> “社区联结”项目

Source pages: 2;3;4;5;6; status: SCORED; frozen pairs: 24; paired delta: -0.208333.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:1e2cf10fd076:occurrence:0001 | 2 | 社区连接项目 / ALIGNED / A_B_C_REVIEW | “社区联结”项目 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:1e2cf10fd076:occurrence:0002 | 3 | 社区连接项目 / ALIGNED / A_B_C_REVIEW | “社区联结”项目 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:1e2cf10fd076:occurrence:0003 | 4 | “社区联结”项目 / ALIGNED / A_B_C_REVIEW | “社区联结”项目 / ALIGNED / STRICT_LITERAL |
| term:NEA_Arts-whole-en:1e2cf10fd076:occurrence:0004 | 4 | “社区联结”项目 / ALIGNED / A_B_C_REVIEW | “社区联结”项
目 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:1e2cf10fd076:occurrence:0005 | 5 | “社区联结”项目 / ALIGNED / STRICT_LITERAL | “社区联结”项目 / ALIGNED / STRICT_LITERAL |
| term:NEA_Arts-whole-en:1e2cf10fd076:occurrence:0006 | 5 | “社区联结”项目 / ALIGNED / STRICT_LITERAL | “社区联结”项目 / ALIGNED / STRICT_LITERAL |
| term:NEA_Arts-whole-en:1e2cf10fd076:occurrence:0007 | 5 | 社区连接 / ALIGNED / A_B_C_REVIEW | 退伍军人社区联
结项目 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:1e2cf10fd076:occurrence:0008 | 6 | “社区联结”项目 / ALIGNED / STRICT_LITERAL | “社区联结”项目 / ALIGNED / A_B_C_REVIEW |

NEA 9/24 (coverage 1.000000); baseline 14/24 (coverage 1.000000); paired W/T/L 3/13/8.

### As You Like It -> 《皆大欢喜》

Source pages: 20;22;23; status: SCORED; frozen pairs: 3; paired delta: 0.000000.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:21de906c67b6:occurrence:0001 | 20 | 《皆大欢喜》 / ALIGNED / STRICT_LITERAL | 《皆大欢喜》 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:21de906c67b6:occurrence:0002 | 22 | 《皆大欢喜》 / ALIGNED / A_B_C_REVIEW | 《皆大欢喜》 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:21de906c67b6:occurrence:0003 | 23 | 《皆大欢喜》 / ALIGNED / A_B_C_REVIEW | 《皆大欢喜》 / ALIGNED / A_B_C_REVIEW |

NEA 3/3 (coverage 1.000000); baseline 3/3 (coverage 1.000000); paired W/T/L 0/3/0.

### Bridging the Urban-Rural Divide through Theater -> “以戏剧弥合城乡鸿沟”

Source pages: 2;19; status: SCORED; frozen pairs: 1; paired delta: 0.000000.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:28fc8d915725:occurrence:0001 | 2 | 以戏剧弥合城乡鸿沟 / ALIGNED / A_B_C_REVIEW | “以戏剧弥合城乡鸿沟” / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:28fc8d915725:occurrence:0002 | 19 | “以戏剧弥合城乡鸿沟” / ALIGNED / A_B_C_REVIEW | 以戏剧弥合城乡鸿沟 / ALIGNED / A_B_C_REVIEW |

NEA 0/1 (coverage 1.000000); baseline 0/1 (coverage 1.000000); paired W/T/L 0/1/0.

### Creative Forces -> “创意力量”计划

Source pages: 2;3;4;5;6;7;9;13;16; status: SCORED; frozen pairs: 96; paired delta: -0.031250.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:2c495e7bb93c:occurrence:0001 | 2 | 创意力量 / ALIGNED / A_B_C_REVIEW | 创意力量 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:2c495e7bb93c:occurrence:0002 | 2 | “创意力量”计划 / ALIGNED / A_B_C_REVIEW | “创意力量”计划 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:2c495e7bb93c:occurrence:0003 | 3 | “创意力量”计划 / ALIGNED / A_B_C_REVIEW | “创意力量”计划 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:2c495e7bb93c:occurrence:0004 | 4 | “创意力量”计划 / ALIGNED / A_B_C_REVIEW | “创意力量”计划 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:2c495e7bb93c:occurrence:0005 | 4 | 该计划 / ALIGNED / A_B_C_REVIEW | “创意力量”计划 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:2c495e7bb93c:occurrence:0006 | 4 | “创意力量”计划 / ALIGNED / A_B_C_REVIEW | “创意力量”计划 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:2c495e7bb93c:occurrence:0007 | 4 | “创意力量”计划 / ALIGNED / A_B_C_REVIEW | “创意力量”计划 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:2c495e7bb93c:occurrence:0008 | 5 | “创意力量”计划 / ALIGNED / A_B_C_REVIEW | 创意力量音乐治疗项目 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:2c495e7bb93c:occurrence:0009 | 6 | 创意力量 / ALIGNED / A_B_C_REVIEW | “创意力量”计划 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:2c495e7bb93c:occurrence:0010 | 6 | “创意力量”计划 / ALIGNED / A_B_C_REVIEW | “创意力量”计划 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:2c495e7bb93c:occurrence:0011 | 7 | “创意力量”计划 / ALIGNED / A_B_C_REVIEW | “创意力量”计划 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:2c495e7bb93c:occurrence:0012 | 9 | 创意力量计划 / ALIGNED / A_B_C_REVIEW | “创意力量”计划 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:2c495e7bb93c:occurrence:0013 | 9 | 创意力量 / ALIGNED / A_B_C_REVIEW | “创意力量”的面具制作项目 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:2c495e7bb93c:occurrence:0014 | 13 | “创意力量”计划 / ALIGNED / A_B_C_REVIEW | “创意力量”计划 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:2c495e7bb93c:occurrence:0015 | 16 | “创意力量”计划 / ALIGNED / A_B_C_REVIEW | “创意力量”合作伙伴关系 / ALIGNED / A_B_C_REVIEW |

NEA 45/96 (coverage 1.000000); baseline 48/96 (coverage 1.000000); paired W/T/L 20/53/23.

### post-traumatic stress disorder -> 创伤后应激障碍

Source pages: 3;9; status: SCORED; frozen pairs: 1; paired delta: 0.000000.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:2f6d20accccc:occurrence:0001 | 3 | 创伤后应激障碍 / ALIGNED / STRICT_LITERAL | 创伤后应激障碍 / ALIGNED / STRICT_LITERAL |
| term:NEA_Arts-whole-en:2f6d20accccc:occurrence:0002 | 9 | 创伤后应激障碍 / ALIGNED / STRICT_LITERAL | 创伤后应激障碍 / ALIGNED / A_B_C_REVIEW |

NEA 1/1 (coverage 1.000000); baseline 1/1 (coverage 1.000000); paired W/T/L 0/1/0.

### The Arts and Culture in Disaster Relief -> “灾害救援中的艺术与文化”

Source pages: 2;7; status: SCORED; frozen pairs: 1; paired delta: 0.000000.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:388582a33046:occurrence:0001 | 2 | 灾害救援中的艺术与文化 / ALIGNED / A_B_C_REVIEW | 灾害救援中的艺术与文化 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:388582a33046:occurrence:0002 | 7 | 灾害救援中的艺术与文化 / ALIGNED / A_B_C_REVIEW | 灾害救援中的艺术与文化 / ALIGNED / A_B_C_REVIEW |

NEA 1/1 (coverage 1.000000); baseline 1/1 (coverage 1.000000); paired W/T/L 0/1/0.

### National Institutes of Health -> 美国国立卫生研究院

Source pages: 16; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:3e6ccce6cb77:occurrence:0001 | 16 | 美国国立卫生研究院 / ALIGNED / STRICT_LITERAL | 美国国立卫生研究院 / ALIGNED / STRICT_LITERAL |

NEA 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### Advancing Recovery -> “推进复原”

Source pages: 2; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:51137d52942c:occurrence:0001 | 2 | 推进复原 / ALIGNED / A_B_C_REVIEW | 推进复原 / ALIGNED / A_B_C_REVIEW |

NEA 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### Shakespeare in the Streets -> “街头莎士比亚”项目

Source pages: 19;20; status: SCORED; frozen pairs: 4; paired delta: 0.000000.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:56e646c84930:occurrence:0001 | 19 | “街头莎士比亚”项目 / ALIGNED / A_B_C_REVIEW | “街头莎士比亚”项目 / ALIGNED / STRICT_LITERAL |
| term:NEA_Arts-whole-en:56e646c84930:occurrence:0002 | 19 | “街头莎士比亚”项目 / ALIGNED / A_B_C_REVIEW | “街头莎士比亚”项目 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:56e646c84930:occurrence:0003 | 20 | “街头莎士比亚”项目 / ALIGNED / A_B_C_REVIEW | “街头莎士比亚”项目 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:56e646c84930:occurrence:0004 | 20 | “街头莎士比亚”项目 / ALIGNED / A_B_C_REVIEW | “街头莎士比亚”项目 / ALIGNED / A_B_C_REVIEW |

NEA 4/4 (coverage 1.000000); baseline 4/4 (coverage 1.000000); paired W/T/L 0/4/0.

### Clackamas County Arts Alliance -> 克拉克默斯县艺术联盟

Source pages: 12;13; status: SCORED; frozen pairs: 1; paired delta: 0.000000.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:66270f4ee5fe:occurrence:0001 | 12 | 克拉克默斯县艺术联盟 / ALIGNED / STRICT_LITERAL | 克拉克默斯县艺术联盟 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:66270f4ee5fe:occurrence:0002 | 13 | 克拉克默斯县艺术联盟 / ALIGNED / STRICT_LITERAL | 克拉克默斯县艺术联盟 / ALIGNED / A_B_C_REVIEW |

NEA 1/1 (coverage 1.000000); baseline 1/1 (coverage 1.000000); paired W/T/L 0/1/0.

### Federal Emergency Management Agency -> 联邦紧急事务管理局

Source pages: 8; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:67bda268728f:occurrence:0001 | 8 | 联邦紧急事务管理局 / ALIGNED / A_B_C_REVIEW | 联邦紧急事务管理局 / ALIGNED / A_B_C_REVIEW |

NEA 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### A Public Health and Art Initiative to Help Prevent Suicide -> “一项助力预防自杀的公共卫生与艺术倡议”

Source pages: 2;12; status: SCORED; frozen pairs: 1; paired delta: N/A.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:69d4aed651f7:occurrence:0001 | 2 | N/A / NOT_SCORABLE / A_B_C_REVIEW | 一项助力预防自杀的公共卫生与艺术倡议 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:69d4aed651f7:occurrence:0002 | 12 | 一个公共卫生与艺术倡议，旨在帮
助预防自杀 / ALIGNED / A_B_C_REVIEW | 一项公共卫生与艺术倡议，旨在帮
助预防自杀 / ALIGNED / A_B_C_REVIEW |

NEA 0/0 (coverage 0.000000); baseline 0/1 (coverage 1.000000); paired W/T/L 0/0/0.

### National Endowment for the Arts -> 美国国家艺术基金会

Source pages: 1;2;4;5;8;9;12;16;17;19;24; status: SCORED; frozen pairs: 112; paired delta: 0.071429.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:704db9c19a61:occurrence:0001 | 1 | 美国国家艺术基金会 / ALIGNED / A_B_C_REVIEW | 美国国家艺术基金会 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:704db9c19a61:occurrence:0002 | 2 | 美国国家艺术基金会 / ALIGNED / A_B_C_REVIEW | 美国国家艺术基金
会 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:704db9c19a61:occurrence:0003 | 2 | 美国国家艺术基金会 / ALIGNED / A_B_C_REVIEW | 美国国家艺术基金
会 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:704db9c19a61:occurrence:0004 | 4 | 美国国家艺
术基金会 / ALIGNED / A_B_C_REVIEW | 美国国家艺
术基金会 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:704db9c19a61:occurrence:0005 | 5 | 美
国国家艺术基金会 / ALIGNED / A_B_C_REVIEW | 美国国家艺
术基金会 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:704db9c19a61:occurrence:0006 | 8 | 美国国家艺术基金会 / ALIGNED / A_B_C_REVIEW | 美国国家艺术基金会 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:704db9c19a61:occurrence:0007 | 8 | 美国国家艺术基金会 / ALIGNED / A_B_C_REVIEW | 美国国家艺术基金会 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:704db9c19a61:occurrence:0008 | 8 | 美国国家艺术基金会 / ALIGNED / A_B_C_REVIEW | 美国国家艺术基金会 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:704db9c19a61:occurrence:0009 | 8 | 美国国家艺术基金会 / ALIGNED / A_B_C_REVIEW | 美国国家艺术基金会 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:704db9c19a61:occurrence:0010 | 9 | 美国国家艺术基金会 / ALIGNED / A_B_C_REVIEW | 美国国家艺术基金会 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:704db9c19a61:occurrence:0011 | 12 | 美国国家艺术
基金会 / ALIGNED / A_B_C_REVIEW | 美国国家艺术基金
会 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:704db9c19a61:occurrence:0012 | 16 | 美
国国家艺术基金会 / ALIGNED / A_B_C_REVIEW | 美国国家艺术基金会 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:704db9c19a61:occurrence:0013 | 17 | 美国国家艺术基金会 / ALIGNED / A_B_C_REVIEW | 美国国家艺术基金会 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:704db9c19a61:occurrence:0014 | 19 | 美国国家艺术基金会 / ALIGNED / A_B_C_REVIEW | 美国国家艺术基金会 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:704db9c19a61:occurrence:0015 | 24 | 美国国家艺术基金会 / ALIGNED / A_B_C_REVIEW | 美国国家艺术基金会 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:704db9c19a61:occurrence:0016 | 24 | 美国国家艺术基金会 / ALIGNED / A_B_C_REVIEW | 美国国家艺术基金会 / ALIGNED / A_B_C_REVIEW |

NEA 59/112 (coverage 1.000000); baseline 51/112 (coverage 1.000000); paired W/T/L 21/78/13.

### clinic-to-community continuum -> 临床到社区连续服务体系

Source pages: 6; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:7426f43df04c:occurrence:0001 | 6 | 诊所
与社区的连续性 / ALIGNED / A_B_C_REVIEW | 临床到社区连续服务体系 / ALIGNED / A_B_C_REVIEW |

NEA 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### traumatic brain injury -> 创伤性脑损伤

Source pages: 3;6;16; status: SCORED; frozen pairs: 3; paired delta: 0.000000.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:771a55e451f3:occurrence:0001 | 3 | 创伤性脑损伤 / ALIGNED / A_B_C_REVIEW | 创伤性脑损伤 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:771a55e451f3:occurrence:0002 | 6 | 创伤性脑损伤 / ALIGNED / A_B_C_REVIEW | 创伤性脑损伤 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:771a55e451f3:occurrence:0003 | 16 | 创伤性脑损伤 / ALIGNED / A_B_C_REVIEW | 创伤性脑损伤 / ALIGNED / A_B_C_REVIEW |

NEA 3/3 (coverage 1.000000); baseline 3/3 (coverage 1.000000); paired W/T/L 0/3/0.

### Creativity Connects -> “创意联结”

Source pages: 17;21; status: SCORED; frozen pairs: 1; paired delta: 0.000000.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:7938992040f8:occurrence:0001 | 17 | “创意联结” / ALIGNED / STRICT_LITERAL | “创意联结” / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:7938992040f8:occurrence:0002 | 21 | “创意联结” / ALIGNED / STRICT_LITERAL | “创意联结” / ALIGNED / A_B_C_REVIEW |

NEA 1/1 (coverage 1.000000); baseline 1/1 (coverage 1.000000); paired W/T/L 0/1/0.

### Semper Sound -> 恒久之声

Source pages: 4;5; status: SCORED; frozen pairs: 1; paired delta: 1.000000.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:8272c91aa6f4:occurrence:0001 | 4 | 恒久之声 / ALIGNED / STRICT_LITERAL | 恒久之声 / ALIGNED / STRICT_LITERAL |
| term:NEA_Arts-whole-en:8272c91aa6f4:occurrence:0002 | 5 | 恒久之声 / ALIGNED / STRICT_LITERAL | 恒久之声乐队 / ALIGNED / A_B_C_REVIEW |

NEA 1/1 (coverage 1.000000); baseline 0/1 (coverage 1.000000); paired W/T/L 1/0/0.

### Heritage Emergency National Task Force -> 国家遗产应急工作组

Source pages: 8; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:876b3b6f2e94:occurrence:0001 | 8 | 国家遗产应急工作组 / ALIGNED / STRICT_LITERAL | 国家遗产应急工作组 / ALIGNED / A_B_C_REVIEW |

NEA 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### Sound Health -> “声音健康”计划

Source pages: 16; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:92e6781b6fee:occurrence:0001 | 16 | “声音健康”计
划 / ALIGNED / A_B_C_REVIEW | “声音健康”计划 / ALIGNED / STRICT_LITERAL |

NEA 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### Options for Healing -> “疗愈之选”

Source pages: 2; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:99a11fa1a998:occurrence:0001 | 2 | “疗愈之选” / ALIGNED / A_B_C_REVIEW | 疗愈之选 / ALIGNED / A_B_C_REVIEW |

NEA 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### The Power of Music in a Healthcare Setting -> “医疗环境中的音乐力量”

Source pages: 2;16; status: SCORED; frozen pairs: 1; paired delta: 0.000000.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:99f8b027b987:occurrence:0001 | 2 | “医疗环境中的音乐力量” / ALIGNED / A_B_C_REVIEW | “医疗环境中的音乐力量” / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:99f8b027b987:occurrence:0002 | 16 | “医疗环境中的音乐力量” / ALIGNED / A_B_C_REVIEW | “医疗环境中的音乐力量” / ALIGNED / A_B_C_REVIEW |

NEA 1/1 (coverage 1.000000); baseline 1/1 (coverage 1.000000); paired W/T/L 0/1/0.

### National Council on the Arts -> 国家艺术委员会

Source pages: 2; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:9a09b390bf7b:occurrence:0001 | 2 | 国家艺术委员会 / ALIGNED / STRICT_LITERAL | 国家艺术委员会 / ALIGNED / STRICT_LITERAL |

NEA 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### Live Through This -> “活着走过”

Source pages: 13; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:9b54c9a9b081:occurrence:0001 | 13 | “活着走过” / ALIGNED / A_B_C_REVIEW | 《活着走过》 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:9b54c9a9b081:occurrence:0002 | 13 | ‘活着走过’ / ALIGNED / A_B_C_REVIEW | 《活着走过》 / ALIGNED / A_B_C_REVIEW |

NEA 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### National Coalition for Arts Preparedness and Emergency Response -> 全国艺术备灾与应急响应联盟

Source pages: 8; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:a2112c142aaa:occurrence:0001 | 8 | 全国艺术备灾与应急响应联盟 / ALIGNED / A_B_C_REVIEW | 全国艺术备灾与应急响应联盟 / ALIGNED / STRICT_LITERAL |

NEA 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### Ask the Question -> “问出那个问题”

Source pages: 2;12;13;14;15; status: SCORED; frozen pairs: 150; paired delta: 0.320000.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0001 | 2 | 问出那个问题 / ALIGNED / A_B_C_REVIEW | 问出那个问题 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0002 | 12 | “问出那个问题” / ALIGNED / STRICT_LITERAL | “问出那个问题” / ALIGNED / STRICT_LITERAL |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0003 | 12 | “问出那个问题” / ALIGNED / A_B_C_REVIEW | “问出那个问题” / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0004 | 12 | 问出那个问题 / ALIGNED / A_B_C_REVIEW | 问出那个问题 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0005 | 13 | “问出那个问题” / ALIGNED / A_B_C_REVIEW | “问出那个问
题” / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0006 | 13 | “问出那个问题” / ALIGNED / A_B_C_REVIEW | “问出那个问题” / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0007 | 13 | “问出那个问题” / ALIGNED / A_B_C_REVIEW | “问出那个问题” / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0008 | 13 | “问出那个问题” / ALIGNED / A_B_C_REVIEW | “问出那个问题” / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0009 | 13 | “问出那个问题” / ALIGNED / A_B_C_REVIEW | “问出那个问题” / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0010 | 13 | 问出那个问题 / ALIGNED / A_B_C_REVIEW | 问出那个问题 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0011 | 13 | “问出那个问题” / ALIGNED / A_B_C_REVIEW | 问出那个
问题 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0012 | 14 | “问出那个问题” / ALIGNED / STRICT_LITERAL | “问出那个问题” / ALIGNED / STRICT_LITERAL |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0013 | 14 | “问出那个问题” / ALIGNED / STRICT_LITERAL | “问出那个问题” / ALIGNED / STRICT_LITERAL |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0014 | 14 | “问出那个问题” / ALIGNED / STRICT_LITERAL | “问出那个
问题” / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0015 | 14 | “问出那个问题” / ALIGNED / A_B_C_REVIEW | “问出那个问
题” / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0016 | 15 | “问出那个问题” / ALIGNED / A_B_C_REVIEW | 问出那个问题 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0017 | 15 | “问出那个问题” / ALIGNED / A_B_C_REVIEW | “问出那个问题” / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0018 | 15 | “问出那个问题” / ALIGNED / A_B_C_REVIEW | “问出那个问题” / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0019 | 15 | “问出那个问题” / ALIGNED / A_B_C_REVIEW | “问出那个问题” / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0020 | 15 | “问出那个问题” / ALIGNED / A_B_C_REVIEW | “问出那个问题” / ALIGNED / A_B_C_REVIEW |

NEA 107/150 (coverage 1.000000); baseline 59/150 (coverage 1.000000); paired W/T/L 51/96/3.

### South Dakota Symphony Orchestra -> 南达科他交响乐团

Source pages: 16;17;18; status: SCORED; frozen pairs: 3; paired delta: 0.000000.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:b3c4e6dc6446:occurrence:0001 | 16 | 南达科他交响乐团 / ALIGNED / STRICT_LITERAL | 南达科他交响乐团 / ALIGNED / STRICT_LITERAL |
| term:NEA_Arts-whole-en:b3c4e6dc6446:occurrence:0002 | 17 | 南达科他交响乐团 / ALIGNED / A_B_C_REVIEW | 南达科他交响乐团 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:b3c4e6dc6446:occurrence:0003 | 18 | 南达科他交响乐团 / ALIGNED / A_B_C_REVIEW | 南达科他交响乐团 / ALIGNED / STRICT_LITERAL |

NEA 3/3 (coverage 1.000000); baseline 3/3 (coverage 1.000000); paired W/T/L 0/3/0.

### John F. Kennedy Center for Performing Arts -> 约翰·F·肯尼迪表演艺术中心

Source pages: 16; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:b64dcf7ea062:occurrence:0001 | 16 | 约翰·F·肯尼迪表演艺术中心 / ALIGNED / STRICT_LITERAL | 约翰·F·肯尼迪表演艺术中心 / ALIGNED / STRICT_LITERAL |

NEA 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### Music as Medicine -> “音乐即良药”

Source pages: 2;16;17;18; status: SCORED; frozen pairs: 65; paired delta: -0.333333.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0001 | 2 | 音乐即良药 / ALIGNED / A_B_C_REVIEW | 音乐即良药 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0002 | 16 | 音乐 即良药 / ALIGNED / A_B_C_REVIEW | “音乐即良药” / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0003 | 16 | “音乐即良药” / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0004 | 17 | N/A / OMITTED / A_B_C_REVIEW | “音乐即良药” / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0005 | 17 | N/A / OMITTED / A_B_C_REVIEW | “音乐即良药” / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0006 | 17 | N/A / OMITTED / A_B_C_REVIEW | “音乐即良药” / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0007 | 17 | N/A / OMITTED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0008 | 17 | N/A / NOT_SCORABLE / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0009 | 18 | N/A / OMITTED / A_B_C_REVIEW | “音乐即良药” / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0010 | 18 | N/A / OMITTED / A_B_C_REVIEW | “音乐即良药” / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0011 | 18 | N/A / OMITTED / A_B_C_REVIEW | “音乐即良药” / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0012 | 18 | “音乐即良药” / ALIGNED / A_B_C_REVIEW | “音乐即良药” / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0013 | 18 | N/A / OMITTED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0014 | 18 | N/A / OMITTED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |

NEA 1/5 (coverage 0.076923); baseline 19/27 (coverage 0.415385); paired W/T/L 0/2/1.

### Only Connect -> “唯有联结”

Source pages: 2;19; status: SCORED; frozen pairs: 1; paired delta: -1.000000.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:d60648442553:occurrence:0001 | 2 | 唯有联结 / ALIGNED / A_B_C_REVIEW | 唯有联结 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:d60648442553:occurrence:0002 | 19 | “唯有联结” / ALIGNED / A_B_C_REVIEW | 唯有联结 / ALIGNED / A_B_C_REVIEW |

NEA 0/1 (coverage 1.000000); baseline 1/1 (coverage 1.000000); paired W/T/L 0/0/1.

### creative arts therapy -> 创意艺术疗法

Source pages: 2;9;13; status: SCORED; frozen pairs: 3; paired delta: 0.000000.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:d8a9e7c42568:occurrence:0001 | 2 | 创意艺术疗法 / ALIGNED / STRICT_LITERAL | 创意艺术疗法 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:d8a9e7c42568:occurrence:0002 | 9 | 创意艺术疗法 / ALIGNED / A_B_C_REVIEW | 创意艺术疗法 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:d8a9e7c42568:occurrence:0003 | 13 | 创意艺术疗法 / ALIGNED / STRICT_LITERAL | 创意艺术疗法 / ALIGNED / STRICT_LITERAL |

NEA 3/3 (coverage 1.000000); baseline 3/3 (coverage 1.000000); paired W/T/L 0/3/0.

### Shakespeare Festival St. Louis -> 圣路易斯莎士比亚戏剧节

Source pages: 19;20; status: SCORED; frozen pairs: 4; paired delta: 0.000000.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:f0d959d49bac:occurrence:0001 | 19 | 圣路易斯莎士比亚戏剧节 / ALIGNED / A_B_C_REVIEW | 圣路易斯莎士比亚戏剧节 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:f0d959d49bac:occurrence:0002 | 20 | 圣路易斯莎士比亚戏剧节 / ALIGNED / A_B_C_REVIEW | N/A / OMITTED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:f0d959d49bac:occurrence:0003 | 20 | 圣路易斯莎士比亚戏剧节 / ALIGNED / A_B_C_REVIEW | 圣路易斯莎士比亚戏剧节 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:f0d959d49bac:occurrence:0004 | 20 | N/A / OMITTED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:f0d959d49bac:occurrence:0005 | 20 | 圣路易斯莎士比亚戏剧节 / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |

NEA 3/3 (coverage 0.750000); baseline 1/1 (coverage 0.250000); paired W/T/L 0/1/0.

### NEA Arts -> 《NEA艺术》

Source pages: 2; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:f2f04b4f97e3:occurrence:0001 | 2 | 《NEA艺术》 / ALIGNED / A_B_C_REVIEW | 《NEA艺术》 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:f2f04b4f97e3:occurrence:0002 | 2 | 国家艺术基金会工作人员 / ALIGNED / A_B_C_REVIEW | 《NEA艺术》 / ALIGNED / A_B_C_REVIEW |

NEA 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### Arts Endowment -> 美国国家艺术基金会

Source pages: 2;8;10;13;16;21;23; status: SCORED; frozen pairs: 41; paired delta: -0.333333.

| occurrence | source page | NEA span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:NEA_Arts-whole-en:f9375426b44d:occurrence:0001 | 2 | 美国国家艺术基金会 / ALIGNED / A_B_C_REVIEW | 艺术基金会 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:f9375426b44d:occurrence:0002 | 2 | 美国国家艺术基金会 / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:f9375426b44d:occurrence:0003 | 8 | 美国国家艺术基金会 / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:f9375426b44d:occurrence:0004 | 8 | 艺术基金会 / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:f9375426b44d:occurrence:0005 | 8 | 艺术基金 / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:f9375426b44d:occurrence:0006 | 10 | 美国国家艺术基金会 / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:f9375426b44d:occurrence:0007 | 13 | 美国国
家艺术基金会 / ALIGNED / A_B_C_REVIEW | 艺术基金会 / ALIGNED / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:f9375426b44d:occurrence:0008 | 16 | 艺术基金会 / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:f9375426b44d:occurrence:0009 | 21 | 美
国国家艺术基金会 / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:NEA_Arts-whole-en:f9375426b44d:occurrence:0010 | 23 | 美国国家艺
术基金会 / ALIGNED / A_B_C_REVIEW | 美国国家艺术基金会 / ALIGNED / A_B_C_REVIEW |

NEA 6/41 (coverage 1.000000); baseline 1/3 (coverage 0.073171); paired W/T/L 0/2/1.
