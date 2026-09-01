# T5-02：T5 对 baseline 的跨页 LTCR 与 T5 人工决策审计

## 1. 目标

本计划由一个 Codex 执行者一次完成，承接 `T5_01_EVALUATE_12_CORPUS_AND_BASELINE.md` 的
T5 manifest 和 baseline 文档映射。本轮不重复版面、MQM、repair 或翻译，只新增两组结果：

1. 在同一批 source term、同一组跨页 occurrence pair 上，比较 T5 与 baseline 的跨页术语一致性 LTCR。
2. 逐条审计 T5 `*.decisions.json` 中的 terms、page kinds 和 drop caps 是否被读取、应用并保留到最终输出。
3. 将 T5-01 已有公共指标、MQM 和本轮 LTCR 按“逐语料”和“翻译方向”重新汇总，所有方向统计都直接平均
   原子计分单元，不平均十二份语料的文档均值。

用户已授权本批评价调用 API，并允许发送原文、译文、PDF 和渲染页面。离线预检通过后连续执行，不逐项申请
授权。密钥只从环境变量读取，不写入报告、缓存或提交。

## 2. 输入与前置条件

从评价仓库当前最新提交 `e4d8698a9f896f64e55e6fe17ab8e56a9ea7c528` 开始实现。

输入：

```text
T5 manifest:       evaluation/runs/project_T5/input_manifest.json
T5 outputs:        examples/ci/output_T5
baseline manifest: .runtime/e01/translation/run_manifest.json
historical source: evaluation/e01/frozen/source/term_decisions.json
historical census: evaluation/e01/frozen/source/term_occurrences.json
```

离线预检必须确认：

- T5 manifest 包含十二份文档；
- 每份 T5 decision、source PDF、target PDF 和所需 tracking/应用报告仍与 manifest 哈希一致；
- baseline 与 T5 的同名文档 source PDF SHA-256 相同；
- T5 与 baseline target PDF 均可读取文本层；
- 每份 decision 文件都能解析，未知 section 和无效值直接列为 `INVALID_DECISION_FILE`。

若 `evaluation/runs/project_T5/input_manifest.json` 尚未生成，先执行 T5-01 的 `prepare`，不得为本计划另造一套
文档清单。source 不同的文档停止 LTCR 配对并列入失败表；其他文档继续。

历史冻结数据目前记录 107 条人工术语、293 个 source occurrence、33 个具有跨页 pair 的术语和 958 个
跨页 source pair。这些数字用于漂移核对。本轮正式分母从 T5 当前 decisions 和 source PDF 重新冻结；若数量
不同，报告新增、删除和变化项，继续按当前人工 decision 审计。

## 3. 复用和新增代码

不 fork 外部工具，不改翻译项目代码。

复用：

- `evaluation/e01/terminology.py`
  - `normalize_term_text()`；
  - `leftmost_longest_occurrences()`；
  - `ltcr_pair_counts()` 的规范化口径。
- `evaluation/e01/source_freeze.py` 的 source occurrence census 思路和稳定 ID 字段。
- `evaluation/harness/trace.py` 中读取 HITL、page kind、drop-cap sidecar 的字段约定。
- `evaluation/harness/baseline_seam_mqm.py` 中 baseline tracking 的段落展平和 source-ref 映射思路。
- T5-01 已生成的盲化页面资产和 A/B/C 审阅结果；可直接复用的条目不再次调用模型。

新增：

```text
evaluation/harness/term_audit.py
evaluation/harness/term_audit_report.py
evaluation/harness/test_term_audit_smoke.py
```

CLI 新增三个轻量命令：

```text
term-audit-prepare
term-audit-review
term-audit-finalize
```

不要把新逻辑塞进旧 E01 固定计数流程，也不要重写 T3/T4 历史工件。

## 4. 冻结人工术语与 source occurrence

### 4.1 术语权威

每份 T5 `*.decisions.json` 的 `terms` 映射是本轮术语权威。每条术语冻结：

```text
document_id
term_id
source_term
prescribed_target
decision_file
decision_file_sha256
source_pdf_sha256
```

`term_id` 使用：

```text
term:<document_id>:<SHA256(normalized_source_term) 前 12 位>
```

这样 decision JSON 的键顺序变化不会改变身份。自动抽取术语、review HTML 中的机器建议和 MQM 错误标签都不进入
LTCR 分母。

### 4.2 occurrence census

在每份 source PDF 的逐页文本上使用 leftmost-longest 规则定位人工 source term。每个 occurrence 冻结：

```text
occurrence_id
document_id
term_id
source_page
source_span_start/end
source_text
paragraph/source_ref candidates
```

同页相互覆盖的长短术语由 leftmost-longest 去重。decision 中存在但 source PDF 没有出现的术语记
`N_A_ZERO_SOURCE_OCCURRENCE`；它仍参加“decision 是否加载”的审计，不参加 prompt、最终遵从或 LTCR。

