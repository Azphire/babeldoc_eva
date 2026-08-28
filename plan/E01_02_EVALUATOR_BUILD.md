# P02 执行计划：最小评价器实现

## 1. 阶段目标

实现后续实际会调用的 PDF、连续性、术语、状态记账和汇总工具。只实现测评需要的功能，不建设通用框架。

执行 Agent：`e01_p02_executor`。读取 P01 五个 audit JSON；不得读取新译文目录。完成后写 `.runtime/e01/stages/P02/result.json` 并停止。

## 2. 实现位置和工具

```text
evaluation/e01/__init__.py
evaluation/e01/cli.py
evaluation/e01/pdf_metrics.py
evaluation/e01/continuity.py
evaluation/e01/terminology.py
evaluation/e01/packets.py
evaluation/e01/aggregate.py
evaluation/e01/contracts/*.json
evaluation/e01/tests/test_minimal_metrics.py
```

- PDF解析使用当前环境已有的 PyMuPDF；不 fork BabelDOC evaluator。
- JSON/CSV/hash使用Python标准库。
- 能用简单确定性规则完成的指标，不引入LLM或大型新依赖。
- 不实现插件系统、并发框架、数据库、journal、receipt、cache server或跨平台安装器。

## 3. 统一结果格式

每个原子结果只需：

```json
{
  "metric_id": "...",
  "arm": "historical|gpt4o_terms",
  "document_id": "...",
  "item_id": "...",
  "status": "SCORED|N_A_UNSUPPORTED|N_A_NO_CASE|NOT_EVALUABLE|RUNTIME_FAILED",
  "value": null,
  "reason": null,
  "evidence": {}
}
```

质量失败写 `SCORED,value=0` 或对应连续值；工具无法运行才写 `RUNTIME_FAILED`。上游没有内部对象时写 `N_A_UNSUPPORTED`，不得用0代替。

## 4. 必须实现的指标

### 4.1 PDF与版面

- `layout.overlap`：目标页 eligible 框之间的有向重叠均值；`N=1`为0，`N=0`为无分母。
- `layout.alignment`：每个框六条轴到其他框最近同类轴的距离，经 `-log(1-d)` 后求均值；`N<2`无分母。
- `layout.fixed_image_iou`：同页同图像像素身份的一对一匹配 IoU。
- `layout.fixed_asset_position`：归一化边界和中心漂移，阈值均为0.005。
- `layout.primary_grid_preservation`：列/栏数量、边界和占用拓扑是否保持；无法唯一判定时不评分。
- `conservation.page_count`：source与target页数相同为1，否则0。
- `conservation.page_dimensions`：MediaBox、CropBox各边误差≤0.01pt且rotation相同。
- `conservation.fixed_asset_presence`：固定图像/页眉页脚等是否仍存在。
- `conservation.source_to_translation`：source段落是否有唯一目标实现；tracking缺失时报告coverage，不从PDF猜内部状态。
- `conservation.formula_placeholder`：公式/placeholder在目标中恰出现一次。
- `conservation.reading_order`：可确定source顺序边在target中是否保持。
- `text_layer.searchable`：页面存在可见Unicode文字且损坏字符比例≤1%。
- `text_layer.selectable`：≥95%可见字符具有有效字符框。
- `defects.final_deterministic_census`：未译残留、text-image重叠、text-text碰撞、正文/标题越界、碎片聚集、异常空白、坏字形、可见重复、可见缺失、reading-order warning。

Overlap、Alignment、IoU保留连续值；不要为了PASS/FAIL另加阈值。

### 4.2 接缝、LTCR和术语

- 解析人工页界/栏界标签并形成固定 seam item。
- `seam.capture`：上游是否把需要连续翻译的成员放入同一翻译单元；仅有tracking证据时评分。
- `seam.output_completeness`：正接缝成员是否都出现在目标结果中。
- `ltcr.cross_page`：同一术语在不同source页的可靠译法对中，相等对数/全部可靠跨页对数。
- `ltcr.document`：同文档可靠出现位置的相等pair比例。
- `glossary.loader_delivery`：107个人工词条中被上游loader接受的比例。
- `glossary.prompt_delivery`：能从tracking确认送入实际请求的occurrence比例；无tracking为不支持/不可评。
- `glossary.raw_strict_compliance`：raw译文是否严格采用规定译法。
- `glossary.final_pdf_strict_compliance`：最终PDF是否保留规定译法。
- variant compliance、含义相同但非字面一致的判断留给P07 Agent。
- `mid_unit_page_break_rate`、`mid_unit_column_break_rate`：可确定边界中切断语义单元的比例。

术语匹配统一使用NFKC、去soft hyphen、合并布局断行和连续空白；英文casefold。人工source term occurrence使用leftmost-longest，不能由target结果改变分母。

### 4.3 聚合

- 比例指标先保存原子分子/分母，再按document、direction、arm、overall聚合。
- 页/文档连续分数采用document等权macro；seam、term occurrence和boundary比例采用原子micro。
- 每行同时输出eligible、scored、unknown和coverage。
- 不平均不同层级已舍入的百分比。

## 5. CLI

至少实现：

```bash
python -m evaluation.e01.cli pdf-eval --source-manifest ... --arm-manifest ... --out ...
python -m evaluation.e01.cli continuity-eval --source-lock ... --arm-manifest ... --out ...
python -m evaluation.e01.cli term-eval --source-lock ... --arm-manifest ... --out ...
python -m evaluation.e01.cli build-review-packets --results ... --out-dir ...
python -m evaluation.e01.cli aggregate --inputs ... --out ...
python -m evaluation.e01.cli verify-results --input ...
```

参数可根据实现合理调整，但后续计划中的调用要以 `--help` 实际输出为准并记录命令。

## 6. 只保留四个最小测试

1. 两个矩形的Overlap、Alignment和IoU手算样例；
2. 一条positive seam含两个成员，验证complete/incomplete；
3. 一个术语三次出现，验证cross-page LTCR分子分母；
4. 一个合法结果文件和一个缺必需字段结果文件。

禁止增加symlink、权限、崩溃恢复、并发、随机、模糊、100%分支覆盖或大规模schema负例测试。

验收命令：

```bash
python -B -m unittest evaluation.e01.tests.test_minimal_metrics
python -B -m evaluation.e01.cli --help
```

允许写入：`evaluation/e01/**`、`.runtime/e01/stages/P02/**`。不得修改P01冻结输入和BabelDOC。完成后提交并停止。
