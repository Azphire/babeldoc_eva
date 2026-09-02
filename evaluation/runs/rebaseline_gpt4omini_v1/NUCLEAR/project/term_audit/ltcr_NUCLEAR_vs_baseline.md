# NUCLEAR vs baseline cross-page LTCR

LTCR below measures only equality of observed target spans across frozen cross-page source-occurrence pairs. The both-prescribed rates diagnose whether both occurrences also use the human-prescribed target; they never replace LTCR.

## Document micro results

| document | direction | frozen | NUCLEAR scorable | NUCLEAR LTCR | NUCLEAR both prescribed | baseline scorable | baseline LTCR | baseline both prescribed | paired | paired delta | W/T/L |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| nuclear-fuel-cycle-bulletin-zh | ZH_TO_EN | 6188 | 6093 | 0.746923 | 0.697522 | 4389 | 0.733652 | 0.682160 | 4331 | -0.017548 | 379/3497/455 |

## Corpus

Frozen pairs: 6188; NUCLEAR scorable 6093 (coverage 0.984648, LTCR 0.746923); baseline scorable 4389 (coverage 0.709276, LTCR 0.733652).

Paired intersection: 4331 pairs; NUCLEAR LTCR 0.723620; baseline LTCR 0.741168; delta -0.017548; W/T/L 379/3497/455.

## nuclear-fuel-cycle-bulletin-zh

### 原子能机构保障 -> IAEA safeguards

Source pages: 24;25;32; status: SCORED; frozen pairs: 5; paired delta: N/A.

| occurrence | source page | NUCLEAR span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:nuclear-fuel-cycle-bulletin-zh:029d0bddc600:occurrence:0001 | 24 | IAEA safeguards / ALIGNED / A_B_C_REVIEW | IAEA safeguards / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:029d0bddc600:occurrence:0002 | 24 | IAEA Safeguards / ALIGNED / A_B_C_REVIEW | IAEA safeguards / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:029d0bddc600:occurrence:0003 | 25 | IAEA safeguards / ALIGNED / STRICT_LITERAL | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:029d0bddc600:occurrence:0004 | 32 | IAEA safeguards / ALIGNED / STRICT_LITERAL | N/A / NOT_SCORABLE / A_B_C_REVIEW |

NUCLEAR 5/5 (coverage 1.000000); baseline 0/0 (coverage 0.000000); paired W/T/L 0/0/0.

### 高放废物 -> high level waste

Source pages: 2;5;16;17; status: SCORED; frozen pairs: 18; paired delta: -0.222222.

| occurrence | source page | NUCLEAR span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:nuclear-fuel-cycle-bulletin-zh:0821e6376e8d:occurrence:0001 | 2 | high level waste / ALIGNED / A_B_C_REVIEW | high level waste / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:0821e6376e8d:occurrence:0002 | 2 | high level waste / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:0821e6376e8d:occurrence:0003 | 5 | High level waste / ALIGNED / A_B_C_REVIEW | High level waste / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:0821e6376e8d:occurrence:0004 | 5 | high level waste / ALIGNED / A_B_C_REVIEW | high level waste / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:0821e6376e8d:occurrence:0005 | 16 | High-Level Waste / ALIGNED / A_B_C_REVIEW | High-Level Waste / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:0821e6376e8d:occurrence:0006 | 17 | high-level waste / ALIGNED / A_B_C_REVIEW | high level waste / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:0821e6376e8d:occurrence:0007 | 17 | high-level waste / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |

NUCLEAR 6/18 (coverage 1.000000); baseline 5/9 (coverage 0.500000); paired W/T/L 1/5/3.

### 附加议定书 -> Additional Protocol (AP)

Source pages: 2;24;25; status: SCORED; frozen pairs: 27; paired delta: 0.000000.

| occurrence | source page | NUCLEAR span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:nuclear-fuel-cycle-bulletin-zh:0cb397e13cd9:occurrence:0001 | 2 | Additional Protocol (AP) / ALIGNED / A_B_C_REVIEW | Additional Protocol (AP) / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:0cb397e13cd9:occurrence:0002 | 24 | Additional Protocol (AP) / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:0cb397e13cd9:occurrence:0003 | 24 | Additional Protocol / ALIGNED / A_B_C_REVIEW | Additional Protocol / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:0cb397e13cd9:occurrence:0004 | 24 | Additional Protocol / ALIGNED / A_B_C_REVIEW | Additional Protocol (AP) / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:0cb397e13cd9:occurrence:0005 | 24 | Additional Protocol / ALIGNED / A_B_C_REVIEW | Additional Protocol (AP) / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:0cb397e13cd9:occurrence:0006 | 24 | Additional Protocol / ALIGNED / A_B_C_REVIEW | additional protocol / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:0cb397e13cd9:occurrence:0007 | 24 | Additional Protocol / ALIGNED / A_B_C_REVIEW | additional protocol / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:0cb397e13cd9:occurrence:0008 | 25 | Additional Protocol (AP) / ALIGNED / A_B_C_REVIEW | Additional Protocol / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:0cb397e13cd9:occurrence:0009 | 25 | Additional Protocol / ALIGNED / A_B_C_REVIEW | Additional Protocol / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:0cb397e13cd9:occurrence:0010 | 25 | Additional Protocol / ALIGNED / A_B_C_REVIEW | Additional Protocol / ALIGNED / A_B_C_REVIEW |

NUCLEAR 13/27 (coverage 1.000000); baseline 11/23 (coverage 0.851852); paired W/T/L 5/13/5.

### 低浓铀 -> low enriched uranium (LEU)

Source pages: 2;9;10;11;12; status: SCORED; frozen pairs: 100; paired delta: 0.048780.

