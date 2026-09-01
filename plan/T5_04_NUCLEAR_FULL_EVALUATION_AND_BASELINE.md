# T5-04：nuclear 项目结果、BabelDOC baseline 与中译英完整对比

## 1. 目标、对象与完成定义

本计划由一个 Codex 执行者单独完成，不拆分分支。工作从当前已推送分支开始，评价对象固定为：

```text
project output: examples/ci/output_nuclear
direction:      ZH_TO_EN
baseline:       仓库内 unchanged BabelDOC + GPT-4o
run root:       evaluation/runs/project_nuclear
```

“全测评”包括输入/PDF 健康检查、逐页 Overlap/Alignment、固定元素 IoU、逐页代理视觉评审、project
结构/链/修复/人工决策审计、同接缝自动 MQM、人工术语遵从、跨页术语一致性 LTCR，以及 project 与 baseline
逐项配对比较。最终同时产出 project arm、一次新译 baseline arm、NUCLEAR 独立完整报告和能回溯到每个原子 item
的 CSV/JSONL。

用户已授权翻译和评价 API 调用，并允许发送 source/target PDF、渲染页面、完整接缝文本和术语上下文。离线预检
通过后连续执行，不逐项申请授权。

## 2. 边界与实现原则

复用已经跑通的 NEA 单刊链路，做最小 manifest/profile 参数化，不另建评价框架。

允许修改：

```text
evaluation/**
plan/T5_04_NUCLEAR_FULL_EVALUATION_AND_BASELINE.md
```

只读输入：

```text
examples/ci/output_nuclear/**
examples/ci 中唯一匹配的 nuclear source PDF
evaluation/runs/project_NEA/**
evaluation/runs/project_T3/**
evaluation/runs/project_T4/**
evaluation/runs/project_T5/**
```

禁止修改 `babeldoc/**`、project output PDF/sidecar/decisions 和既有 NEA/T3/T4/T5 报告。baseline 直接调用
`babeldoc.main:cli`，不 fork、monkeypatch 或复制产品实现。开始与结束均记录 HEAD、`babeldoc/` tree hash 和受保护
输入 hash。

## 3. 单刊参数化

新增 `evaluation/profiles/project_nuclear.py`，并抽出 single-publication 公共配置/发现辅助函数。固定标识为：

```text
profile:       project_nuclear
run_id:        project_nuclear
run_label:     NUCLEAR
direction:     ZH_TO_EN
source_lang:   zh
target_lang:   en
```

`project_nea` 的 profile、命令和报告路径继续可用。公共 handler 统一通过 single-publication predicate 接受 NEA 与
NUCLEAR。报告名、标题和链接由冻结 manifest 的 `run_label` 生成；历史内部字段 `T5_*` 可保留，但 NUCLEAR 最终
文件名、标题和链接不得出现错误刊名。

## 4. M0：发现与冻结输入

不从聊天猜 sample ID。profile 必须唯一发现 `minimal_run.report.json`、final
`*.no_watermark.en.mono.pdf` 和 decisions，并由 target/decision 一致性得到 sample ID。要求：

- chain translation language 为 `en`；minimal run 为 completed 且实际执行过 translation；
- source 首选 `examples/ci/<sample_id>.pdf`；首选缺失时，以页数、尺寸/rotation、规范化文本 hash 和完整 72-dpi
  render hash 在 `examples/ci` 顶层 PDF 中唯一匹配 `work/input.pdf`；
- source、target、decisions、work input、translate tracking、chain report、chain translation 和 minimal run 可读；
- decisions 至少包含一个非空 source-target term pair，否则以 `MISSING_NUCLEAR_TERM_DECISIONS` 停止；
- 每个输入记录 logical name、relative path、SHA-256、bytes、格式/readable、PDF pages/size/rotation 和
  required/optional；可选 sidecar 缺失只令依赖 handler 返回 typed N/A。

M0 只写 UTF-8、LF、普通文件原子替换的：

```text
evaluation/runs/project_nuclear/input_discovery.json
evaluation/runs/project_nuclear/protected_inputs.json
```

## 5. M1：project arm

```powershell
python -B -m evaluation.harness.cli prepare `
  --profile project_nuclear `
  --input examples/ci/output_nuclear `
  --run-id project_nuclear `
  --out evaluation/runs/project_nuclear/project
```

