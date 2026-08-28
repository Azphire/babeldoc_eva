# P01 执行计划：输入与上游能力盘点

## 1. 阶段目标

确认后续测评实际使用的 source、人工标注、历史译文和 BabelDOC CLI。P01 不计算分数、不调用 API、不修改产品代码。

执行 Agent：`e01_p01_executor`。完成后写 `.runtime/e01/stages/P01/result.json` 并停止。

## 2. 输入

- source：`examples/ci/<sample>.pdf`
- 历史译文：`examples/ci/output_baseline/<fixed filename>`
- 人工标注：`reviews/*.decisions.json`、`reviews/column_pairs.adjudication.json`
- 语料标注：`corpus/manifest.json`、`registry.user.json`、`page_labels.json`、`chain_labels.user.json`
- 被测产品：当前 `babeldoc/**`

固定语料：

| sample | 方向 | 页数 | source SHA-256 | 人工术语数 |
| --- | --- | ---: | --- | ---: |
| Courier-en | en→zh | 8 | `9fcb6b5e7d5a51972d766b98518554c64ef39080371ec98b4d04570402ea275a` | 14 |
| Vogue-en | en→zh | 3 | `d1bfee53834180de22e3c890a08a7f7fc7cc708024189a7df265248a4f9024d9` | 0 |
| CERNCourier-en | en→zh | 4 | `c099e0094adf0782bd45746860c95cef6934e919f4cc7c527f48bd01a4eb0929` | 0 |
| AramcoWorld-en-v2 | en→zh | 9 | `174cf0480ded6fb10bbbaa6368dc6b578bfd54835e2d2ff886073a23ae873663` | 0 |
| FD-en-v2 | en→zh | 9 | `15e00ca85f0ee3ad9e3ae7a71af8808b57da6bb57f63708943b2a6b9dad4d622` | 5 |
| Courier-zh | zh→en | 8 | `2975c623b0bc604a4deb15f36229de512d295f69e171462f083b3c7d494bbaf1` | 0 |
| HuaweiTech-zh | zh→en | 6 | `2b94ce0595b233eefe12b3baa2dbcee83ae18843ace427bcd6e70cdbe6876633` | 9 |
| ABB-zh | zh→en | 9 | `e8249e884bea2f35239f708247367105aac029e1b758d1905eda6d5f90802f97` | 1 |
| bull-zh | zh→en | 9 | `c558d56210f59d35ef6ab52a7ae8e995ba7e7c82c2e400ecbf64033fe7970ce5` | 11 |
| fd-zh | zh→en | 6 | `d35732f1e72066e454be895feb5df1342d762a8a9ca84438914312c30dba473d` | 46 |
| ITU-zh | zh→en | 8 | `7439fda916c675e26b57b11fdcf66b4aa8f15324bf48f8cc980afa66a75c25f3` | 11 |
| WIPO-zh | zh→en | 6 | `7f3d8f31f17aab47464690c7d1c4aaaa3970525ed006ffaeec579214e3562800` | 10 |

守恒：12 documents、85 pages、5 en→zh、7 zh→en、8份含术语文档、107条人工术语。

固定历史文件：

| sample | 历史文件 |
| --- | --- |
| Courier-en | `Courier-en.b2_2.pdf` |
| Vogue-en | `Vogue-en.b2_2.pdf` |
| CERNCourier-en | `CERNCourier-en.b2_2.pdf` |
| AramcoWorld-en-v2 | `AramcoWorld-en-v2.b7_5.pdf` |
| FD-en-v2 | `FD-en-v2.b7_5.pdf` |
| Courier-zh | `Courier-zh.b7_5.pdf` |
| HuaweiTech-zh | `HuaweiTech-zh.b2_2.pdf` |
| ABB-zh | `ABB-zh.b11_9.pdf` |
| bull-zh | `bull-zh.b11_9.pdf` |
| fd-zh | `fd-zh.b11_9.pdf` |
| ITU-zh | `ITU-zh.b11_9.pdf` |
| WIPO-zh | `WIPO-zh.b11_9.pdf` |

## 3. 执行内容

在 `evaluation/e01/audit.py` 实现并运行一次盘点：

1. 按上表逐个检查普通文件存在、SHA-256和页数；不遍历寻找替代文件；
2. 打开12份历史 PDF，记录页数、文件大小和SHA-256；
3. 重算人工标注计数：73个页界（9 positive、64 negative）、24个栏候选（16 continue、8 no）、107术语、53 page-kind、4 drop-cap；
4. 区分 `*.decisions.json` 人工决定、`*.review.json` 机器草稿和HTML展示文件；
5. 只读探测 BabelDOC CLI 的输入、目标语言、模型、glossary、输出目录和tracking相关参数；
6. 探测 `babeldoc.glossary.Glossary.from_csv()` 是否可直接加载人工词表；
7. 记录当前 checkout 是否存在可直接复用的 PDF 评价工具。

不测试 symlink、hardlink、realpath、mtime、大小写碰撞、跨平台安装或 Git 文件模式。

## 4. 工具决策

| 对象 | 决策 |
| --- | --- |
| BabelDOC CLI | `REUSE_UNCHANGED`，不 fork、不 monkeypatch |
| `Glossary.from_csv()` | 存在且可用则直接复用，不复制实现 |
| 上游 tracking sidecar | 只读使用；不存在时相关内部指标记不支持 |
| `tools/eval_report.py` | 只记录能力，不 fork；后续 evaluator 独立写在 `evaluation/e01` |
| PDF/连续性/术语 evaluator | 新建最小实现，不修改 BabelDOC |
| ArticleIR、Repair、两遍式 HITL | 不从其他项目移植；后续只做能力探针 |

## 5. 输出

```text
evaluation/e01/frozen/audit/input_manifest.json
evaluation/e01/frozen/audit/annotation_inventory.json
evaluation/e01/frozen/audit/historical_outputs.json
evaluation/e01/frozen/audit/upstream_capabilities.json
evaluation/e01/frozen/audit/tool_decisions.json
.runtime/e01/stages/P01/result.json
```

JSON 使用UTF-8即可，不要求特殊原子写入、目录同步或内容寻址文件名。

## 6. 最小测试与验收

只运行：

```bash
python -B -m evaluation.e01.audit --repo-root . --verify
python -B -m evaluation.e01.audit --repo-root . --summary
```

验收：12/85、方向、SHA、历史文件、标注计数全部明确；CLI/glossary能力没有 `UNKNOWN`；未调用API；未修改保护目录。

允许写入：`evaluation/e01/**`、`.runtime/e01/stages/P01/**`。完成后提交并停止。