| occurrence | source page | NUCLEAR span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:nuclear-fuel-cycle-bulletin-zh:2321889143fb:occurrence:0001 | 2 | low enriched uranium / ALIGNED / A_B_C_REVIEW | low enriched uranium (LE
U) / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2321889143fb:occurrence:0002 | 9 | Low Enriched Uranium / ALIGNED / A_B_C_REVIEW | low enriched uranium / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2321889143fb:occurrence:0003 | 9 | Low Enriched Uranium / ALIGNED / A_B_C_REVIEW | low enriched uranium / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2321889143fb:occurrence:0004 | 9 | low enriched uranium / ALIGNED / A_B_C_REVIEW | low enriched uranium / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2321889143fb:occurrence:0005 | 9 | low enriched uranium / ALIGNED / A_B_C_REVIEW | low enriched uranium / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2321889143fb:occurrence:0006 | 9 | low enriched uranium / ALIGNED / A_B_C_REVIEW | low enriched uranium / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2321889143fb:occurrence:0007 | 9 | Low Enriched Uranium / ALIGNED / A_B_C_REVIEW | low enriched uranium / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2321889143fb:occurrence:0008 | 9 | low enriched uranium / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2321889143fb:occurrence:0009 | 9 | low enriched uranium / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2321889143fb:occurrence:0010 | 10 | low-enriched uranium / ALIGNED / A_B_C_REVIEW | Low Enriched Uranium / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2321889143fb:occurrence:0011 | 10 | low enriched uranium / ALIGNED / A_B_C_REVIEW | low enriched uranium / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2321889143fb:occurrence:0012 | 10 | low enriched uranium / ALIGNED / A_B_C_REVIEW | low enriched uranium / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2321889143fb:occurrence:0013 | 10 | low enriched uranium / ALIGNED / A_B_C_REVIEW | low enriched uranium / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2321889143fb:occurrence:0014 | 11 | low enriched uranium / ALIGNED / A_B_C_REVIEW | low enriched uranium / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2321889143fb:occurrence:0015 | 11 | low enriched uranium / ALIGNED / A_B_C_REVIEW | low enriched uranium / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2321889143fb:occurrence:0016 | 12 | Low-Enriched Uranium / ALIGNED / A_B_C_REVIEW | Low Enriched Uranium (LEU) / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2321889143fb:occurrence:0017 | 12 | low enriched uranium / ALIGNED / A_B_C_REVIEW | low enriched uranium / ALIGNED / A_B_C_REVIEW |

NUCLEAR 74/100 (coverage 1.000000); baseline 56/82 (coverage 0.820000); paired W/T/L 13/60/9.

### 乏燃料 -> spent fuel

Source pages: 2;4;5;6;7;8;14;15;16;17;20;23;27; status: SCORED; frozen pairs: 714; paired delta: 0.144000.

| occurrence | source page | NUCLEAR span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0001 | 2 | spent fuel / ALIGNED / A_B_C_REVIEW | spent fuel / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0002 | 2 | spent fuel / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0003 | 4 | spent fuel / ALIGNED / STRICT_LITERAL | spent fuel / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0004 | 5 | spent fuel / ALIGNED / A_B_C_REVIEW | Spent Fuel / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0005 | 5 | spent fuel / ALIGNED / A_B_C_REVIEW | spent fuel / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0006 | 5 | spent fuel / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0007 | 5 | Spent fuel / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0008 | 5 | spent fuel / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0009 | 5 | spent fuel / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0010 | 5 | spent fuel / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0011 | 5 | spent fuel / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0012 | 5 | N/A / NOT_SCORABLE / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0013 | 6 | spent fuel / ALIGNED / A_B_C_REVIEW | spent fuel / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0014 | 7 | spent fuel / ALIGNED / STRICT_LITERAL | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0015 | 8 | spent fuel / ALIGNED / STRICT_LITERAL | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0016 | 14 | spent fuel / ALIGNED / A_B_C_REVIEW | spent nuclear fuel / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0017 | 14 | spent fuel / ALIGNED / A_B_C_REVIEW | spent nuclear fuel / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0018 | 14 | spent nuclear fuel / ALIGNED / A_B_C_REVIEW | spent nuclear fuel / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0019 | 14 | spent fuel / ALIGNED / A_B_C_REVIEW | spent fuel / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0020 | 14 | spent fuel / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0021 | 14 | spent fuel / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0022 | 14 | spent fuel / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0023 | 14 | spent fuel / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0024 | 15 | spent fuel / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0025 | 15 | spent fuel / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0026 | 16 | Fuel / ALIGNED / A_B_C_REVIEW | Spent Fuel / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0027 | 16 | spent fuel / ALIGNED / A_B_C_REVIEW | Spent fuel / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0028 | 16 | spent fuel / ALIGNED / A_B_C_REVIEW | spent fuel / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0029 | 16 | spent fuel / ALIGNED / A_B_C_REVIEW | spent fuel / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0030 | 16 | spent fuel / ALIGNED / A_B_C_REVIEW | spent fuel / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0031 | 16 | spent fuel / ALIGNED / A_B_C_REVIEW | spent fuel / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0032 | 16 | spent fuel / ALIGNED / A_B_C_REVIEW | spent fuel / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0033 | 16 | spent fuel / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0034 | 16 | spent fuel / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0035 | 17 | spent fuel / ALIGNED / A_B_C_REVIEW | spent fuel / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0036 | 17 | spent fuel / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0037 | 20 | spent fuel / ALIGNED / A_B_C_REVIEW | spent fuel / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0038 | 23 | spent fuel / ALIGNED / STRICT_LITERAL | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0039 | 27 | spent fuel / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0040 | 27 | spent fuel / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2a9f53ff1168:occurrence:0041 | 27 | spent nuclear fuel / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |

NUCLEAR 586/682 (coverage 0.955182); baseline 83/125 (coverage 0.175070); paired W/T/L 26/91/8.

### 全面保障协定 -> comprehensive safeguards agreement (CSA)