运行 PDF 健康、文本层、逐页 target-only normalized Overlap/Alignment、固定图像/页面构件 IoU/presence/position、
diagnostic-only visible defects 和逐页 page_visual A/B/C。project sidecar 适用时运行 ArticleIR/flow、classification、
chain completeness/conservation、title/indent/page-kind typography、drop-cap、repair 和 terms/page-kind/drop-cap 人工
decision audit；缺 operand 的项目记 `N_A_UNSUPPORTED` 或 `NOT_EVALUABLE`，不记零分。

## 6. M2：一次 GPT-4o baseline 中译英

从冻结 decisions 无损生成：

```text
evaluation/runs/project_nuclear/baseline_translation/NUCLEAR_terms.csv
source,target,tgt_lng
tgt_lng=en
```

必须由上游 `Glossary.from_csv()` 与 `--glossary-files` 加载，并传 `--no-auto-extract-glossary`。配置固定为
zh→en、`gpt-4o`、`examples/ci/output_nuclear_baseline` 和
`evaluation/runs/project_nuclear/baseline_translation/working`。

```powershell
python -B -m evaluation.harness.run_single_baseline preflight `
  --profile project_nuclear `
  --project-input examples/ci/output_nuclear `
  --out examples/ci/output_nuclear_baseline `
  --run-dir evaluation/runs/project_nuclear/baseline_translation

python -B -m evaluation.harness.run_single_baseline run `
  --run-dir evaluation/runs/project_nuclear/baseline_translation `
  --model gpt-4o

python -B -m evaluation.harness.run_single_baseline verify `
  --run-dir evaluation/runs/project_nuclear/baseline_translation
```

只允许启动一次 BabelDOC 翻译进程。manifest 记录 source/model/glossary hash、脱敏 argv、时间、start count、exit、
terminal status、target PDF identity、working sidecars 和 stdout/stderr 路径。API key 只从环境或 `.env` 进入子进程
环境，不进入 argv、manifest、stdout 或报告。认证、额度或模型不可用时保留失败证据并停止，不偷偷重试。

## 7. M3：baseline 公共全测评

baseline 运行与 project 相同的 PDF、版面、固定元素、文本层、defect census 和 page_visual A/B/C；project-only
handler 仍做 capability probe 并返回有 evidence 的 typed N/A。baseline 术语诊断使用
`diag.upstream_user_glossary_*`，不伪造 project HITL 决策链。

## 8. M4：同接缝 MQM v2

共同 universe 仅来自 nuclear project `joint_success` chains，并在 prepare 冻结 ordered source refs、页界与成员数。
无 chain 时两臂明确返回 `N_A_NO_CHAIN`；有 chain 时 baseline 以 source ref、规范化 source 严格相等和唯一双向包含
映射，失败 item 保留在全集。每次请求只发送本地拼好的完整中文 chain、完整英文 target chain、MQM v2 rubric、
冻结 few-shot 和 schema。

```powershell
python -B -m evaluation.harness.cli automated-mqm `
  --run evaluation/runs/project_nuclear/project `
  --prompt-version v2 `
  --model-selection evaluation/runs/mqm_v2_calibration/model_selection.json

python -B -m evaluation.harness.cli baseline-seam-mqm-prepare `
  --run evaluation/runs/project_nuclear/project `
  --baseline-manifest evaluation/runs/project_nuclear/baseline_translation/run_manifest.json

python -B -m evaluation.harness.cli baseline-seam-mqm-run `
  --run evaluation/runs/project_nuclear/project `
  --prompt-version v2 `
  --model-selection evaluation/runs/mqm_v2_calibration/model_selection.json
```

模型固定 `gpt-5.6-luna`、medium reasoning；保存 prompt/model/input identity、完整原文/译文、adequacy、fluency、
coherence、penalty、omission、duplication、boundary_break、errors、status 和证据。

## 9. M5：术语、LTCR 与人工决策

中文 source occurrence 按 NFKC 后去 Unicode 空白定位，保留原始 span/page/context；英文 target 按 NFKC、空白
折叠与 casefold 严格比较，同时保留 raw/normalized value。术语遵从按 source occurrence 测 loader、prompt、raw strict、
final strict、semantic variant、omission 和 coverage；LTCR 只按同术语跨不同 source page 的 occurrence pair 计分。

```powershell
python -B -m evaluation.harness.cli baseline-reference-prepare `
  --run evaluation/runs/project_nuclear/project `
  --baseline-manifest evaluation/runs/project_nuclear/baseline_translation/run_manifest.json