### 4.3 跨页 pair universe

对同一文档、同一术语的 occurrence 做无序两两组合，仅保留 `source_page_i != source_page_j` 的 pair：

```text
pair_id = SHA256(document_id + term_id + occurrence_id_i + occurrence_id_j)
```

同页重复不进入本轮 LTCR。只有一个 source page 的术语记 `N_A_NO_CROSS_PAGE_PAIR`。

## 5. 从 T5 与 baseline 提取 occurrence 译法

### 5.1 候选范围

对每个 source occurrence，分别在 T5 和 baseline arm 中定位目标译法：

1. 先用 source ref 和 source page 映射 tracking paragraph；
2. tracking 中存在唯一 paragraph 时，保存 raw input/output 和 target page；
3. 在对应最终 PDF 页面文本中查找规定译法及 tracking 输出中的候选短语；
4. 唯一严格命中直接记 `STRICT_LITERAL`；
5. 无唯一命中时生成盲化对齐 packet，不用整份 PDF 全局计数替代 occurrence 对齐。

每个 packet 包含：

- source term 和该 occurrence 的 source context；
- 该 occurrence 对应的 target paragraph/output；
- 对应最终 target page 的文本和渲染图；
- occurrence id 和 arm 的匿名 ID；
- 规定译法只用于 T5 decision compliance；baseline packet 不要求采用规定译法。

### 5.2 审阅模型只做 span 对齐

同一文档/术语/arm 的未解决 occurrences 可合并为一个小批 packet。审阅模型必须逐 occurrence 返回：

```json
{
  "occurrence_id": "...",
  "status": "ALIGNED|OMITTED|NOT_SCORABLE",
  "observed_target_span": "原样摘录或 null",
  "target_page": 1,
  "rationale": "简短依据"
}
```

审阅模型不计算 LTCR，不判断哪一臂更好，也不统一不同页面上的写法。代码在收到逐 occurrence 原样 span 后计算
一致性，避免模型根据整份文档印象直接给分。

严格命中无需 API。其余条目由 A、B 独立审阅；span 规范化后相同即采用，状态或 span 不同才交 C。沿用当前
`gpt-5.6-luna`，medium reasoning；模型、参数、prompt SHA 和审阅 provenance 全部记录。

### 5.3 规范化

比较 observed span 时仅执行：

- Unicode NFKC；
- 删除 soft hyphen；
- 合并布局空白；
- 英文 target 执行 casefold。

标点、词序、译名和缩写变化保留，因而会计作不一致。原始 span 始终保留在明细中。

## 6. 跨页 LTCR 计算与 T5/baseline 配对

对每个 arm 和每个跨页 pair：

```text
consistent(pair) = 1, norm(target_i) == norm(target_j)
                   0, 两个 span 都可靠且不同
LTCR = Σ consistent(pair) / 可靠 pair 数
```

`OMITTED` 和 `NOT_SCORABLE` 不作为某种译法参与相等比较。为避免遗漏造成虚高，同时报告：

- frozen source pairs：source 冻结的全部跨页 pair；
- scorable pairs：该 arm 两端都得到可靠 span 的 pair；
- alignment coverage：scorable / frozen；
- omission count 和 not-scorable count；
- LTCR on scorable pairs。

T5 对 baseline 的主比较使用 paired intersection：同一个 `pair_id` 在两臂均可评分。分别在完全相同的 paired
分母上计算：

```text
LTCR_T5_paired
LTCR_baseline_paired
delta = LTCR_T5_paired - LTCR_baseline_paired
```

同时输出：

- 每术语 LTCR；
- 每文档 micro LTCR；
- corpus micro LTCR；
- 每术语 macro 平均；
- 每文档 macro 平均；
- EN→ZH、ZH→EN 分方向结果；
- pair-level win/tie/loss：T5 consistent 且 baseline inconsistent 为 win，反向为 loss，其余为 tie。

不得把 prescribed target compliance 混入 LTCR。baseline 即使使用另一种译名，只要跨页写法一致，其 LTCR 仍可
得分；规定译法是否采用只在 T5 decision audit 中评价。

### 6.1 T5 与 baseline 的两类对比表

除 LTCR 专项表外，读取 T5-01 的 atomic ledger、page paired items 和 MQM paired items，为所有两臂同口径指标
生成以下两类对比。

#### A. 逐语料对比

每份语料、每个可配对指标单独报告：

```text
document_id, direction, metric_id,
T5_numerator, T5_denominator, T5_score,
baseline_numerator, baseline_denominator, baseline_score,
paired_units, delta, win, tie, loss, coverage
```