Source pages: 24; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | NUCLEAR span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:nuclear-fuel-cycle-bulletin-zh:2b3d0c94b503:occurrence:0001 | 24 | comprehensive safeguards agreement / ALIGNED / A_B_C_REVIEW | comprehensive safeguards agreement / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2b3d0c94b503:occurrence:0002 | 24 | N/A / OMITTED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:2b3d0c94b503:occurrence:0003 | 24 | comprehensive safeguards agreements / ALIGNED / A_B_C_REVIEW | comprehensive safeguards agreement (CSA) / ALIGNED / STRICT_LITERAL |

NUCLEAR 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 经合组织核能机构 -> OECD Nuclear Energy Agency

Source pages: 6;23; status: SCORED; frozen pairs: 1; paired delta: 0.000000.

| occurrence | source page | NUCLEAR span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:nuclear-fuel-cycle-bulletin-zh:3eb89d979651:occurrence:0001 | 6 | OECD Nuclear Energy Agency / ALIGNED / A_B_C_REVIEW | OECD Nuclear Energy Agency / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:3eb89d979651:occurrence:0002 | 23 | OECD Nuclear Energy Agency / ALIGNED / STRICT_LITERAL | OECD Nuclear Energy Agency / ALIGNED / STRICT_LITERAL |

NUCLEAR 1/1 (coverage 1.000000); baseline 1/1 (coverage 1.000000); paired W/T/L 0/1/0.

### 高丰度低浓铀 -> high assay low enriched uranium (HALEU)

Source pages: 2;3;6;10;11;12;13;34; status: SCORED; frozen pairs: 266; paired delta: 0.138889.

| occurrence | source page | NUCLEAR span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:nuclear-fuel-cycle-bulletin-zh:41a1a360d552:occurrence:0001 | 2 | high assay low enriched uranium (HALEU) / ALIGNED / STRICT_LITERAL | High assay low enriched uranium / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:41a1a360d552:occurrence:0002 | 2 | high assay low enriched uranium (HALEU) / ALIGNED / STRICT_LITERAL | High assay low enriched uranium / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:41a1a360d552:occurrence:0003 | 2 | high assay low enriched uranium (HALEU) / ALIGNED / STRICT_LITERAL | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:41a1a360d552:occurrence:0004 | 3 | high assay low enriched uranium (HALEU) / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:41a1a360d552:occurrence:0005 | 6 | High assay low enriched uranium(HALEU) / ALIGNED / A_B_C_REVIEW | High assay low enriched 
uranium(HALEU) / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:41a1a360d552:occurrence:0006 | 10 | high-assay low-enriched uranium / ALIGNED / A_B_C_REVIEW | High Assay Low Enriched Uranium / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:41a1a360d552:occurrence:0007 | 10 | high assay low enriched uranium / ALIGNED / A_B_C_REVIEW | high 
assay low enriched 
uranium / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:41a1a360d552:occurrence:0008 | 10 | high assay low enriched uranium / ALIGNED / A_B_C_REVIEW | high 
assay low enriched 
uranium / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:41a1a360d552:occurrence:0009 | 10 | high assay low enriched uranium / ALIGNED / A_B_C_REVIEW | high assay lo
w enriched uranium / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:41a1a360d552:occurrence:0010 | 10 | high assay low enriched uranium / ALIGNED / A_B_C_REVIEW | high assay low 
enriched uranium / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:41a1a360d552:occurrence:0011 | 10 | high-assay low-enriched uranium / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:41a1a360d552:occurrence:0012 | 11 | high assay low enriched uranium (LEU) / ALIGNED / A_B_C_REVIEW | high assay low enriched uranium (HALEU) / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:41a1a360d552:occurrence:0013 | 11 | high assay low enriched uranium (LEU) / ALIGNED / A_B_C_REVIEW | high assay low enriched uranium (HALEU) / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:41a1a360d552:occurrence:0014 | 11 | high assay low enriched uranium / ALIGNED / A_B_C_REVIEW | high assay low enriched 
uranium (HALEU) / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:41a1a360d552:occurrence:0015 | 11 | high assay low enriched uranium / ALIGNED / A_B_C_REVIEW | high 
assay low enriched 
uranium (HALEU) / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:41a1a360d552:occurrence:0016 | 11 | high assay low enriched uranium / ALIGNED / A_B_C_REVIEW | high assay low 
enriched uranium (HALEU) / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:41a1a360d552:occurrence:0017 | 11 | high assay low enriched uranium / ALIGNED / A_B_C_REVIEW | high assay low enriched 
uranium (HALEU) / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:41a1a360d552:occurrence:0018 | 11 | high assay low enriched uranium / ALIGNED / A_B_C_REVIEW | high assay low enriched 
uranium (HALEU) / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:41a1a360d552:occurrence:0019 | 11 | high assay low enriched uranium (HALEU) / ALIGNED / A_B_C_REVIEW | high assay low enriched uranium (HALEU) / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:41a1a360d552:occurrence:0020 | 11 | HALEU / ALIGNED / A_B_C_REVIEW | high assay low enriched uranium (HALEU) / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:41a1a360d552:occurrence:0021 | 11 | HALEU / ALIGNED / A_B_C_REVIEW | high assay low enriched uranium (HALEU) / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:41a1a360d552:occurrence:0022 | 11 | N/A / NOT_SCORABLE / A_B_C_REVIEW | high assay low enriched uranium (HALEU) / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:41a1a360d552:occurrence:0023 | 11 | HALEU / ALIGNED / A_B_C_REVIEW | high assay low enriched uranium (HALEU) / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:41a1a360d552:occurrence:0024 | 12 | high assay low enriched uranium / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:41a1a360d552:occurrence:0025 | 12 | high assay low enriched uranium / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:41a1a360d552:occurrence:0026 | 13 | high assay low enriched uranium / ALIGNED / A_B_C_REVIEW | high assay 
low enriched 
uranium / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:41a1a360d552:occurrence:0027 | 34 | high assay low enriched uranium / ALIGNED / A_B_C_REVIEW | high assay low enriched uranium / ALIGNED / A_B_C_REVIEW |

