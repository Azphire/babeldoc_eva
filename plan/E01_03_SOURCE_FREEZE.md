# P03 执行计划：Source-only 分母冻结与必要的 Agent 补判

## 1. 阶段目标

在查看 `output_gpt4o_terms_once_v1` 前，冻结所有会决定测评分母、评分项目和人工约束的source-only数据，防止看到新结果后改题。

执行 Agent：`e01_p03_executor`。允许读取source、P01 audit、人工标注和P02 evaluator；禁止读取新译文目录。完成后写 `.runtime/e01/stages/P03/result.json` 并停止。

## 2. 固定内容

### 2.1 术语

1. 从8份decisions文件导入107条人工source→target规定译法；
2. 对12份source做NFKC occurrence census；
3. 使用leftmost-longest解决同起点嵌套，保留被遮盖decision的记录；
4. 每个occurrence保存document、page、paragraph、source span、term row ID和规定译法；
5. 词条零出现、嵌套遮盖、source抽取失败分别记账；
6. 冻结每文档需要传给BabelDOC的glossary CSV。没有人工术语的4份文档也必须进入运行manifest，但不生成虚假词条。

### 2.2 接缝和边界

- 导入73个相邻页界：9 positive、64 negative；
- 导入24个已人工裁决栏候选：16 continue、8 no；
- 对positive seam保存两侧成员、source文本、页码、段落/元素引用；
- negative seam用于检测上游是否错误合并，不进入positive seam MQM分母；
- 枚举可确定的栏间reading-flow transition，用于mid-unit column break。

若历史标注中仍有缺字段或同一候选冲突，才使用Agent代批：

1. A、B用 `fork_turns=none` 独立读取同一个source-only匿名packet；
2. A/B一致即采用；
3. 只有分歧项交给C；C只看source packet和A/B结构化答案；
4. 结果注明 `review_provenance=AGENT_PROXY`，不称为human gold。

已有清晰人工标签不得重新批阅。

### 2.3 页面、资产和结构

- 冻结85页的page labels与53个page-kind决定；
- 冻结4个drop-cap决定；
- 提取source固定图像、页眉页脚、页码、公式/placeholder、可见文本段落和可确定reading-order边；
- 标记pure-image page，避免把无文本页误判为不可搜索；
- 保存source page尺寸、rotation和基础网格候选。

## 3. 输出

```text
evaluation/e01/frozen/source/documents.json
evaluation/e01/frozen/source/term_decisions.json
evaluation/e01/frozen/source/term_occurrences.json
evaluation/e01/frozen/source/seams.json
evaluation/e01/frozen/source/column_boundaries.json
evaluation/e01/frozen/source/pages.json
evaluation/e01/frozen/source/assets.json
evaluation/e01/frozen/source/reading_order.json
evaluation/e01/frozen/source/glossaries/<sample>.csv
evaluation/e01/frozen/source/reviewer_adjudications.json
evaluation/e01/frozen/source/source_freeze_summary.json
.runtime/e01/stages/P03/result.json
```

## 4. 工具与测试

- 复用P02抽取器；不fork BabelDOC。
- Agent只补人工判断，不能修改抽取规则或分母。
- 不测试symlink、文件系统身份、并发写入、Agent掉线恢复或prompt攻击。

只运行：

```bash
python -B -m evaluation.e01.cli freeze-source --audit-dir evaluation/e01/frozen/audit --out-dir evaluation/e01/frozen/source
python -B -m evaluation.e01.cli verify-source-freeze --input evaluation/e01/frozen/source/source_freeze_summary.json
```

验收：12/85、73=9+64、24=16+8、107条term rows全部记账；source occurrence和glossary CSV能回溯人工决定；没有读取新译文；所有Agent补判有A/B/C provenance。

允许写入：`evaluation/e01/frozen/source/**`、必要的P02小修、`.runtime/e01/stages/P03/**`。完成后提交并停止。