适用指标至少包括：逐页 reference-free Overlap/Alignment、固定元素 IoU、文本层、page_visual、同接缝 MQM、
跨页 LTCR。项目专属 ArticleIR、repair、HITL 和 decision compliance 没有 baseline 同口径 operand，单独列为
`N_A_UNSUPPORTED_BASELINE`，不制造 delta。

#### B. 按翻译方向对比

分别生成 `EN_TO_ZH` 和 `ZH_TO_EN`。每个指标直接汇总该方向的原子计分单元：

```text
score_direction = Σ numerator_item / Σ denominator_item
```

没有显式 numerator/denominator 的原子分数按每个 item 权重 1 计算。计分单元按指标保持：

- 版面和 page_visual：page；
- 固定元素 IoU：匹配的固定 element；
- MQM：paired chain；
- LTCR：paired cross-page occurrence pair；
- 术语遵从：source occurrence；
- page-kind/drop-cap 审计：human decision item。

方向统计不得先求每份语料均值再平均。T5/baseline delta 只在两臂共同可评分的同一 item intersection 上计算；
每行同时报告 paired item 数和 coverage，避免语料页数或 chain 数不同造成隐藏分母变化。

## 7. T5 人工 decision 审计

### 7.1 文件身份与应用链

对十二份 decision 文件记录：

- 当前文件 SHA-256；
- `hitl_apply` 记录的 decisions SHA-256；
- schema 是否有效；
- terms/page_kinds/drop_caps 数量；
- HITL 是否完整读取；
- skipped 项和原因。

哈希不同记 `DECISION_DRIFT`。当前人工文件继续作为审计期望值，不能用运行时旧值覆盖。报告同时列出实际应用
值，便于定位“文件后来改变”或“运行未采用当前 decision”。

### 7.2 term decisions

每条 term decision、每个 source occurrence 审计四层：

1. `LOADED`：source/target 是否出现在 `hitl_apply.applied.terms`，且目标值完全相同；
2. `PROMPT_DELIVERED`：对应 tracking request 是否同时包含 source term 和规定 target；
3. `RAW_COMPLIANT`：raw translation 中该 occurrence 的 observed span 是否严格等于规定 target；
4. `FINAL_COMPLIANT`：最终 PDF 中该 occurrence 的 observed span 是否严格等于规定 target。

严格比较失败时，复用 occurrence 对齐结果，再由 A/B/C 给一个诊断字段：

```text
SEMANTIC_VARIANT | WRONG_TRANSLATION | OMITTED | NOT_SCORABLE
```

`SEMANTIC_VARIANT` 仍然不计入 strict compliance，因为人工 decision 规定了具体目标写法；它在报告中单列，避免
把合理变体与错误翻译合并。

术语审计不得继续使用当前 `trace.evaluate_decisions()` 的“整份最终 PDF 命中次数 >= source occurrence 数”作为
逐 occurrence 结论。全局计数只保留为诊断字段。

### 7.3 page-kind decisions

对 `page_kinds` 每条 decision 记录：

- page number 和人工 kind；
- `page_classify` 的 machine kind；
- effective kind；
- source 是否为 human、confidence 是否为 1.0；
- effective kind 是否等于人工 kind；
- 下游 page policy/typography sidecar 是否读取同一 effective kind；
- T5-01 已有 page-kind 可见审阅结果。

结构字段全部一致记 `APPLIED`。缺 sidecar 记 `NOT_EVALUABLE`，字段冲突记 `NON_COMPLIANT`。已有盲化可见审阅结果
直接复用；缺失时才补 A/B/C 审阅。

### 7.4 drop-cap decisions

对 `drop_caps` 每条 decision 记录：

- source ref、page、`keep|flatten`；
- candidate id、source text/style fingerprint、config/decision version；
- candidate 是否仍存在且指纹相同；
- apply report 和 intent 是否采用同一 verdict；
- render 是否 committed；
- `keep` 的首字视觉保留，或 `flatten` 的普通首行及文本完整性。

结构链由 sidecar 确定；可见结果复用 T5-01 drop-cap 审阅，缺失时由 A/B 独立审阅、C 裁决分歧。某条人工 decision
指向 stale/missing candidate 时记 `REJECTED_STALE_DECISION`，不能降为无适用案例。

### 7.5 不合并异质分数

最终分别报告：

- decision file identity pass rate；
- term load、prompt delivery、raw strict、final strict 和 semantic variant rate；
- page-kind structural/visible compliance；
- drop-cap structural/visible compliance。

不把 terms、page kinds 和 drop caps 加权成一个总分。没有某类 decision 的文档写 `N_A_NO_DECISION`。

## 8. 输出文件

全部写入：

```text
evaluation/runs/project_T5/term_audit/
```

中间账本：

```text
source_term_universe.json
source_occurrences.jsonl
cross_page_pair_universe.jsonl
occurrence_alignment_T5.jsonl
occurrence_alignment_baseline.jsonl
review_tasks.jsonl
review_results.jsonl
decision_audit_items.jsonl
provenance.json
```