NUCLEAR 68/251 (coverage 0.943609); baseline 21/154 (coverage 0.578947); paired W/T/L 34/96/14.

### 乏核燃料 -> spent nuclear fuel

Source pages: 2;14;15;27; status: SCORED; frozen pairs: 17; paired delta: 0.000000.

| occurrence | source page | NUCLEAR span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:nuclear-fuel-cycle-bulletin-zh:524303ee7a4b:occurrence:0001 | 2 | spent nuclear fuel / ALIGNED / STRICT_LITERAL | Spent nuclear fuel / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:524303ee7a4b:occurrence:0002 | 2 | spent nuclear fuel / ALIGNED / STRICT_LITERAL | Spent nuclear fuel / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:524303ee7a4b:occurrence:0003 | 2 | spent nuclear fuel / ALIGNED / STRICT_LITERAL | spent nuclear fuel / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:524303ee7a4b:occurrence:0004 | 14 | Spent Nuclear Fuel / ALIGNED / A_B_C_REVIEW | spent nuclear fuel / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:524303ee7a4b:occurrence:0005 | 14 | spent nuclear fuel / ALIGNED / A_B_C_REVIEW | spent nuclear fuel / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:524303ee7a4b:occurrence:0006 | 15 | spent nuclear fuel / ALIGNED / A_B_C_REVIEW | spent nuclear fuel / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:524303ee7a4b:occurrence:0007 | 27 | spent nuclear fuel / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |

NUCLEAR 17/17 (coverage 1.000000); baseline 11/11 (coverage 0.647059); paired W/T/L 0/11/0.

### 利益相关方参与 -> stakeholder engagement

Source pages: 2;20;21; status: SCORED; frozen pairs: 23; paired delta: 0.333333.

| occurrence | source page | NUCLEAR span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:nuclear-fuel-cycle-bulletin-zh:60f68a557b7a:occurrence:0001 | 2 | Stakeholder engagement / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:60f68a557b7a:occurrence:0002 | 20 | Stakeholder Participation / ALIGNED / A_B_C_REVIEW | stakeholder engagement / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:60f68a557b7a:occurrence:0003 | 20 | stakeholder engagement / ALIGNED / A_B_C_REVIEW | participation from stakeholders / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:60f68a557b7a:occurrence:0004 | 20 | stakeholder engagement / ALIGNED / A_B_C_REVIEW | stakeholder participation / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:60f68a557b7a:occurrence:0005 | 21 | stakeholder engagement / ALIGNED / A_B_C_REVIEW | stakeholder engagement / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:60f68a557b7a:occurrence:0006 | 21 | Stakeholder Engagement / ALIGNED / A_B_C_REVIEW | Stakeholder Engagement / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:60f68a557b7a:occurrence:0007 | 21 | Stakeholder Engagement / ALIGNED / A_B_C_REVIEW | Stakeholder Engagement / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:60f68a557b7a:occurrence:0008 | 21 | stakeholder engagement / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:60f68a557b7a:occurrence:0009 | 21 | stakeholder engagement / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |

NUCLEAR 17/23 (coverage 1.000000); baseline 3/9 (coverage 0.391304); paired W/T/L 6/0/3.

### 核燃料循环 -> nuclear fuel cycle

Source pages: 1;2;3;4;5;6;7;8;9;10;11;12;13;14;15;16;17;18;19;20;21;22;23;24;25;26;27;28;29;30;31;32;33;34; status: SCORED; frozen pairs: 1452; paired delta: 0.000000.

| occurrence | source page | NUCLEAR span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0001 | 1 | Nuclear 
Fuel 
Cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0002 | 2 | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0003 | 2 | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0004 | 2 | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0005 | 3 | nuclear fuel cycle / ALIGNED / STRICT_LITERAL | nuclear fuel cycle / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0006 | 3 | nuclear fuel 
cycle / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0007 | 4 | nuclear fuel 
cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0008 | 4 | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0009 | 4 | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0010 | 4 | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0011 | 5 | nuclear fuel cycle / ALIGNED / STRICT_LITERAL | nuclear fuel cycle / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0012 | 5 | nuclear fuel 
cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0013 | 6 | nuclear fuel 
cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0014 | 7 | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0015 | 8 | nuclear fuel 
cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0016 | 9 | nuclear fuel 
cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0017 | 10 | Nuclear Fuel Cycle / ALIGNED / A_B_C_REVIEW | Nuclear Fuel Cycle / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0018 | 10 | nuclear fuel 
cycle / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0019 | 11 | nuclear fuel 
cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0020 | 12 | nuclear fuel 
cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0021 | 13 | nuclear fuel 
cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0022 | 14 | nuclear fuel 
cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0023 | 15 | nuclear fuel cycle / ALIGNED / STRICT_LITERAL | nuclear fuel cycle / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0024 | 15 | nuclear fuel 
cycle / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0025 | 16 | nuclear fuel cycle / ALIGNED / STRICT_LITERAL | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0026 | 16 | nuclear fuel 
cycle / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0027 | 17 | nuclear fuel 
cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0028 | 18 | nuclear fuel 
cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0029 | 19 | nuclear fuel 
cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0030 | 20 | Nuclear Fuel Cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0031 | 20 | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0032 | 20 | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0033 | 21 | nuclear fuel 
cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0034 | 22 | Nuclear Fuel Cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0035 | 22 | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0036 | 23 | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0037 | 24 | nuclear fuel cycle / ALIGNED / STRICT_LITERAL | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0038 | 24 | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0039 | 24 | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0040 | 24 | nuclear fuel cycle / ALIGNED / STRICT_LITERAL | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0041 | 24 | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0042 | 25 | nuclear fuel cycle / ALIGNED / STRICT_LITERAL | nuclear fuel cycle / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0043 | 25 | nuclear fuel 
cycle / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0044 | 26 | nuclear fuel 
cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0045 | 27 | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0046 | 27 | nuclear fuel 
cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0047 | 28 | nuclear fuel 
cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0048 | 29 | nuclear fuel 
cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0049 | 30 | nuclear fuel 
cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0050 | 31 | nuclear fuel 
cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0051 | 32 | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0052 | 32 | Nuclear Fuel Cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0053 | 32 | nuclear fuel 
cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0054 | 33 | nuclear fuel 
cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:694020edcd89:occurrence:0055 | 34 | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle / ALIGNED / A_B_C_REVIEW |