python -B -m evaluation.harness.cli term-audit-prepare `
  --run evaluation/runs/project_nuclear/project `
  --baseline-manifest evaluation/runs/project_nuclear/baseline_translation/run_manifest.json

python -B -m evaluation.harness.cli term-audit-review `
  --run evaluation/runs/project_nuclear/project `
  --model gpt-5.6-luna `
  --reasoning-effort medium

python -B -m evaluation.harness.cli term-audit-finalize `
  --run evaluation/runs/project_nuclear/project
```

所有需要人工判定的 page_visual、可见 decision/element 和 semantic variant 均由独立 A/B 代理评阅；只将结构化分歧
交 C，C 仅可选择 A/B 或标 `NOT_EVALUABLE`。保存 evaluator、prompt/input SHA、raw structured result 与 final
aggregation，并统一标记 `Agent proxy`。

## 10. 原子计分与配对

Overlap/Alignment/page_visual/文本层以 page 为原子；固定元素 IoU 以 matched fixed element；MQM 以 project chain；
术语遵从以 source occurrence；LTCR 以 cross-page pair；page-kind/drop-cap 以 human decision item。summary 直接由原子
行聚合，不二次平均。paired delta 只使用两臂合法结果 intersection，同时报告两臂 numerator/denominator/score、paired
denominator、delta、win/tie/loss、coverage 和 exclusion reason counts。

## 11. 必需输出

```text
project/final/evaluation_report.md
project/final/page_scores_detailed.md
project/final/page_scores_detailed.csv
project/final/mqm_NUCLEAR_detailed.md
project/final/mqm_NUCLEAR_items.jsonl
project/term_audit/term_occurrences_detailed.csv
project/term_audit/ltcr_NUCLEAR_vs_baseline.md
project/term_audit/decision_audit_NUCLEAR.md

baseline_translation/run_manifest.json
baseline/final/evaluation_report.md
baseline/final/page_scores_detailed.md
baseline/final/page_scores_detailed.csv
baseline/final/mqm_NUCLEAR_baseline_detailed.md
baseline/final/mqm_NUCLEAR_baseline_items.jsonl
baseline/term_audit/term_occurrences_detailed.csv