正式报告：

```text
ltcr_T5_vs_baseline.md
ltcr_occurrences_detailed.csv
ltcr_pairs_detailed.csv
ltcr_by_term.csv
ltcr_by_document.csv
comparison_by_document.md
comparison_by_document.csv
comparison_by_direction.md
comparison_by_direction.csv
decision_audit_T5.md
decision_audit_items.csv
summary.md
```

`ltcr_T5_vs_baseline.md` 按文档、术语展示：

- source term、规定译法和 source pages；
- T5 每次 occurrence 的原始 observed span、status、provenance；
- baseline 每次 occurrence 的原始 observed span、status、provenance；
- 两臂 cross-page numerator/denominator/LTCR/coverage；
- paired delta 和 win/tie/loss。

`decision_audit_T5.md` 按文档列出每条 term、page-kind、drop-cap decision 的完整证据和最终状态，随后给出各类
汇总。正文中的汇总数字必须能回溯到 CSV/JSONL 行。

`comparison_by_document.md` 对十二份语料逐一展示所有两臂可比指标。`comparison_by_direction.md` 只展示
EN→ZH、ZH→EN 两组原子计分单元汇总，并在表中写明每项实际 unit 和 paired denominator。

在 `evaluation/runs/project_T5/final/evaluation_report.md` 末尾只增加两个相对链接和一张简短汇总表，不重新生成
或改写已有版面/MQM 结果。

## 9. 执行命令

在仓库根目录运行：

```powershell
python -B -m evaluation.harness.cli term-audit-prepare `
  --run evaluation/runs/project_T5 `
  --baseline-manifest .runtime/e01/translation/run_manifest.json

python -B -m evaluation.harness.cli term-audit-review `
  --run evaluation/runs/project_T5 `
  --model gpt-5.6-luna `
  --reasoning-effort medium

python -B -m evaluation.harness.cli term-audit-finalize `
  --run evaluation/runs/project_T5

python -B -m evaluation.harness.cli verify `
  --run evaluation/runs/project_T5
```

如果 API 中断，只运行：

```powershell
python -B -m evaluation.harness.cli term-audit-review `
  --run evaluation/runs/project_T5 `
  --model gpt-5.6-luna `
  --reasoning-effort medium `
  --rerun-incomplete
```

已完成的 strict alignment、A/B/C 结果不得重复调用。

## 10. 最小测试

只增加一个离线 smoke，覆盖：

1. 同一术语位于两页，T5 两次相同、baseline 两次不同，paired delta 计算正确；
2. 单页术语得到 `N_A_NO_CROSS_PAGE_PAIR`；
3. 一端 omitted 时 pair 不进入 scorable，并降低 coverage；
4. decision SHA 漂移被记为 `DECISION_DRIFT`；
5. global PDF 中别处存在规定译法时，不能替当前 occurrence 产生假命中。

不增加 symlink、fsync、worktree、并发、部署、兼容或故障注入测试。

## 11. 验收

以下条件全部满足后完成：

- 十二份 T5 文档均出现在 decision audit；无 decision 的类别有显式 `N_A_NO_DECISION`。
- 当前 T5 term/source occurrence/pair universe 均已冻结并完成账目核对。
- 每个 cross-page pair 在两臂都有唯一 pair id 和 arm status。
- LTCR 主比较只使用两臂共同可评分的同一 pair 分母。
- arm-specific LTCR 同时报告 frozen pairs、scorable pairs 和 coverage。
- 十二份语料分别具有 T5/baseline 指标对比行；没有可比 operand 的指标有 typed N/A。
- EN→ZH、ZH→EN 的每项统计可由 atomic items 直接重算，未使用文档均值的平均值。
- 每个方向对比行记录 metric unit、paired item 数、两臂 numerator/denominator 和 coverage。
- 每个 occurrence 保留原始 target span、规范化值、target page、对齐 provenance 和状态。
- 每条 T5 term decision 有 loaded、prompt、raw、final 四层终态。
- 每条 page-kind 和 drop-cap decision 有结构证据及适用的可见审阅结果。
- decision drift、zero occurrence、single-page term、omission 和 not-scorable 均未从账本静默删除。
- baseline 不生成 decision compliance 分数。
- 报告未混用 LTCR 与规定译法遵从率。
- T3/T4、T5 既有版面和 MQM 工件哈希不变。
- 唯一 smoke 和最终 `verify` PASS。

验收后提交一次，不 push：

```powershell
git add evaluation plan/T5_02_CROSS_PAGE_LTCR_AND_DECISION_AUDIT.md
git commit -m "eval: compare T5 LTCR and audit decisions"
```

提交中不得包含 API key、PDF、渲染图、raw API response、`.runtime` 数据库或临时 dispatch 文件。