NUCLEAR 1452/1452 (coverage 1.000000); baseline 1107/1107 (coverage 0.762397); paired W/T/L 0/1107/0.

### 国际原子能机构 -> International Atomic Energy Agency

Source pages: 2;3;4;5;6;7;9;19;25;26;27;28;29;30;31;32;34;36; status: SCORED; frozen pairs: 739; paired delta: -0.063920.

| occurrence | source page | NUCLEAR span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0001 | 2 | International Atomic Energy Agency / ALIGNED / STRICT_LITERAL | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0002 | 2 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0003 | 3 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0004 | 3 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0005 | 3 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0006 | 4 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0007 | 5 | International Atomic Energy Agency / ALIGNED / STRICT_LITERAL | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0008 | 6 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0009 | 7 | IAEA / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0010 | 9 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0011 | 9 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0012 | 9 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0013 | 9 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0014 | 9 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0015 | 19 | International Atomic Energy Agency / ALIGNED / STRICT_LITERAL | International Atomic Energy Agency / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0016 | 19 | International Atomic Energy Agency / ALIGNED / STRICT_LITERAL | International Atomic Energy Agency / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0017 | 25 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0018 | 25 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0019 | 26 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0020 | 26 | International Atomic Energy Agency / ALIGNED / STRICT_LITERAL | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0021 | 27 | International Atomic Energy Agency / ALIGNED / STRICT_LITERAL | International Atomic Energy Agency / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0022 | 28 | International Atomic Energy Agency / ALIGNED / STRICT_LITERAL | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0023 | 28 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0024 | 29 | International Atomic Energy Agency's / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0025 | 29 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0026 | 29 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0027 | 29 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0028 | 30 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0029 | 31 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0030 | 32 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0031 | 32 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0032 | 32 | IAEA / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0033 | 32 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0034 | 34 | N/A / NOT_SCORABLE / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0035 | 34 | IAEA / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0036 | 34 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0037 | 34 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0038 | 34 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0039 | 36 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:70a85a294075:occurrence:0040 | 36 | International Atomic Energy Agency's / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / STRICT_LITERAL |

NUCLEAR 336/704 (coverage 0.952639); baseline 391/739 (coverage 1.000000); paired W/T/L 90/479/135.

### 可合理达到的尽量低水平 -> as low as reasonably achievable (ALARA)

Source pages: 22; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | NUCLEAR span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:nuclear-fuel-cycle-bulletin-zh:746262c6bada:occurrence:0001 | 22 | as low as reasonably achievable (ALARA) / ALIGNED / A_B_C_REVIEW | as low as reasonably achievable (ALARA) / ALIGNED / A_B_C_REVIEW |

NUCLEAR 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 翁卡洛处置库 -> Onkalo repository

Source pages: 16;17; status: SCORED; frozen pairs: 4; paired delta: 0.000000.

| occurrence | source page | NUCLEAR span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:nuclear-fuel-cycle-bulletin-zh:7d46c0c745e2:occurrence:0001 | 16 | Onkalo repository / ALIGNED / A_B_C_REVIEW | Onkalo repository / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:7d46c0c745e2:occurrence:0002 | 16 | Onkalo repository / ALIGNED / A_B_C_REVIEW | Onkalo repository / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:7d46c0c745e2:occurrence:0003 | 16 | Onkalo repository / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:7d46c0c745e2:occurrence:0004 | 16 | Onkalo repository / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:7d46c0c745e2:occurrence:0005 | 17 | Onkalo repository / ALIGNED / STRICT_LITERAL | Onkalo repository / ALIGNED / STRICT_LITERAL |

NUCLEAR 4/4 (coverage 1.000000); baseline 2/2 (coverage 0.500000); paired W/T/L 0/2/0.

### 国际原子能机构通报 -> IAEA Bulletin

Source pages: 2;3;4;5;6;7;8;9;10;11;12;13;14;15;16;17;18;19;20;21;22;23;24;25;26;27;28;29;30;31;32;33;34; status: SCORED; frozen pairs: 692; paired delta: -0.051593.

| occurrence | source page | NUCLEAR span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0001 | 2 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0002 | 3 | International Atomic Energy Agency Bulletin / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency Bulletin / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0003 | 3 | IAEA Bulletin / ALIGNED / A_B_C_REVIEW | IAEA Bulletin / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0004 | 4 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0005 | 5 | International Atomic Energy Agency Bulletin / ALIGNED / A_B_C_REVIEW | IAEA Bulletin / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0006 | 6 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0007 | 7 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0008 | 8 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0009 | 9 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0010 | 10 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0011 | 11 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0012 | 12 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0013 | 13 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0014 | 14 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0015 | 15 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0016 | 16 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0017 | 17 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0018 | 18 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0019 | 19 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0020 | 20 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0021 | 21 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0022 | 22 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0023 | 23 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0024 | 24 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0025 | 25 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0026 | 26 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0027 | 27 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0028 | 28 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0029 | 29 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0030 | 30 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0031 | 31 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0032 | 32 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0033 | 33 | IAEA Bulletin / ALIGNED / STRICT_LITERAL | IAEA Bulletin / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0034 | 34 | IAEA Bulletin / ALIGNED / A_B_C_REVIEW | IAEA Bulletin / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0035 | 34 | IAEA Bulletin / ALIGNED / A_B_C_REVIEW | IAEA Bulletin / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0036 | 34 | IAEA Bulletin / ALIGNED / A_B_C_REVIEW | IAEA Bulletin / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0037 | 34 | IAEA Bulletin / ALIGNED / A_B_C_REVIEW | IAEA Bulletin / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:9077e1cf42d5:occurrence:0038 | 34 | IAEA Bulletin / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |

NUCLEAR 621/692 (coverage 1.000000); baseline 624/659 (coverage 0.952312); paired W/T/L 1/623/35.

### 地质处置设施 -> geological disposal facility

Source pages: 2;16;17;20; status: SCORED; frozen pairs: 9; paired delta: 0.000000.

| occurrence | source page | NUCLEAR span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:nuclear-fuel-cycle-bulletin-zh:a0bc5e0d37a2:occurrence:0001 | 2 | geological disposal facility / ALIGNED / STRICT_LITERAL | geological disposal facility / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:a0bc5e0d37a2:occurrence:0002 | 16 | geological disposal facility / ALIGNED / A_B_C_REVIEW | geological disposal facility / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:a0bc5e0d37a2:occurrence:0003 | 17 | geological disposal facilities / ALIGNED / A_B_C_REVIEW | geological disposal facilities / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:a0bc5e0d37a2:occurrence:0004 | 17 | geological disposal facility / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:a0bc5e0d37a2:occurrence:0005 | 20 | geological disposal facilities / ALIGNED / A_B_C_REVIEW | geological disposal facilities / ALIGNED / A_B_C_REVIEW |

NUCLEAR 4/9 (coverage 1.000000); baseline 2/6 (coverage 0.666667); paired W/T/L 0/6/0.

### 核燃料循环设施 -> nuclear fuel cycle facilities

Source pages: 2;7;22;23; status: SCORED; frozen pairs: 60; paired delta: 0.000000.

| occurrence | source page | NUCLEAR span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:nuclear-fuel-cycle-bulletin-zh:a15684dd2fb5:occurrence:0001 | 2 | nuclear fuel cycle facilities / ALIGNED / STRICT_LITERAL | nuclear fuel cycle facilities / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:a15684dd2fb5:occurrence:0002 | 7 | nuclear fuel cycle facilities / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle facilities / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:a15684dd2fb5:occurrence:0003 | 22 | Nuclear Fuel Cycle Facilities / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle facilities / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:a15684dd2fb5:occurrence:0004 | 22 | nuclear fuel cycle facilities / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle facilities / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:a15684dd2fb5:occurrence:0005 | 22 | nuclear fuel cycle facilities / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle facilities / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:a15684dd2fb5:occurrence:0006 | 22 | nuclear fuel cycle facilities / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle facilities / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:a15684dd2fb5:occurrence:0007 | 22 | nuclear fuel cycle facilities / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle facilities / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:a15684dd2fb5:occurrence:0008 | 22 | Nuclear Fuel Cycle Facilities / ALIGNED / A_B_C_REVIEW | Nuclear Fuel Cycle Facilities / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:a15684dd2fb5:occurrence:0009 | 22 | nuclear fuel cycle facilities / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:a15684dd2fb5:occurrence:0010 | 23 | nuclear fuel cycle facilities / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle facilities / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:a15684dd2fb5:occurrence:0011 | 23 | nuclear fuel cycle facilities / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle facilities / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:a15684dd2fb5:occurrence:0012 | 23 | nuclear fuel cycle facilities / ALIGNED / A_B_C_REVIEW | nuclear fuel cycle facilities / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:a15684dd2fb5:occurrence:0013 | 23 | Nuclear Fuel Cycle Facilities / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:a15684dd2fb5:occurrence:0014 | 23 | Nuclear Fuel Cycle Facilities / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |

NUCLEAR 60/60 (coverage 1.000000); baseline 37/37 (coverage 0.616667); paired W/T/L 0/37/0.

### 混合氧化物 -> mixed oxide (MOX)

Source pages: 6; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | NUCLEAR span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:nuclear-fuel-cycle-bulletin-zh:b5880a75544d:occurrence:0001 | 6 | Mixed oxide (MOX) / ALIGNED / A_B_C_REVIEW | Mixed oxide (MOX) / ALIGNED / A_B_C_REVIEW |

NUCLEAR 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 后处理 -> reprocessing

Source pages: 3;5;6;7;14;15;16;22;23;27; status: SCORED; frozen pairs: 155; paired delta: -0.142857.

| occurrence | source page | NUCLEAR span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:nuclear-fuel-cycle-bulletin-zh:b6e8c8cdf96a:occurrence:0001 | 3 | reprocessing / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:b6e8c8cdf96a:occurrence:0002 | 5 | reprocessing / ALIGNED / A_B_C_REVIEW | Reprocessing / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:b6e8c8cdf96a:occurrence:0003 | 5 | reprocessing / ALIGNED / A_B_C_REVIEW | reprocessing / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:b6e8c8cdf96a:occurrence:0004 | 5 | reprocessing / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:b6e8c8cdf96a:occurrence:0005 | 6 | reprocessed / ALIGNED / A_B_C_REVIEW | reprocessed / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:b6e8c8cdf96a:occurrence:0006 | 7 | reprocessing / ALIGNED / STRICT_LITERAL | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:b6e8c8cdf96a:occurrence:0007 | 14 | reprocessing / ALIGNED / A_B_C_REVIEW | reprocessing / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:b6e8c8cdf96a:occurrence:0008 | 14 | reprocessing / ALIGNED / A_B_C_REVIEW | reprocessing / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:b6e8c8cdf96a:occurrence:0009 | 14 | post-treatment / ALIGNED / A_B_C_REVIEW | reprocessing / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:b6e8c8cdf96a:occurrence:0010 | 14 | reprocessing / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:b6e8c8cdf96a:occurrence:0011 | 14 | reprocessing / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:b6e8c8cdf96a:occurrence:0012 | 15 | reprocessing / ALIGNED / A_B_C_REVIEW | reprocessing / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:b6e8c8cdf96a:occurrence:0013 | 15 | reprocessing / ALIGNED / A_B_C_REVIEW | reprocessing / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:b6e8c8cdf96a:occurrence:0014 | 16 | reprocessing / ALIGNED / A_B_C_REVIEW | reprocessing / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:b6e8c8cdf96a:occurrence:0015 | 16 | reprocessing / ALIGNED / A_B_C_REVIEW | reprocessing / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:b6e8c8cdf96a:occurrence:0016 | 22 | reprocessing / ALIGNED / STRICT_LITERAL | reprocessing / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:b6e8c8cdf96a:occurrence:0017 | 23 | reprocessing / ALIGNED / STRICT_LITERAL | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:b6e8c8cdf96a:occurrence:0018 | 27 | reprocessing / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:b6e8c8cdf96a:occurrence:0019 | 27 | reprocessing / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |

NUCLEAR 124/155 (coverage 1.000000); baseline 39/49 (coverage 0.316129); paired W/T/L 0/42/7.

### 燃料供应链 -> nuclear fuel supply chain

Source pages: 3;13; status: SCORED; frozen pairs: 3; paired delta: N/A.

| occurrence | source page | NUCLEAR span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:nuclear-fuel-cycle-bulletin-zh:ccabcaae36ce:occurrence:0001 | 3 | fuel supply chain / ALIGNED / A_B_C_REVIEW | fuel supply chain / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:ccabcaae36ce:occurrence:0002 | 3 | Nuclear Fuel Supply Chain / ALIGNED / A_B_C_REVIEW | Nuclear Fuel Supply Chain / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:ccabcaae36ce:occurrence:0003 | 3 | nuclear fuel supply chain / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:ccabcaae36ce:occurrence:0004 | 13 | nuclear fuel supply chain / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |

NUCLEAR 2/3 (coverage 1.000000); baseline 0/0 (coverage 0.000000); paired W/T/L 0/0/0.

### 纵深防御 -> defence in depth

Source pages: 22; status: N_A_NO_CROSS_PAGE_PAIR; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | NUCLEAR span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:nuclear-fuel-cycle-bulletin-zh:d306bbb157bc:occurrence:0001 | 22 | Defence in Depth / ALIGNED / STRICT_LITERAL | Defence in depth / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:d306bbb157bc:occurrence:0002 | 22 | Defence in Depth / ALIGNED / STRICT_LITERAL | Defence in depth / ALIGNED / STRICT_LITERAL |

NUCLEAR 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.

### 高浓铀 -> high enriched uranium (HEU)

Source pages: 6;10;11; status: SCORED; frozen pairs: 3; paired delta: 0.333333.

| occurrence | source page | NUCLEAR span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:nuclear-fuel-cycle-bulletin-zh:d6ad480936e6:occurrence:0001 | 6 | High Enriched Uranium(HEU) / ALIGNED / A_B_C_REVIEW | Highly enriched uranium(HEU) / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:d6ad480936e6:occurrence:0002 | 10 | high enriched uranium / ALIGNED / A_B_C_REVIEW | high enriched uranium / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:d6ad480936e6:occurrence:0003 | 11 | high enriched uranium / ALIGNED / A_B_C_REVIEW | high enriched uranium (HEU) / ALIGNED / A_B_C_REVIEW |

NUCLEAR 1/3 (coverage 1.000000); baseline 0/3 (coverage 1.000000); paired W/T/L 1/2/0.

### 小型模块堆 -> small modular reactor (SMR)

Source pages: 10;11;22; status: SCORED; frozen pairs: 3; paired delta: 0.000000.

| occurrence | source page | NUCLEAR span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:nuclear-fuel-cycle-bulletin-zh:da073b6f8a01:occurrence:0001 | 10 | small modular reactors (SMRs) / ALIGNED / A_B_C_REVIEW | small modular reactors (SMRs) / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:da073b6f8a01:occurrence:0002 | 11 | small modular reactor / ALIGNED / A_B_C_REVIEW | small modular reactor (SMR) / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:da073b6f8a01:occurrence:0003 | 22 | small modular reactors (SMRs) / ALIGNED / A_B_C_REVIEW | small modular reactors (SMRs) / ALIGNED / A_B_C_REVIEW |

NUCLEAR 1/3 (coverage 1.000000); baseline 1/3 (coverage 1.000000); paired W/T/L 0/3/0.

### 闭式燃料循环 -> closed fuel cycle

Source pages: 5;15;16;27; status: SCORED; frozen pairs: 9; paired delta: -0.444444.

| occurrence | source page | NUCLEAR span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:nuclear-fuel-cycle-bulletin-zh:ddc443efe99d:occurrence:0001 | 5 | closed fuel cycle / ALIGNED / STRICT_LITERAL | closed fuel cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:ddc443efe99d:occurrence:0002 | 15 | Fully Closed Fuel Cycle / ALIGNED / A_B_C_REVIEW | Closed Fuel Cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:ddc443efe99d:occurrence:0003 | 16 | closed fuel cycle / ALIGNED / A_B_C_REVIEW | closed fuel cycle / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:ddc443efe99d:occurrence:0004 | 27 | closed fuel cycle / ALIGNED / A_B_C_REVIEW | closed 
fuel cycle / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:ddc443efe99d:occurrence:0005 | 27 | closed fuel cycle / ALIGNED / A_B_C_REVIEW | closed 
fuel cycle / ALIGNED / A_B_C_REVIEW |

NUCLEAR 5/9 (coverage 1.000000); baseline 9/9 (coverage 1.000000); paired W/T/L 0/5/4.

### 原子能机构 -> IAEA

Source pages: 3;9;12;13;14;17;20;21;22;23;24;25;26;27;28;29;30;31;32;34; status: SCORED; frozen pairs: 1824; paired delta: -0.025443.