comparison/NUCLEAR_project_vs_baseline.md
comparison/page_paired_items.csv
comparison/mqm_paired_items.csv
comparison/term_paired_occurrences.csv
comparison/ltcr_paired_pairs.csv
comparison/decision_audit_items.csv
comparison/metrics_paired_summary.csv
comparison/failures_and_na.csv
```

独立报告必须包含 frozen identity、逐页两臂公共指标、每条完整 MQM 接缝、每个术语 occurrence、每个 LTCR pair、
project decisions/trace 与 baseline typed N/A 边界、原子配对汇总、失败/不可评分清单，以及该单刊主要优势、退化和典型
案例。结果只描述这一份中译英刊物，不外推为总体系统效果。

## 12. 最终验证与唯一新增 smoke

```powershell
python -B -m evaluation.harness.cli finalize --run evaluation/runs/project_nuclear/project
python -B -m evaluation.harness.cli verify --run evaluation/runs/project_nuclear/project
```

只新增一个离线 smoke，验证 NEA/NUCLEAR 两个 profile、NUCLEAR zh→en 标签/命名、baseline manifest 消费、baseline
project-only typed N/A、中文 source/英文 target 归一化与 strict/LTCR，以及 verifier 的 manifest 动态计数。不运行真实
翻译测试。

## 13. 验收与提交

验收要求：唯一 sample/source identity 通过；受保护输入和 `babeldoc/` tree 前后不变；GPT-4o 翻译进程恰好一次；两臂
适用指标均 SCORED、其他项 typed N/A；逐页、chain、term occurrence、LTCR pair 和 decision item universe 完整；paired
delta 使用同一原子 intersection；独立报告数字可追溯；NUCLEAR 输出没有错误 NEA/T5 刊名；新增 smoke 与最终 verify
均 PASS。

验收后只提交、不 push：

```powershell
git add evaluation plan/T5_04_NUCLEAR_FULL_EVALUATION_AND_BASELINE.md
git commit -m "eval: compare nuclear project output with baseline"
```

提交不得包含 API key、生成 PDF、渲染图片、raw API response、运行缓存或临时日志；仅按仓库既有白名单加入允许的
Markdown/CSV/JSONL 汇总。

## 14. 执行记录（2026-09-01）

- 起点 HEAD：`1bbf0f54cd03274f35b20511072336090bc337b2`；起点 `babeldoc/` tree：
  `ef1ab072acbdca3055f54856b67be2252e7e7b0b`。
- M0：唯一 sample 为 `nuclear-fuel-cycle-bulletin-zh`；36 页；27 条 terms、36 条 page kinds、8 条 drop caps；
  14 条 joint-success chains / 28 个成员；source identity gate 为 `MATCH`。
- 冻结 SHA-256：source `189bff3bf92e359c74476514b47a6608f7ef1a07bc585ff8ede77a356d7c363d`；project target
  `79c408a19f01c358a5de95037698698c0336977a2c115adef6ede34f765d6c67`；decisions
  `8d7055b722a0e45825fd06cc8d980ac4068ae4cfebacd14895e76ce9113c6f6d`。
- project prepare：36/36 页、14 个 automated MQM packets、6,751 条 common/trace 原子结果、318 个代理任务。
- baseline：preflight PASS；27 条 glossary entries；zh→en；自动术语抽取关闭；GPT-4o/BabelDOC 翻译进程
  恰好启动一次并以 `SUCCESS`/exit 0 结束。baseline PDF 为 36 页、35 个可读文本页，SHA-256 为
  `c8f58730da16676b56c99610e03805bd519030808c9f4194fc8ef68ce2a30814`。
- page/decision 代理评审：project 318 个任务全部完成（A/B 各 318 次、C 40 次）；baseline 36 个逐页任务全部完成
  （A/B 各 36 次、C 1 次）；无失败项。第 35 页在 project/baseline 均为空白，按证据记为 typed N/A，而非零分或缺评。
- 同接缝 MQM：project 的 14/14 chains 均 `SCORED`；baseline 映射后 13 条可配对 chain 均 `SCORED`，另 1 条严格
  保留为 `UNMAPPED`。13 条 intersection 上，NUCLEAR 在 coherence、penalty、duplication、boundary break 四项胜出，
  baseline 在 adequacy、omission 两项胜出，fluency 持平；方向计数为 4/2/1，结论为 `NUCLEAR_BETTER`。其中
  penalty 为 1.153846 vs 2.153846，coherence 为 3.923077 vs 3.461538；NUCLEAR omission 较差，为 0.307692 vs
  0.076923。
- 术语与 LTCR：冻结 399 个 source occurrences、6,188 个跨页 pair；50 个对齐任务全部完成（A/B 各 50 次、C
  27 次），无失败。5,418 个 paired intersection 上，NUCLEAR LTCR 0.657807，baseline 0.675341，delta
  -0.017534，W/T/L 为 578/4,167/673；NUCLEAR final strict compliance 为 0.586466，baseline 为 0.546366，
  delta +0.040100。
- 公共逐页指标：35 个可评分页上，NUCLEAR page visual 4.728571，baseline 4.585714，delta +0.142857；
  reference-free overlap/alignment 均为越低越好，NUCLEAR 分别为 0.669910/0.004618，baseline 为
  0.613919/0.003341，因此这两项 baseline 更优；1,461 个 fixed elements 的 presence、position 和 IoU 两臂相同。
- PDF 视觉复核覆盖 source/project/baseline 的全部 36 页，确认第 35 页为空白，并复核了报告中的代表性病理：project
  第 21 页有游离片段，baseline 第 22 页有断词/中文残留，第 4 页有明显中英混排。这些问题均已进入逐页或术语/MQM
  证据，不作为运行失败隐藏。
- 唯一新增 `test_nuclear_smoke` 与既有 NEA 单刊 smoke 均 PASS；最终 `finalize` 成功，`verify` 返回
  `{"status":"PASS","errors":[]}`。外部 API 阶段已在用户明确授权后完成，账本均按 item 续跑，未重启 baseline
  翻译进程。
