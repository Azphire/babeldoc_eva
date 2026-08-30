# T3-01：修正误导性指标并重算现有结果

## 范围与约束

- 仅修改评价仓库；固定输入为 `examples/ci/output_T3` 的 Courier-en 与 FD-en-v2 已完成实跑。
- 不重新翻译，不修改 PDF、decisions、`evaluation/e01/results` 或人工评审结果，不调用外部 API。
- 继续复用现有 E01 公式、PyMuPDF、聚合器及 Reviewer A/B/C 结果。

## 实施内容

1. `profile=project_t3` 不再输出 E01 段落 universe 的 `conservation.source_to_translation`，改从 `demo_coverage.report.json` 逐 `source_ref` 生成 `conservation.source_handling_coverage`。缺失/重复引用与未知状态均显式记为 `NOT_EVALUABLE`。
2. reference-free Overlap/Alignment 保持原公式，以 PyMuPDF words 重建视觉行及 canonical 文本块；位置与间距阈值统一按页面中位行高缩放，图片 occurrence 规则不变。
3. `defects.final_deterministic_census` 标记为对象级诊断信号，不进入正式比较；paired comparison 使用显式允许清单及排除集合，只保留 universe 和计算含义一致的指标。
4. 报告单列 source handling 四类计数，并说明最终可见缺陷以 `agent_proxy.page_visual.*` 为准。

## 验证结果

- `python -B -m unittest evaluation.harness.test_layout_smoke`：PASS（4 tests）。
- 既有 `evaluation.harness.tests.test_layout_formula`：PASS（4 tests）。
- prepare/finalize 均成功复用现有 Reviewer A/B/C；三份 reviewer 文件 SHA-256 未变化。
- `python -B -m evaluation.harness.cli verify --run evaluation/runs/project_T3`：PASS。
- Courier-en：ordinary=106、joint=27、preserve=5、未处理=9，覆盖 `138/147`。
- FD-en-v2：ordinary=152、joint=6、preserve=12、未处理=31，覆盖 `170/201`。
- paired CSV 共 32 行，不含 `source_to_translation`、`source_handling_coverage`、defect census 或 legacy layout 指标。
- T3 的 17 页 inventory 均含 `raw_word_count`、`visual_line_count`、`canonical_text_box_count` 与 `image_box_count`；baseline 与 T3 均由同一 canonical builder 重算。
- input protection 校验通过，`changed_roots=[]`；未运行 automated MQM 或任何翻译/API 调用。