| occurrence | source page | NUCLEAR span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0001 | 3 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0002 | 3 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | N/A / OMITTED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0003 | 3 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0004 | 9 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0005 | 9 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0006 | 9 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0007 | 9 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0008 | 12 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0009 | 13 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0010 | 14 | Nuclear Energy Agency / ALIGNED / A_B_C_REVIEW | Nuclear Energy Agency / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0011 | 14 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / STRICT_LITERAL |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0012 | 17 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0013 | 20 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0014 | 20 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0015 | 21 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0016 | 21 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0017 | 21 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0018 | 21 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0019 | 21 | IAEA / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0020 | 21 | IAEA / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0021 | 22 | IAEA / ALIGNED / A_B_C_REVIEW | N/A / OMITTED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0022 | 22 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0023 | 22 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0024 | 23 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0025 | 23 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0026 | 23 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0027 | 23 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0028 | 23 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0029 | 23 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0030 | 23 | IAEA / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0031 | 24 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0032 | 24 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0033 | 24 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0034 | 24 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0035 | 24 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0036 | 24 | IAEA / ALIGNED / A_B_C_REVIEW | N/A / OMITTED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0037 | 24 | IAEA / ALIGNED / A_B_C_REVIEW | N/A / OMITTED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0038 | 24 | IAEA / ALIGNED / A_B_C_REVIEW | N/A / OMITTED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0039 | 24 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0040 | 24 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0041 | 24 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0042 | 25 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0043 | 25 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0044 | 26 | IAEA / ALIGNED / STRICT_LITERAL | N/A / OMITTED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0045 | 27 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0046 | 28 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0047 | 28 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0048 | 28 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0049 | 28 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0050 | 29 | IAEA / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0051 | 29 | The Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0052 | 30 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0053 | 30 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0054 | 30 | IAEA / ALIGNED / A_B_C_REVIEW | N/A / NOT_SCORABLE / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0055 | 31 | IAEA / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0056 | 31 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0057 | 31 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0058 | 32 | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0059 | 34 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0060 | 34 | IAEA / ALIGNED / A_B_C_REVIEW | IAEA / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0061 | 34 | IAEA / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0062 | 34 | IAEA / ALIGNED / A_B_C_REVIEW | International Atomic Energy Agency / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e2c3f5407fc7:occurrence:0063 | 34 | IAEA / ALIGNED / A_B_C_REVIEW | The Agency / ALIGNED / A_B_C_REVIEW |

NUCLEAR 1138/1824 (coverage 1.000000); baseline 804/1297 (coverage 0.711075); paired W/T/L 195/874/228.

### 低浓铀+ -> LEU+

Source pages: 2;3;6;12;13; status: SCORED; frozen pairs: 64; paired delta: 0.058824.

| occurrence | source page | NUCLEAR span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|
| term:nuclear-fuel-cycle-bulletin-zh:e6ed5c4a9fd6:occurrence:0001 | 2 | N/A / NOT_SCORABLE / A_B_C_REVIEW | low enriched uranium+ / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e6ed5c4a9fd6:occurrence:0002 | 3 | low enriched uranium (LEU) fuel / ALIGNED / A_B_C_REVIEW | LEU+ / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e6ed5c4a9fd6:occurrence:0003 | 6 | low enriched uranium + / ALIGNED / A_B_C_REVIEW | LEU+ / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e6ed5c4a9fd6:occurrence:0004 | 12 | Low-Enriched Uranium+ / ALIGNED / A_B_C_REVIEW | Low 
Enriched Uranium (LEU) Fuel + / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e6ed5c4a9fd6:occurrence:0005 | 12 | low enriched
uranium + / ALIGNED / A_B_C_REVIEW | low 
enriched uranium + / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e6ed5c4a9fd6:occurrence:0006 | 12 | low enriched uranium (LEU) + / ALIGNED / A_B_C_REVIEW | low enriched uraniu
m + / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e6ed5c4a9fd6:occurrence:0007 | 12 | low enriched uranium + / ALIGNED / A_B_C_REVIEW | low enriched uranium + / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e6ed5c4a9fd6:occurrence:0008 | 12 | Low-Enriched 
Uranium + / ALIGNED / A_B_C_REVIEW | low enriched uranium (
LEU) + / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e6ed5c4a9fd6:occurrence:0009 | 12 | Low-Enriched Uranium + / ALIGNED / A_B_C_REVIEW | low 
enriched uranium (LEU) + / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e6ed5c4a9fd6:occurrence:0010 | 12 | low enriched uranium + / ALIGNED / A_B_C_REVIEW | low 
enriched uranium + / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e6ed5c4a9fd6:occurrence:0011 | 13 | low enriched uranium + / ALIGNED / A_B_C_REVIEW | low enriched uranium + / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e6ed5c4a9fd6:occurrence:0012 | 13 | low enriched uranium + / ALIGNED / A_B_C_REVIEW | low enriched 
uranium + / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e6ed5c4a9fd6:occurrence:0013 | 13 | low enriched uranium + / ALIGNED / A_B_C_REVIEW | low enriched uranium + / ALIGNED / A_B_C_REVIEW |
| term:nuclear-fuel-cycle-bulletin-zh:e6ed5c4a9fd6:occurrence:0014 | 13 | low enriched uranium (LEU) + / ALIGNED / A_B_C_REVIEW | low enriched uranium + / ALIGNED / A_B_C_REVIEW |

NUCLEAR 16/51 (coverage 0.796875); baseline 13/64 (coverage 1.000000); paired W/T/L 7/40/4.

### 耐事故 / 先 进技术燃料 -> accident tolerant/advanced technology fuels (ATFs)

Source pages: none; status: N_A_ZERO_SOURCE_OCCURRENCE; frozen pairs: 0; paired delta: N/A.

| occurrence | source page | NUCLEAR span/status/provenance | baseline span/status/provenance |
|---|---:|---|---|

NUCLEAR 0/0 (coverage N/A); baseline 0/0 (coverage N/A); paired W/T/L 0/0/0.
