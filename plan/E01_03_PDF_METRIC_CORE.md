# P03 执行计划：PDF、intake 与确定性版面测量核心

## 1. 本计划的唯一执行者与停止点

本计划只交给P03专用写入Agent `e01_p03_executor`。主控只传入本阶段变量、等待receipt、运行第13节验收命令并决定是否创建P04专用Agent。P03不读取任何真实target PDF，不调用模型或翻译API，不运行真实分数；它必须把P10/P11会调用的production CLI、精确公式、阈值、taxonomy、错误语义和golden fixtures一次实现完整，写receipt后停止。

P03 成功时只允许产生 evaluator 代码、合同、测试、build report、handoff 和 receipt；写完 receipt 后立即停止。

## 2. 主控必须传入的精确变量

```bash
: "${E01_REPO_ROOT:?controller must pass canonical repo root}"
: "${E01_BATCH_ID:?missing E01_BATCH_ID}"
: "${E01_STAGE_ID:?must be P03}"
: "${E01_ATTEMPT_ID:?missing E01_ATTEMPT_ID}"
: "${E01_ATTEMPT_MODE:?missing E01_ATTEMPT_MODE}"
: "${E01_DISPATCH_GENERATION:?missing six-digit dispatch generation}"
: "${E01_CONTROLLER_DISPOSITION:?missing E01_CONTROLLER_DISPOSITION}"
: "${E01_CONTROLLER_DISPOSITION_SHA256:?missing E01_CONTROLLER_DISPOSITION_SHA256}"
: "${E01_ACCEPTED_HEAD:?missing logical predecessor accepted HEAD}"
: "${E01_BASE_SHA:?missing E01_BASE_SHA}"
: "${E01_PREV_RECEIPT:?missing E01_PREV_RECEIPT}"
: "${E01_PREV_RECEIPT_SHA256:?missing E01_PREV_RECEIPT_SHA256}"
: "${E01_PREV_HANDOFF:?missing E01_PREV_HANDOFF}"
: "${E01_PREV_HANDOFF_SHA256:?missing E01_PREV_HANDOFF_SHA256}"
: "${E01_PREV_ACCEPTANCE:?missing E01_PREV_ACCEPTANCE}"
: "${E01_PREV_ACCEPTANCE_SHA256:?missing E01_PREV_ACCEPTANCE_SHA256}"
: "${E01_PREV_ATTEMPT_ID:?missing E01_PREV_ATTEMPT_ID}"
: "${E01_STAGE_PLAN:?missing E01_STAGE_PLAN}"

test "${E01_STAGE_ID}" = P03
case "${E01_ATTEMPT_ID}" in attempt-[0-9][0-9][0-9]) ;; *) exit 64 ;; esac
case "${E01_DISPATCH_GENERATION}" in [0-9][0-9][0-9][0-9][0-9][0-9]) ;; *) exit 64 ;; esac
test "${E01_STAGE_PLAN}" = plan/E01_03_PDF_METRIC_CORE.md
cd "${E01_REPO_ROOT}"
git cat-file -e "${E01_ACCEPTED_HEAD}^{commit}"
git cat-file -e "${E01_BASE_SHA}^{commit}"
test "$(git rev-parse HEAD)" = "${E01_BASE_SHA}"
test "${E01_PREV_ACCEPTANCE}" = ".runtime/e01/${E01_BATCH_ID}/control/controller/accepted/P02.json"

# 这是 identity 前唯一允许读取的 control metadata；失败立即停止，不建 attempt/receipt。
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-accepted-predecessor \
  --acceptance "${E01_PREV_ACCEPTANCE}" --acceptance-sha256 "${E01_PREV_ACCEPTANCE_SHA256}" \
  --receipt "${E01_PREV_RECEIPT}" --receipt-sha256 "${E01_PREV_RECEIPT_SHA256}" \
  --handoff "${E01_PREV_HANDOFF}" --handoff-sha256 "${E01_PREV_HANDOFF_SHA256}" \
  --attempt-id "${E01_PREV_ATTEMPT_ID}" --expected-stage P02 \
  --batch-id "${E01_BATCH_ID}" --accepted-head "${E01_ACCEPTED_HEAD}" --strict
test "$(uv run --frozen --no-sync --project evaluation/e01 e01-eval control accepted-head --acceptance "${E01_PREV_ACCEPTANCE}")" = "${E01_ACCEPTED_HEAD}"

E01_STAGE_DIR=".runtime/e01/${E01_BATCH_ID}/control/stages/${E01_STAGE_ID}/${E01_ATTEMPT_ID}"
E01_ATTEMPT_IDENTITY="${E01_STAGE_DIR}/attempt_identity.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control init-stage-attempt \
  --batch-id "${E01_BATCH_ID}" --stage "${E01_STAGE_ID}" --attempt-id "${E01_ATTEMPT_ID}" \
  --mode "${E01_ATTEMPT_MODE}" --dispatch-generation "${E01_DISPATCH_GENERATION}" \
  --accepted-head "${E01_ACCEPTED_HEAD}" --working-base "${E01_BASE_SHA}" \
  --controller-disposition "${E01_CONTROLLER_DISPOSITION}" \
  --controller-disposition-sha256 "${E01_CONTROLLER_DISPOSITION_SHA256}" \
  --plan "${E01_STAGE_PLAN}" --out "${E01_ATTEMPT_IDENTITY}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-stage-journal \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --strict --rehash-all
E01_RECEIPT_PATH="${E01_STAGE_DIR}/receipt.json"
E01_HANDOFF_PATH="${E01_STAGE_DIR}/handoff_manifest.json"
E01_ARTIFACT_INDEX="${E01_STAGE_DIR}/artifact_index.json"
E01_RECEIPT_INPUT="${E01_STAGE_DIR}/receipt_write_input.json"
E01_PRIOR_RECEIPT_INDEX="${E01_STAGE_DIR}/prior_accepted_receipts.json"
```

直接前驱 preflight 必须先于 `init-stage-attempt`；其任一 path/hash/head/chain 漂移都立即停止，由主控记 `PAUSED_PROTOCOL`，且不得创建 attempt、handoff 或 receipt。preflight 通过后，`init-stage-attempt` 才是首次写入并自动绑定 `DISPATCH_BOUND`。随后 executor 必须用 P02 journal writer追加 `PREDECESSOR_VERIFIED`；每次提交后追加 `HEAD_ADVANCED`，若 `RESUME_OPEN` 发现上次已提交但未入 journal 的连续 descendant commits，则先追加 `RECOVERED_HEAD_ADVANCE`；准备 terminal inputs 后最后追加 `TERMINAL_PREPARED`。缺任一必需事件不得写 receipt。

双 HEAD 与三种入口逐字服从 P02：`NEW` 只允许 attempt-001/generation-000001 且 `accepted=base=current HEAD`；`NEW_AFTER_DISPOSITION` 只允许新 attempt/generation-000001，`base=current HEAD=closed receipt.head_sha`，而 `E01_ACCEPTED_HEAD` 保持本阶段逻辑前驱不变；`RESUME_OPEN` 只允许同一无 receipt attempt 的下一连续 generation，`base=current HEAD` 且 journal 证明它是 attempt origin descendant。`NEW`/`RESUME_OPEN` 的 disposition 两值必须为 `NONE`；`NEW_AFTER_DISPOSITION` 必须重哈希主控派发的 canonical disposition。全阶段 diff、scope 和保护检查一律从 `E01_ACCEPTED_HEAD` 计算，不能从恢复基点截断。executor 不得扫描 attempt/accepted 目录、自造 ID、猜 latest 或启动下一阶段。

## 3. 开始前的强制 rehash

```bash
git merge-base --is-ancestor "${E01_ACCEPTED_HEAD}" "$(git rev-parse HEAD)"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "${E01_PREV_RECEIPT}" --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "${E01_PREV_RECEIPT}" --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt-chain --tip-acceptance "${E01_PREV_ACCEPTANCE}" --tip-acceptance-sha256 "${E01_PREV_ACCEPTANCE_SHA256}" --from P01 --through P02 --rehash-all --out "${E01_PRIOR_RECEIPT_INDEX}"
test -f "${E01_PRIOR_RECEIPT_INDEX}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-contracts --require-all-registered --reject-unassigned
```

随后重新哈希并比对 P01/P02 handoff 中的以下输入：

```text
evaluation/e01/frozen/audit/product_tree.lock.json
evaluation/e01/frozen/audit/source_manifest.lock.json
evaluation/e01/frozen/audit/historical_artifacts.lock.json
evaluation/e01/frozen/audit/upstream_capabilities.lock.json
evaluation/e01/frozen/audit/tool_reuse.lock.json
evaluation/e01/contracts/status_contract.v1.json
evaluation/e01/contracts/metric_registry.v1.json
evaluation/e01/contracts/tool_strategy.v1.json
evaluation/e01/schemas/item_result.schema.json
evaluation/e01/schemas/metric_result.schema.json
```

任一 SHA 漂移、P02 未验收或 HEAD 不等于 base 时，写阻塞 receipt 并停止；不得继续开发。

## 4. P03 独占冻结的合同

P02 只提供共享 status/schema/registry/tool enum。以下内容必须由 P03 写入并哈希冻结，后续 P07/P10/P11 无权调整：

```text
evaluation/e01/contracts/pdf_metric_contract.v1.json
evaluation/e01/contracts/pdf_element_taxonomy.v1.json
evaluation/e01/contracts/pdf_asset_matching.v1.json
evaluation/e01/contracts/pdf_text_layer.v1.json
evaluation/e01/contracts/pdf_intake.v1.json
evaluation/e01/schemas/pdf_element.schema.json
evaluation/e01/schemas/source_paragraph.schema.json
evaluation/e01/schemas/pdf_artifact.schema.json
evaluation/e01/provenance/pdf_dependencies.lock.json
evaluation/e01/contracts/build/P03/*.formula.json
evaluation/e01/contracts/build/P03/*.threshold.json
evaluation/e01/contracts/build/P03/build_manifest.lock.json
```

合同必须逐 handler 指向 P02 registry ID，并只在精确路径 `evaluation/e01/contracts/build/P03/{metric_id}.formula.json` 与 `evaluation/e01/contracts/build/P03/{metric_id}.threshold.json` 物化；即使指标无门槛，threshold文件也必须存在并写`threshold_policy=DESCRIPTIVE_ONLY`。文件写清operand、denominator、异常状态、aggregation输入、implementation symbol与contract SHA；不得由executor另选ref或用一个group文件代替。每条 ledger key 只允许字段 `metric_id,arm_id,subtype_id,stratum_type,stratum_value`，不能另造等价键。发现 P02 registry 无法承载本节输出时，executor必须写`executor_outcome=ABORTED_PROTOCOL`的关闭receipt并停止，主控据此得出`PAUSED_PROTOCOL`；已验收的P02不得在同batch重开或暗改，只有用户授权新batch后才能修正。

P03 只能逐 ID 消费 P02 的 `operand_universe_registry.v1.json`、`expected_result_predicate_matrix.v1.json`、`tool_strategy.v1.json` 和 `stage_action.v1.json`。operand 取得/缺失事实只能由 `operand_state.v1` 的唯一 producer 写；P03 handler 只能生成 `handler_item_result.v1`。非`AVAILABLE`默认写引用canonical `operand_state_path/operand_state_sha256`的`NOT_SCORED_OPERAND_STATE`，不得把`PAGE_MISSING`等复制成handler outcome；唯一例外是本计划逐ID公式显式列出的presence/completeness布尔项，它们把确定missing事实写成`SCORED_FROM_OPERAND_STATE,score=0`，仍原样引用state且不能伪装成普通`SCORED`观察。每个 terminal row 的 status/reason 必须由 expected matrix 的有序 predicate唯一推出；`tool_object_id/tool_strategy` 逐字引用 immutable object row，P03 只另写本阶段 `stage_action`，绝不能因“本阶段调用/新写”改 object strategy。

`pdf_intake.v1.json` 同时冻结P10 artifact状态词表，任何实现/报告不得改拼写或合并状态：

```text
pdf_state = PRESENT_VALID | MISSING | AMBIGUOUS | PRESENT_INVALID
tracking_state = PRESENT_SUPPORTED | PRESENT_SCHEMA_UNSUPPORTED | ABSENT | AMBIGUOUS
working_state = PRESENT | ABSENT | AMBIGUOUS
log_state = PRESENT | ABSENT | AMBIGUOUS
usage_evidence = PRESENT | ABSENT | NOT_EXPOSED_BY_UPSTREAM | AMBIGUOUS
```

P03 intake tests覆盖每个enum；P04 tracking adapter只填这里的`tracking_state`，P06 comparability只消费这些值。`AMBIGUOUS`永不通过first-match降级为present。

## 5. PDF 元素 taxonomy 与坐标合同

### 5.1 坐标

- 以 PDF 用户空间 point 为原始单位；先应用 page rotation，再 clip 到 CropBox。
- 归一化框为相对 CropBox 的 `[left, top, right, bottom]`，原点在可视页左上，四值均在 `[0,1]`。
- 非零 CropBox 原点、90/180/270 度 rotation、嵌套 Form XObject、clip path 和重复 placement 必须有 golden。
- 任何可见面积为 0、NaN、负宽高对象都不进入质量分母；它们进入 extraction warning ledger。
- raster合同固定为144 DPI、sRGB、无alpha；region crop在PDF用户空间四边各扩12 pt后clip至CropBox。视觉packet不得在runtime改变DPI/crop margin。

### 5.2 封闭 taxonomy

```text
TEXT_BODY
TEXT_HEADING
TEXT_CAPTION
TEXT_FURNITURE
IMAGE_CONTENT
IMAGE_FURNITURE
VECTOR_FURNITURE
FORMULA_OR_PLACEHOLDER
BACKGROUND_DECORATION
HIDDEN_OR_DUPLICATE_TEXT_LAYER
UNKNOWN_VISIBLE
```

Overlap/Alignment eligible 集合固定为前三种文本、`IMAGE_CONTENT` 和人工冻结为内容元素的 `UNKNOWN_VISIBLE`。背景、页眉页脚/页码/logo/装饰线、公式占位和隐藏重复 text layer 不进入这两个几何分母，但分别进入 fixed/furniture/formula universe。taxonomy 只能依 source/P03 规则生成；不得看 target 后手工改类。

分类必须由下列有序、封闭规则实现，并保存命中规则ID及全部判定数值，禁止只凭字体名或执行时人工印象分类。为消除跨对象循环，先做结构pass：规则1--2处理visibility/duplicate/formula identity，规则7--8把所有non-text object预分类；再对剩余visible text按规则3--6顺序取第一个命中。规则4所称`IMAGE_CONTENT`来自已完成的non-text pass；`substantive vector cluster`精确指规则8既未归为`VECTOR_FURNITURE`也未归为`BACKGROUND_DECORATION`、且P07 source-only裁定为content的`UNKNOWN_VISIBLE` vector。规则5的`BODY candidate`是预分类候选：满足规则6的字符条件并进入几何reading-flow candidate，但尚未运行heading判定；最终仍按3--6顺序落类。

1. `HIDDEN_OR_DUPLICATE_TEXT_LAYER`：render 不可见，或相同 NFKC 字符、逐字符框和绘制顺序在容差 `1e-4` 内完全重复；可见的同文重复段落不在此处删除，而由 duplicate detector处理。
2. `FORMULA_OR_PLACEHOLDER`：命中第 6.5 节的 placeholder、公式文本或 inline-equation-image identity。
3. `TEXT_FURNITURE`：页码；或规范化文本及位置指纹在同一文档至少 `max(2, ceil(page_count/2))` 页重复且框中心/四边漂移均 `<=0.015`；或位于页面顶部/底部 `0.075` 带内、长度 `<=80` code points，并由 P07 source freeze 确认为 running header/footer/credit。正文、标题和 caption 即使位于边带也不能只因位置被自动改成 furniture。
4. `TEXT_CAPTION`：非 furniture、`<=400` code points，离唯一 `IMAGE_CONTENT`/substantive vector cluster 的边缘最小距离 `<=0.025`，与该对象在正交轴的 overlap/min(width) 或 overlap/min(height) `>=0.50`，且字体中位数 `<=0.90 × body_reference_font_size`；同距离有多个对象或无 body reference 时为 `UNKNOWN_VISIBLE`，不任意选图。
5. `TEXT_HEADING`：非 furniture/caption、`<=250` code points、至多 3 行，并满足 `median_font_size >=1.20 × body_reference_font_size`，或 `bold_glyph_fraction>=0.50 && median_font_size>=1.05 × body_reference_font_size`；其后必须在同栏 `0.12` 归一化垂直距离内存在 BODY candidate。没有唯一后继时为 `UNKNOWN_VISIBLE`。
6. `TEXT_BODY`：其余含至少一个 Unicode letter/number/CJK、参与第 5.3 节 reading flow 的可见 text block。仅标点/符号且非公式的对象为 `UNKNOWN_VISIBLE`。
7. `IMAGE_FURNITURE`：decoded-pixel identity 与归一化位置按第3条的重复门槛成立，或 P07 明确锁定为 logo/running ornament；其余有非零面积且不是 inline equation 的 raster 为 `IMAGE_CONTENT`。
8. `VECTOR_FURNITURE`：线宽 `<=1.5 pt` 的 rule/border、重复位置的 vector logo，或只承担页眉页脚/栏线分隔的 cluster。覆盖 CropBox 面积 `>=0.50`、不携带 text/image semantic anchor 的底色/纹理为 `BACKGROUND_DECORATION`。其他可见 vector cluster 是 `UNKNOWN_VISIBLE`，并只在 P07 source-only content/decoration裁定后决定是否进入内容全集。

`body_reference_font_size` 是文档内先排除第1--3类及页面边带后，按 glyph count 加权的可见 text-run font-size 中位数；候选不足 100 个 glyph 时退回该页同定义中位数，仍不足时分类为 `UNKNOWN_VISIBLE` 而非猜值。`content` 固定指 `TEXT_BODY|TEXT_HEADING|TEXT_CAPTION|IMAGE_CONTENT` 以及 P07 裁为内容的 `UNKNOWN_VISIBLE`；`decoration/furniture` 指其余类别。P07 可以裁定 `UNKNOWN_VISIBLE` 的 content/decoration，但不得覆写已由以上规则唯一分类的对象。

每个抽取元素至少输出：

```text
document_id, arm_id, page_number, element_id, kind
bbox_pdf, bbox_crop_normalized, clip_bbox, rotation, z_order, visible_area
text_raw, text_nfkc, font_summary, glyph_count, positioned_unicode_count
xobject_ref, form_lineage, decoded_pixel_sha256, placement_index
extraction_warnings
```

### 5.3 Source paragraph universe 支持

P03 必须实现 source paragraph extraction，不把 PDF text block 直接等同为段落。固定算法：按 page 的可见字符建立行；同栏中相邻行的 baseline gap 不超过该栏正文 median line height 的 `1.8`、左右缩进变化不超过 CropBox 宽 `0.08` 且无 heading/furniture boundary 时合并；跨栏/跨页永不自动合并。每段保存 page、column、char spans、bbox、reading-order candidate、raw/NFKC text、hash 和 unresolved flags。P07 可用 source-only Agent 补 seam semantic unit，但不能改 P03 的原始段落 ledger。

“同栏”必须按同一算法判定：先使用第 6.5 节 source primary-grid 的 vertical cells；两行 bbox center 落在同一个非 spanning cell才是同栏。宽度 `>=0.80` CropBox 的 spanning line单独取 `column_id=SPAN`，只能与另一个 `SPAN` 合并。若该页没有唯一 primary grid，则两行的水平交集除以较窄行宽必须 `>=0.80`，且中心横坐标差 `<=0.05`；任一行同时满足两个候选栏、vertical text或grid tie时为 `column_id=AMBIGUOUS`，不自动合并。该规则也用于“heading 后继 BODY 同栏”的判断，禁止 P07/P11另设近似规则。

## 6. 精确指标合同

### 6.1 Overlap

对一页 `N` 个 eligible 框 `s_i`：

```text
Overlap = (1/N) * sum_i sum_(j != i) area(s_i intersect s_j) / area(s_i)
```

这是有向双重求和。`N=0` 没有数学分母，该page的 handler item 为 `OMITTED_BY_CONTRACT`；如果某terminal stratum没有任何可评分page，唯一终态是 P02 TGT profile 的 `NOT_APPLICABLE/NO_DENOMINATOR`，不能误写成 mapping unresolved。`N=1`必须是 `SCORED`，page value固定为0；只要stratum中至少一页可评分，就按可评分页聚合并报告固定全集coverage。另输出text-text、text-image、image-image pair ledger。框clip后才计算；浮点运算验收绝对误差`1e-9`。

### 6.2 Alignment

所有轴坐标已归一化。对每个 eligible 元素，分别求 left/center/right/top/middle/bottom 与任一其他 eligible 元素相同轴的最近绝对距离，取六项最小值 `d_i`：

```text
Alignment = (1/N) * sum_i -log(1 - min(d_i, 1 - 1e-12))
```

值越小表示越贴近共享轴。`N=0`或`N=1`都没有最近邻分母，该page的 handler item 固定为`OMITTED_BY_CONTRACT`；若某terminal stratum最终没有任何可评分page，唯一终态是 P02 TGT profile 的`NOT_APPLICABLE/NO_DENOMINATOR`。只要有至少一页满足`N>=2`，terminal row按可评分页聚合并报告固定全集coverage。此分支与 operand mapping 无关，禁止写`NOT_EVALUABLE/OPERAND_MAPPING_UNRESOLVED`。evidence同时保存未clip的`d_i`。不得改为target-vs-source位置误差。

### 6.3 IoU、asset identity 与位置阈值

```text
IoU(a,b) = area(a intersect b) / area(a union b)
```

source image identity 为 `decoded RGBA pixel bytes + width + height` 的 SHA-256；object number 只作 lineage evidence，不作跨 PDF identity。同页重复使用同一图时，`page + pixel_sha256 + placement_index` 是独立实例。

匹配步骤固定：

1. 只在同一 source/target page、同一 identity/type 内建立候选边；
2. 使用 normalized bbox 四边 L1 距离作成本，求最小总成本的一对一 assignment；
3. 若最优 assignment 不唯一，实例记 `AMBIGUOUS`，不得任取一个；
4. pixel identity 缺失时，只有 P07 source freeze 明确允许的 furniture text/vector fingerprint 才能进入对应 universe；不做感知相似“猜图”；
5. asset metric 的primary operand是P07已写定为`AVAILABLE`的`source_fixed_assets_v1` row，P11不得另造arm-specific asset state。document与supporting target-page operand都`AVAILABLE`、但限定页内可确定identity/placement缺失时，presence handler写`SCORED,score=0,quality_outcome=FAIL`；IoU/position handler按本合同写`OMITTED_BY_CONTRACT`并降低coverage，不能伪造IoU=0。document-arm不可用只引用document state且不评分；预期页缺失时presence按6.6唯一写引用supporting page state的`SCORED_FROM_OPERAND_STATE,score=0`，IoU/position仍不评分。不能把整臂/整页缺失字面量复制成asset outcome；ambiguous同样不评分并进入coverage。

位置通过阈值由 P03 固定：匹配框四边最大绝对 normalized drift `<=0.005`，且中心欧氏 drift `<=0.005`。连续 drift 和 IoU 都保留；阈值只能决定 `fixed_asset_position`，不能删掉连续分数。页面尺寸比较 MediaBox/CropBox 每边绝对误差 `<=0.01 pt`，rotation 必须完全相同。

### 6.4 Searchable 与 selectable

先排除 P07 冻结的 pure-image source page。其余 target page：

- `searchable=true` 当且仅当存在至少 1 个可见 Unicode letter/number/CJK 字符，且可见抽取字符中 U+FFFD、未映射 CID 和非法 control 总比例 `<=1%`；空白与标点不计分母。
- `selectable=true` 当且仅当页面 content stream 存在 text-showing object，并且上述可见字符中 `>=95%` 具有正面积、落在 CropBox 内的唯一 glyph/char bbox。
- source-derived query coverage 是独立 evidence：仅对 P07 锁定、P10 能唯一映射到目标实现的 query 计算；无目标映射时不得让 page binary 失败，也不得全 PDF 反搜。

### 6.5 Grid、reading order、formula 与可见缺陷

P03 实现 source/target primary-grid candidate、reading-order candidate、formula/placeholder identity 与 P11 封闭 defect detectors。`pdf_metric_contract.v1.json` 必须逐字暴露以下 numeric fields，P11 verifier按字段名取值，不允许另设默认值：

```text
grid_line_merge_tolerance_norm = 0.003
gutter_edge_tolerance_norm = 0.005
column_boundary_match_tolerance_norm = 0.010
row_boundary_match_tolerance_norm = 0.010
min_gutter_width_norm = 0.015
min_grid_support_fraction = 0.50
min_cell_element_overlap_fraction = 0.25
reading_order_axis_tolerance_norm = 0.005
```

这些以及下表 detector 阈值的来源字段统一写 `PRE_TARGET_OPERATIONAL_HEURISTIC`，inclusive/exclusive语义按本文，配套边界fixtures；它们支持operation/diagnostic quality outcome，不宣称来自外部gold或统计最优。Overlap/Alignment/IoU连续值本身为descriptive，不以这些阈值改写。

grid candidate来自可见 content 框边缘的投影聚类，且 representative、support、gutter 和 occupancy 定义全部冻结：

1. vertical grid只取每个 content bbox 的 left/right edge，horizontal grid只取 top/bottom edge；先按坐标、element ID、edge side排序，再把坐标差 `<=grid_line_merge_tolerance_norm` 的边作为无向图连通分量。每个 element 对同一分量至多贡献一次。
2. 分量 representative 是 edge coordinate 按其 bbox 在正交轴的正可见span加权的中位数。设排序坐标/权重为`(c_i,w_i)`、`W=sum(w_i)`：累计权重首次严格超过`W/2`时取该`c_i`；若累计权重恰在相邻`c_i,c_{i+1}`之间等于`W/2`，取`(c_i+c_{i+1})/2`。零权重edge不进入分量。support是所有贡献bbox在正交轴投影区间的union length除以CropBox对应长度，重叠区间只计一次，不能用span求和制造超过1的支持度。
3. vertical representative 只有在其两侧最近 content 边之间形成宽度 `>=min_gutter_width_norm` 的无内容 open band，且 support `>=min_grid_support_fraction` 时才成为 column boundary；horizontal 同理成为 row boundary。band内任何 content bbox 面积都必须为0；恰触边不算进入 open band。primary grid 是所有通过门槛的 representative 按坐标排序后的唯一集合，加上 CropBox四边；没有通过项是合法单格 grid，component representative 或 open band tie则整页 grid=`AMBIGUOUS`。
4. 相邻 vertical/horizontal boundaries 的笛卡尔积定义 cells。对每个 content element和cell，若 `area(element∩cell)/area(element) >= min_cell_element_overlap_fraction`，该 element占用该cell；恰等于0.25计占用。`cell_occupancy[r,c]` 是是否存在占用元素；`cell_adjacency` 是两个共边cell都occupied时为1，否则0。spanning element可以占多个cell，且 element→cell bitset、occupancy matrix和adjacency matrix都保存，不能只保存列数。
5. source-target column/row boundary分别按0.010 inclusive gate作保持顺序的一对一最小总成本匹配；候选数量不同、任一 boundary无合法边、或最小总成本有多个 assignment 时不任取。匹配成功后每个对应 gutter edge drift还必须 `<=0.005`，并比较完全相同维度的 occupancy和adjacency；target 多/少 cell、拓扑或占用不同均为可判 `x_i=0`。

“最优 tie”按未四舍五入 rational/Decimal cost 判断；显示舍入不得影响分支。grid合同必须保存 representatives、component members、union-support intervals、open-band bounds、element→cell bitset、occupancy和adjacency，P11不得仅从渲染图目测重建。

source reading-order输出DAG而非强行全序：同一column中，A的bottom不高于B的top加0.005时建A→B；同一horizontal band且vertical overlap占较小框至少0.50时，现代横排 en/zh 均按left-to-right建边；跨column按left-to-right，spanning heading在各column首block之前，spanning footer在末block之后。框在axis tolerance内重叠、vertical text或规则产生cycle时保留`AMBIGUOUS_EDGE`，不得任意打破tie。P11只对P07锁定的non-ambiguous edges检查target reading-order warning。

formula/placeholder candidate也必须可重复：显式placeholder只接受 `{{NAME}}`、`<NAME>`、`%(NAME)s|d|i|f` 三种完整token形式，NAME为1–80个ASCII letter/digit/underscore/colon/hyphen；公式文本candidate要求同一text span至少含1个letter/digit、至少2个Unicode Math/运算符字符且不属于普通标点；inline equation image要求其中心落在正文line band内、高度为该line median glyph height的0.5–2.5倍。identity分别为保留运算符/顺序的NFKC exact string，或decoded pixel SHA+source paragraph ID+ordinal。vector cluster不能唯一序列化时标unknown，不进入hard denominator。P11只有在source identity经tracking/raw/PDF局部映射唯一时检查“恰好一次”；显式placeholder必须字节规范化后相等，equation image必须pixel identity相等，缺/重/mapping ambiguous分别记账。

生产缺陷阈值固定：

| detector | 冻结规则 |
| --- | --- |
| untranslated residue | en→zh 连续至少 4 个 Latin letters；zh→en 连续至少 2 个 CJK；排除 P07 source allowlist |
| text-image overlap | target text area overlap `>=0.10` 且对应 source placement `<0.02` |
| text-text collision | 不同非嵌套 text block 对较小框 overlap `>=0.05` |
| body/title overflow | 仅 `BODY` 或 `HEADING` 角色的可见 glyph 任一边超 CropBox `>0.5 pt`；caption、页眉页脚、页码、装饰文字和未定角色不能触发此 subtype |
| fragment cluster | 同区至少 5 个长度不超过 2 的 target-script fragment，median gap `<1em`，中心半径 `<=0.05` |
| abnormal whitespace | 最大 grid empty cell page ratio `>max(source ratio+0.10, 0.30)` |
| broken glyph | U+FFFD、`.notdef`、空 CID map，或可见 glyph 有框无 Unicode |
| visible duplicate | 同一规范化 target paragraph 出现在两个不相交区域而 source/tracking 仅一实例 |
| visible missing | tracking final paragraph 在限定 region 无唯一 PDF 候选 |
| reading-order warning | PDF object order 与 source-frozen flow candidate 发生可判逆序；P11 写确定性缺陷 terminal（`subtype_id=reading_or_column_discontinuity`），并同时生成 P14 可见代理候选；两者是不同 provenance，P14 不覆盖 P11 |

这些都是 diagnostic detector，不得被报告为人工缺陷真值。

### 6.6 其余 P03 handler 的 terminal 数学定义

P03 的 15 个 handler 全部使用下列共同聚合器，不能由 P11 另选 micro/macro：item 先产生 `x_i`；document row 的 `numerator=sum(x_i for SCORED or contract-defined confirmed-missing)`、`denominator=对应有数值的item数`、`value=numerator/denominator`；direction/overall row 对具有可评分 document value 的文档做**等权 document macro**，即 `numerator=sum(document_value)`、`denominator=scored_document_count`、`value=numerator/denominator`。arm只存在于canonical key的`arm_id`，不得另造arm stratum。每层另存固定全集的 `eligible_count`、`scored_count`、`unknown_count=eligible_count-scored_count` 和 `coverage=scored_count/eligible_count`。

状态分支必须先于公式且不能混用：

- 当前registry view的fixed universe `eligible_count=0`只允许`NOT_APPLICABLE/NO_CASE`；`eligible_count>0`但该handler的数学有效分母为0（例如Overlap页`N=0`或Alignment页`N<2`后整个stratum无可评分页）才只允许`NOT_APPLICABLE/NO_DENOMINATOR`。两支的`value/numerator/denominator=null`，不能写一个看似成功的0。
- 每个 source document × arm 都先消费 P10 写定的 document operand state。PDF 缺失、不可打开、hash/身份冲突时该document-arm为`ARM_UNAVAILABLE`，全部相关handler item写`NOT_SCORED_OPERAND_STATE`并引用同一state；对应document metric row固定`NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE`且数值全null。direction/overall只从仍有document value的文档做macro并显式报告coverage；若该层没有任何document value，也固定为同一not-evaluable终态。不得把一个或十二个不可用PDF当质量0。
- document-arm PDF有效而预期target page不存在时，P11作为`target_pages_v1` terminal producer写唯一`PAGE_MISSING` state。asset/formula/source paragraph 等 source-only universe仍由P07保持唯一source state，P11不得另造target副本；当supporting target page可用且限定region内可确定目标实现缺失时，presence/integrity handler对这个`AVAILABLE` source operand写`SCORED,score=0,quality_outcome=FAIL`。当supporting target page为`PAGE_MISSING`时，下表明确的presence/completeness formula仍把该source item保留在fixed denominator并给numerator零贡献，handler唯一写`SCORED_FROM_OPERAND_STATE,score=0`并在`evidence_refs`绑定supporting page state path/hash；连续几何/位置/顺序/缺陷写`OMITTED_BY_CONTRACT`或按matrix不可评，绝不伪造IoU、Overlap、Alignment、position drift、order或defect count为0。`EXPECTED_TARGET_ITEM_MISSING`只可由P02 universe registry确实指派的arm-specific terminal producer使用，P11不能把它用作通用缺失标签。
- `eligible_count>0 && scored_count=0`且没有 evaluator/reviewer failure时，先运行该ID在P02 expected matrix中的有序predicate：Overlap/Alignment 的数学无分母按6.1/6.2得到`NOT_APPLICABLE/NO_DENOMINATOR`；真正identity/operand无法唯一映射才是`NOT_EVALUABLE/OPERAND_MAPPING_UNRESOLVED`。evaluator runtime failure固定为`FAILED/EVALUATOR_RUNTIME_ERROR`。

把confirmed page/item missing保留在fixed denominator并给numerator零贡献的封闭handler只有：`layout.primary_grid_preservation`（仅supporting page为`PAGE_MISSING`；有效页的合法单格target grid直接按拓扑比较为普通`SCORED 0/1`）、`conservation.page_dimensions`（`PAGE_MISSING`）、`conservation.fixed_asset_presence`、`conservation.source_to_translation`、`conservation.formula_placeholder`、`text_layer.searchable`和`text_layer.selectable`。这些missing分支一律是`SCORED_FROM_OPERAND_STATE,score=0`；除此之外primary非`AVAILABLE`必须为`NOT_SCORED_OPERAND_STATE`。primary source operand为`AVAILABLE`而supporting target page/unit缺失时，handler保留primary state ref并在`evidence_refs`绑定supporting state path/hash；page存在且限定region内确定缺失才是普通`SCORED,score=0`。extractor异常由operand producer写`EXTRACTION_FAILED`，若是handler自身异常则写`RUNTIME_FAILED`；两者不能伪装成“grid missing”。`conservation.page_count`只在两个document page count均可读取时评分，合法但不相等为`x_i=0`；整臂`ARM_UNAVAILABLE`绝不进入零贡献分支。`layout.fixed_image_iou`、`layout.page_furniture_iou`、`conservation.fixed_asset_position`、`conservation.reading_order`、`layout.overlap`、`layout.alignment`和`defects.final_deterministic_census`都不以missing作数值零。P11 verifier必须逐primary/supporting operand state×metric做golden，不得按“布尔/连续”临时推断。

| handler | 冻结 item universe、`x_i` 与 terminal value |
| --- | --- |
| `layout.overlap` | 每个锁定 target page 一个 item；`x_i` 是 6.1 的 page Overlap。valid page 但 `N=0` 不可评分，`N=1` 的 `x_i=0`。 |
| `layout.alignment` | 每个锁定 target page 一个 item；`x_i` 是 6.2 的 page Alignment；`N<2` 不可评分。 |
| `layout.fixed_image_iou` | P07 锁定的每个 `IMAGE_CONTENT` source placement × arm；唯一匹配时 `x_i=IoU`。有效target page内可确定缺placement时该source operand的IoU handler=`OMITTED_BY_CONTRACT`；预期页或document-arm不可用时引用supporting page/document state，均不伪造0。ambiguous同样无数值，coverage永远以全部source placements为分母。 |
| `layout.page_furniture_iou` | P07 锁定的 `TEXT_FURNITURE/IMAGE_FURNITURE/VECTOR_FURNITURE` placement × arm；与 fixed image 相同的 primary/source operand、supporting target state、IoU、missing、ambiguous 和 coverage 规则。 |
| `layout.primary_grid_preservation` | 每个有 source primary grid 的 page × arm；唯一可判时 `x_i=1` 当且仅当 column/row node 数相同、全部 source/target boundary 按 6.5 gate 单调一对一匹配、每个 gutter edge 在容差内且二值 cell-occupancy adjacency matrix 完全相同，否则 `x_i=0`；tie/ambiguous 不可评分。另存各边界 drift 与 topology reason。 |
| `conservation.page_count` | 12 documents × arm；target PDF通过身份/可打开性验收且两侧page count均可读取时，`x_i=1[source_page_count=target_page_count]`，所以合法PDF的页数不等为可判质量`x_i=0`。该document-arm PDF缺失、不可打开或身份冲突为`ARM_UNAVAILABLE`，document row固定`NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE`且不产生`x_i`；绝不使用`EXPECTED_TARGET_ITEM_MISSING`或`PAGE_MISSING`表达整份PDF不可用。该ID只允许document/direction/overall strata。 |
| `conservation.page_dimensions` | 85 source pages × arm；arm及该文档存在时，`x_i=1` 当 target 同页存在、MediaBox/CropBox 四边均在 `0.01 pt` 内且 rotation 完全相同，否则 `0`；缺页为canonical `PAGE_MISSING`且handler=`SCORED_FROM_OPERAND_STATE,x_i=0`，extra target page 仅由 page-count 捕获。 |
| `conservation.fixed_asset_presence` | 全部 P07 `AVAILABLE` fixed-asset source operands × arm；唯一present为`SCORED,score=1`；arm存在且supporting target page缺失时为`SCORED_FROM_OPERAND_STATE,score=0`并保留fixed denominator，page存在但asset在限定页内确定缺失时为`SCORED,score=0,quality_outcome=FAIL`；ambiguous为unknown。 |
| `conservation.fixed_asset_position` | 同一 fixed asset universe；唯一 identity match 时按 6.3 两个 inclusive gate 同时通过为 `1`、否则 `0`；missing/ambiguous 不进 scored denominator，但仍进 eligible/coverage。 |
| `conservation.source_to_translation` | 全部P07 eligible source paragraphs × arm；native evidence明确唯一产生目标单元为1；supporting target page缺失时formula保留fixed denominator并给零贡献，page/window存在且native evidence或完整限定window证明目标单元缺失时为`SCORED,score=0,quality_outcome=FAIL`；tracking absent/schema unsupported/mapping ambiguous为unknown。 |
| `conservation.formula_placeholder` | 全部P07 `AVAILABLE` formula/placeholder source operands × arm；目标PDF局部identity唯一且**恰出现一次**为1；supporting target page缺失时formula给零贡献，page/限定region存在但identity缺失或重复时为可判`SCORED,score=0,quality_outcome=FAIL`；request/response/PDF三层evidence分开保存，任一层absence不可推断另一层；局部映射不唯一为unknown。 |
| `conservation.reading_order` | P07 锁定的全部 non-ambiguous source DAG edges × arm；两端唯一映射且 target 保持方向为 `1`、可判逆序为 `0`、端点缺失/冲突/不唯一为 unknown。document value 即 `preserved/(preserved+inverted)`。 |
| `text_layer.searchable` | 除P07 pure-image source page外的每个source page × arm；按6.4判定为1/0；arm存在时target page缺失为canonical `PAGE_MISSING`且handler=`SCORED_FROM_OPERAND_STATE,x_i=0`；query coverage只作evidence。 |
| `text_layer.selectable` | 与searchable相同page universe；按6.4判定为1/0；arm存在时target page缺失为canonical `PAGE_MISSING`且handler=`SCORED_FROM_OPERAND_STATE,x_i=0`。 |
| `defects.final_deterministic_census` | 对 170 page-arm items × P02 的 10 个 defect subtype，`x_i` 为该 detector 在该页的**事件数**；terminal `value` 是每个 scored page 的事件数，另存 `pages_with_event/scored_pages`。target/page missing 不被解释成 detector 事件，记 quality missing/unknown；detector 异常才是 evaluator failure。 |

`source_to_translation`、formula 和 reading-order 的 coverage 是 operand 可观察性，不是质量分；missing/presence 等布尔项的 `0` 是真实质量结果。以上定义连同 6.1--6.5 必须逐 handler 序列化进精确路径 `evaluation/e01/contracts/build/P03/{metric_id}.formula.json`，build verifier逐 ID 对照，禁止把正文公式留给 P11 实现时解释。

### 6.7 `page_label` strata 的唯一聚合规则

P02允许且P03必须实现`page_label`的精确ID为全部五个layout IDs、除`conservation.page_count`外的六个P03 absolute-conservation IDs、两个text-layer IDs和`defects.final_deterministic_census`；`conservation.page_count`只允许document/direction/overall，不得生成page_label。label只来自P07冻结的`page_kind_11` assignments：

- 原子 item继承其 source anchor page 的全部 label；同一页有多个 label时，该页在每个对应 label row中各出现一次，同一 label内绝不重复。asset/paragraph/formula/reading-order item使用其 source anchor page；跨页 item使用合同中左/起始 source page，且保存另一端但不复制 item。
- 每个 `page_label=L` row先在每个文档内聚合属于 L 的原子 items，再对有可评分值的文档做等权 document macro；confusion/event secondary也从 L 的原子 items重算。若该 label 的 eligible=0，唯一终态为 `NOT_APPLICABLE/NO_DENOMINATOR`。
- `document`、`direction`、`overall` row永远直接从原始 fixed universe聚合；85张source page及其items各出现一次。禁止合并11个 label row构造 overall，因而 multi-label page不会在 overall重复计权。

build fixture必须含一页两个label、同文档同label多页、无case label以及缺页，逐项证明label内一次、overall唯一页、page-count绝不产生page_label row和missing状态语义。

## 7. 质量失败与 evaluator 失败必须分开

- document-arm PDF缺失、损坏或身份冲突只由对应operand producer写`ARM_UNAVAILABLE`；有效PDF内缺页只由`target_pages_v1` producer写`PAGE_MISSING`。handler item不得复制这些字面量：primary operand非available时写`NOT_SCORED_OPERAND_STATE`并引用原row；primary source operand available、限定region内可判目标缺失时按presence/integrity合同写`SCORED,score=0,quality_outcome=FAIL`。页数/尺寸不符和元素缺失保留fixed item并形成可判质量 outcome；不得抛成 evaluator crash，也不得对非presence/completeness metric补0。
- 合法 PDF 导致 extractor 异常、contract 无法执行、计算出 NaN、同输入重复运行 hash 不同：`FAILED/EVALUATOR_RUNTIME_ERROR`，阶段失败。
- identity/mapping 不唯一：唯一operand producer写`MAPPING_UNRESOLVED`，consumer handler写`NOT_SCORED_OPERAND_STATE`并报告coverage；terminal row由matrix得到`NOT_EVALUABLE/OPERAND_MAPPING_UNRESOLVED`。
- Overlap 的`N=1`是合法`SCORED,value=0`；Alignment 的`N<2`及Overlap的`N=0`按6.1/6.2进入`OMITTED_BY_CONTRACT`，其无有效分母terminal只允许`NOT_APPLICABLE/NO_DENOMINATOR`。pure-image合法豁免按对应expected predicate处理，不是失败。
- P10/P11 的 production CLI 进程必须继续处理其他 fixed items，但 verifier 对任何 evaluator failure 返回非零。

## 8. 必须实现并离线测试的 production CLI

P03 是以下命令的实现 owner；P10/P11 只能调用，不能现场补代码：

```text
e01-eval intake arms --repo-root PATH --batch-id ID --strict
e01-eval intake extract --repo-root PATH --batch-id ID
e01-eval intake freeze-universes --repo-root PATH --batch-id ID
e01-eval intake verify --repo-root PATH --batch-id ID --require-all-universes --strict
e01-eval measure pdf-layout --repo-root PATH --batch-id ID --frozen-only
e01-eval measure hard-conservation --repo-root PATH --batch-id ID --frozen-only
e01-eval measure text-layer --repo-root PATH --batch-id ID --frozen-only
e01-eval measure visible-defects --repo-root PATH --batch-id ID --frozen-only
e01-eval metrics verify-group --batch-id ID --group pdf_layout_completeness --require-full-ledger
e01-eval pdf source-paragraphs --source-manifest PATH --out PATH
e01-eval pdf verify-golden --strict
```

`intake arms` 必须只接受 P01 锁定的 12 个历史 PDF identity 和 P09 batch-owned 新臂；不得用 glob first-match。`intake extract` 输出 elements/rasters/paragraph candidates。`freeze-universes` 只做笛卡尔乘法与 item IDs，不做评分；target map/blind provider 是 P04/P06 的冻结接口。`intake verify --require-all-universes` 必须验证 24 docs、170 pages、50 seams 及 P07 各 source universe 的两臂守恒，缺任何显式 universe lock时非零退出。

P10 production输出路径也是P03合同的一部分：`intake arms`原子创建 `evaluation/e01/frozen/target/artifact_index.lock.json`；`intake extract`只写 `.runtime/e01/{batch_id}/intake/pdf_elements/**` 与 `.runtime/e01/{batch_id}/intake/rasters/**`；`intake freeze-universes`原子创建 `evaluation/e01/frozen/target/item_universes.lock.json`。每个lock含builder/contract/input hashes且已存在时只允许byte-identical idempotence。`intake verify`必须把这些路径当唯一canonical，不接受调用方替代路径。

P11四个measure命令共同、原子地产生以下canonical输出；任何命令失败不得留下伪完整ledger：

```text
evaluation/e01/reports/{batch_id}/ledgers/P11_items.jsonl
evaluation/e01/reports/{batch_id}/ledgers/P11_metrics.jsonl
evaluation/e01/reports/{batch_id}/layout_geometry.json
evaluation/e01/reports/{batch_id}/fixed_assets.json
evaluation/e01/reports/{batch_id}/page_text_layer.json
evaluation/e01/reports/{batch_id}/deterministic_visible_defects.json
.runtime/e01/{batch_id}/evidence/P11/**
```

`metrics verify-group`验证这些exact paths、每行canonical key、contract hash和evidence hash；P11不得改名。

## 9. 工具与 fork 决策

下表 `object tool_strategy` 必须逐字引用 P02 immutable object registry；`stage_action` 是单独的本阶段记录。`—`表示本阶段不得为该对象生成 action row，不是新的 strategy 值。

| 对象 | object `tool_strategy`（不变） | P03 `stage_action` |
| --- | --- | --- |
| `tools/eval_report.py` | `DO_NOT_FORK`；若 checkout 有该文件也只记 provenance | `—`；不得调用 |
| 功能项目 `layout_geometry.py` | `DO_NOT_FORK`；taxonomy/operand 不同 | `—`；不得调用 |
| PyMuPDF | `PINNED_DEPENDENCY`；版本与 wheel SHA 写 P03 lock | `CALL_UNCHANGED` |
| BabelDOC 产品 parser/renderer | `REUSE_UNCHANGED` | `—`；P03不 import、不调用 |
| extractor、intake、公式、detector、verifier | `NEW_IMPLEMENTATION` | `CREATE_IMPLEMENTATION` |

evaluation 包不得被 `babeldoc/**` import，P03 也不得 import `babeldoc.*`。

PyMuPDF版本固定为`1.26.4`；`uv.lock`和`pdf_dependencies.lock.json`保存实际平台wheel/source SHA。若该版本在执行平台不可安装，P03阻塞，不能静默换版本。

## 10. 实现与输出路径

```text
evaluation/e01/src/e01_eval/pdf/**
evaluation/e01/src/e01_eval/intake/**
evaluation/e01/src/e01_eval/metrics/pdf_*.py
evaluation/e01/src/e01_eval/cli.py
evaluation/e01/pyproject.toml
evaluation/e01/uv.lock
evaluation/e01/contracts/pdf_*.v1.json
evaluation/e01/contracts/build/P03/**
evaluation/e01/schemas/pdf_*.json
evaluation/e01/provenance/pdf_dependencies.lock.json
evaluation/e01/tests/fixtures/pdf/**
evaluation/e01/tests/golden/pdf/**
evaluation/e01/reports/${E01_BATCH_ID}/build/P03_pdf_core_build_report.json
${E01_HANDOFF_PATH}
${E01_RECEIPT_PATH}
```

唯一 tracked 写入范围是 `evaluation/e01/**` 中上述 P03 文件；共享 `cli.py`、`pyproject.toml`、`uv.lock` 只能追加本节所需 command registration 和已冻结 PyMuPDF dependency，不得顺带重排或升级其他依赖。不得创建新翻译 output root，不得打开 `examples/ci/output_baseline/**` 内容，不得读取 reviewer target side，不得改 root dependency、产品、source、annotation 或 P02 registry。

## 11. Golden 与测试

fixtures 至少覆盖：0/1/2元素、完全/部分 overlap、六轴 alignment、零面积、非零 CropBox、三种 rotation、嵌套 form、同图多 placement、最优匹配 tie、missing asset、背景文字、BODY/HEADING/CAPTION/FURNITURE/content-decoration各条分类及unknown、正常/乱码/图像-only/隐藏重复 text layer、0.009/0.011 pt 尺寸边界、0.0049/0.0051 normalized position 边界、grid representative/union-support/open-band/occupancy/tie、段落同栏/跨栏/跨行、单个及全部document-arm `ARM_UNAVAILABLE`、有效PDF的`PAGE_MISSING`、有效页内`EXPECTED_TARGET_ITEM_MISSING`、multi-label page与overall唯一页、合法质量失败与 evaluator crash；还必须逐个验证 15 个 handler 的 item numerator/denominator、page→document→direction→overall document-macro、page_label、unknown/coverage 和边界值，不允许只测 helper。

```bash
uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_pdf_coordinates.py
uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_pdf_extraction.py
uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_pdf_metrics.py
uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_pdf_assets.py
uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_pdf_text_layer.py
uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_source_paragraphs.py
uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_intake_cli_contract.py
uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_pdf_production_cli.py
uv run --frozen --no-sync --project evaluation/e01 e01-eval pdf verify-golden --strict
```

production CLI contract test 必须对全部第 8 节命令用 isolated fixtures 运行，不能只检查 `--help`。

## 12. Executor 完成、handoff 与 receipt

完成时必须满足：P03 所有 registry handlers 有 implementation symbol；所有 production CLI fixture 成功；真实 target bytes read=0；network calls=0；quality/evaluator failure fixtures 可区分；产品保护 hash不变。

handoff 必须列出 P03 全部合同、逐 handler formula/threshold refs、schema、dependency lock、golden hash、production CLI test report 和 build report。第11节每个 executor test 都只能通过 `e01-eval control record-executor-test` 执行一次并写入 `${E01_STAGE_DIR}/tests/<command-id>.json`；不得裸跑后手填结果。实现与build report提交后追加`HEAD_ADVANCED`；若本generation接手了已提交未入链的工作，则先追加`RECOVERED_HEAD_ADVANCE`。receipt 的四个HEAD由writer派生为`accepted_head_sha,attempt_origin_sha,last_dispatch_base_sha,head_sha`，调用方不得注入或用`E01_BASE_SHA`冒充最终HEAD。

正常、blocked和aborted共用同一闭环。只有`READY_FOR_VALIDATION`使用literal next stage `P04`；`BLOCKED_EXTERNAL|BLOCKED_AUTHORITY|BLOCKED_PERMISSION|BLOCKED_PLAN_AMBIGUITY|ABORTED_PROTOCOL`必须使用CLI字面量`NONE`并提供`--block-code/--block-evidence-ref`，writer将JSON `next_stage_suggested`派生为null。predecessor preflight失败发生在identity前，禁止运行本闭环；普通turn中断且工作可恢复时保持attempt open并由主控派发`RESUME_OPEN`，不能假造blocked receipt。

`receipt_write_input.invariants`只能含P02封闭的六个boolean key：`plan_hashes_unchanged,branch_unchanged,worktree_unchanged,protected_hashes_unchanged,stage_scope_respected,next_stage_started`；所有闭合路径的`next_stage_started=false`。handler覆盖率、target/API计数、golden结果等build facts只写本阶段build report并由artifact index引用，禁止塞进receipt invariants。`artifact_index.json`和`receipt_write_input.json`只能由下列canonical producer原子创建；artifact specs必须按第4/10节固定列表与P02 registry精确展开、逐项传入，禁止glob/discovery或手写JSON。

```bash
test -d "${E01_STAGE_DIR}" && test -f "${E01_PRIOR_RECEIPT_INDEX}"
git merge-base --is-ancestor "${E01_ACCEPTED_HEAD}" "$(git rev-parse HEAD)"

# 对第11节每个command-id分别执行；下面一条展示唯一合法包装形态。
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-executor-test \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --command-id p03_pdf_golden \
  --argv-redacted-json '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","pdf","verify-golden","--strict"]' \
  --out "${E01_STAGE_DIR}/tests/p03_pdf_golden.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval pdf verify-golden --strict

uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-artifact-index \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" \
  --artifact-spec 'p03_build_report|evaluation/e01/reports/'"${E01_BATCH_ID}"'/build/P03_pdf_core_build_report.json|e01.p03_pdf_core_build_report.v1|INTERNAL|application/json' \
  --artifact-spec 'p03_build_manifest|evaluation/e01/contracts/build/P03/build_manifest.lock.json|e01.contract_build_manifest.v1|INTERNAL|application/json' \
  --artifact-spec 'p03_pdf_dependencies|evaluation/e01/provenance/pdf_dependencies.lock.json|e01.pdf_dependencies.v1|INTERNAL|application/json' \
  --out "${E01_ARTIFACT_INDEX}"

case "${E01_EXECUTOR_OUTCOME}" in
  READY_FOR_VALIDATION)
    E01_RECEIPT_BRANCH=(--next-stage P04)
    ;;
  BLOCKED_EXTERNAL|BLOCKED_AUTHORITY|BLOCKED_PERMISSION|BLOCKED_PLAN_AMBIGUITY|ABORTED_PROTOCOL)
    : "${E01_BLOCK_CODE:?blocked/aborted receipt needs E01_BLOCK_CODE}"
    : "${E01_BLOCK_EVIDENCE_REF:?blocked/aborted receipt needs evidence ref}"
    E01_RECEIPT_BRANCH=(--next-stage NONE --block-code "${E01_BLOCK_CODE}" --block-evidence-ref "${E01_BLOCK_EVIDENCE_REF}")
    ;;
  *) exit 64 ;;
esac
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-receipt-input \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --executor-agent-id "${E01_EXECUTOR_AGENT_ID}" \
  --executor-outcome "${E01_EXECUTOR_OUTCOME}" \
  --test-result "${E01_STAGE_DIR}/tests/p03_pdf_golden.json" \
  --invariant plan_hashes_unchanged=true --invariant branch_unchanged=true \
  --invariant worktree_unchanged=true --invariant protected_hashes_unchanged=true \
  --invariant stage_scope_respected=true --invariant next_stage_started=false \
  --output-artifact-id p03_build_report --output-artifact-id p03_build_manifest \
  --output-artifact-id p03_pdf_dependencies "${E01_RECEIPT_BRANCH[@]}" \
  --out "${E01_RECEIPT_INPUT}"

: "${E01_TERMINAL_SEQUENCE:?controller must pass next six-digit journal sequence}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-journal-payload \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --event-type TERMINAL_PREPARED \
  --evidence-ref "artifact_index=${E01_ARTIFACT_INDEX}" \
  --evidence-ref "receipt_input=${E01_RECEIPT_INPUT}" \
  --evidence-ref "prior_index=${E01_PRIOR_RECEIPT_INDEX}" \
  --out "${E01_STAGE_DIR}/journal/payloads/terminal_prepared.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control append-stage-journal \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --sequence "${E01_TERMINAL_SEQUENCE}" \
  --event-type TERMINAL_PREPARED --payload "${E01_STAGE_DIR}/journal/payloads/terminal_prepared.json" \
  --out "${E01_STAGE_DIR}/journal/events/${E01_TERMINAL_SEQUENCE}.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-stage-journal \
  --attempt-identity "${E01_ATTEMPT_IDENTITY}" --strict --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-handoff --stage "${E01_STAGE_ID}" --batch-id "${E01_BATCH_ID}" --attempt-id "${E01_ATTEMPT_ID}" --artifact-index "${E01_ARTIFACT_INDEX}" --out "${E01_HANDOFF_PATH}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-receipt --stage "${E01_STAGE_ID}" --batch-id "${E01_BATCH_ID}" --attempt-id "${E01_ATTEMPT_ID}" --plan "${E01_STAGE_PLAN}" --accepted-head "${E01_ACCEPTED_HEAD}" --receipt-input "${E01_RECEIPT_INPUT}" --handoff "${E01_HANDOFF_PATH}" --prior-receipt-index "${E01_PRIOR_RECEIPT_INDEX}" --out "${E01_RECEIPT_PATH}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "${E01_RECEIPT_PATH}" --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "${E01_RECEIPT_PATH}" --rehash-all
```

三条artifact spec是handoff的顶层可传递root；`p03_build_manifest`必须逐文件列出第4/10节其余contract/schema/formula/threshold/test-golden的path/hash，verifier递归重哈希并拒绝漏项，因此不是用三个条目缩小交付范围。READY前所有第11节测试结果都必须作为额外repeatable `--test-result` 输入；示例只展示一条，不能只跑这一条。executor 不得写 PASS。建议提交主题：`eval(e01): implement frozen PDF and intake core`。写完receipt后停止。

## 13. 主控只读验收

```bash
: "${E01_VERIFY_TMP:?controller must pass an existing temp directory outside the repo}"
E01_RECEIPT_OUTCOME="$(jq -er '.executor_outcome' "${E01_RECEIPT_PATH}")"
case "${E01_RECEIPT_OUTCOME}" in
  READY_FOR_VALIDATION) ;;
  BLOCKED_EXTERNAL) E01_CONTROLLER_CONCLUSION=PAUSED_EXTERNAL ;;
  BLOCKED_AUTHORITY) E01_CONTROLLER_CONCLUSION=PAUSED_AUTHORITY ;;
  BLOCKED_PERMISSION) E01_CONTROLLER_CONCLUSION=PAUSED_PERMISSION ;;
  BLOCKED_PLAN_AMBIGUITY) E01_CONTROLLER_CONCLUSION=PAUSED_PLAN_AMBIGUITY ;;
  ABORTED_PROTOCOL) E01_CONTROLLER_CONCLUSION=PAUSED_PROTOCOL ;;
  *) exit 64 ;;
esac
if [ "${E01_RECEIPT_OUTCOME}" != READY_FOR_VALIDATION ]; then
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "${E01_RECEIPT_PATH}" --strict
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "${E01_RECEIPT_PATH}" --rehash-all
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-stage-journal --attempt-identity "${E01_ATTEMPT_IDENTITY}" --strict --rehash-all
  exit 75
fi
: "${E01_ACCEPTANCE_OUTCOME:?must be STAGE_ACCEPTED or STAGE_ACCEPTED_WITH_DATA_FAILURES}"
E01_HEAD_SHA="$(jq -er '.head_sha' "${E01_RECEIPT_PATH}")"
E01_VERIFY_TMP_REAL="$(python -B -c 'import os,sys; print(os.path.realpath(sys.argv[1]))' "${E01_VERIFY_TMP}")"
case "${E01_VERIFY_TMP_REAL}" in "${E01_REPO_ROOT}"|"${E01_REPO_ROOT}"/*) exit 64 ;; esac
export TMPDIR="${E01_VERIFY_TMP_REAL}" XDG_CACHE_HOME="${E01_VERIFY_TMP_REAL}/xdg-cache" UV_CACHE_DIR="${E01_VERIFY_TMP_REAL}/uv-cache" PYTHONDONTWRITEBYTECODE=1
E01_VALIDATION_DIR=".runtime/e01/${E01_BATCH_ID}/control/controller/validation/P03/${E01_ATTEMPT_ID}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control begin-controller-validation \
  --batch-id "${E01_BATCH_ID}" --stage P03 --attempt-id "${E01_ATTEMPT_ID}" \
  --receipt "${E01_RECEIPT_PATH}" --handoff "${E01_HANDOFF_PATH}" \
  --expected-head "${E01_HEAD_SHA}" --plan "${E01_STAGE_PLAN}" \
  --expect-command p03_receipt_strict --expect-command p03_handoff_rehash \
  --expect-command p03_pdf_golden --expect-command p03_test_suite \
  --expect-command p03_stage_journal --expect-command p03_git_scope \
  --out "${E01_VALIDATION_DIR}/validation_intent.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p03_receipt_strict \
  --argv-redacted-json "$(jq -cn --arg p "${E01_RECEIPT_PATH}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-receipt","--receipt",$p,"--strict"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p03_receipt_strict.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "${E01_RECEIPT_PATH}" --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p03_handoff_rehash \
  --argv-redacted-json "$(jq -cn --arg p "${E01_RECEIPT_PATH}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-handoff","--receipt",$p,"--rehash-all"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p03_handoff_rehash.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "${E01_RECEIPT_PATH}" --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p03_pdf_golden \
  --argv-redacted-json '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","pdf","verify-golden","--strict"]' \
  --out "${E01_VALIDATION_DIR}/verifier_results/p03_pdf_golden.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval pdf verify-golden --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p03_test_suite \
  --argv-redacted-json '["uv","run","--frozen","--no-sync","--project","evaluation/e01","pytest","-p","no:cacheprovider","-q","evaluation/e01/tests/test_pdf_coordinates.py","evaluation/e01/tests/test_pdf_extraction.py","evaluation/e01/tests/test_pdf_metrics.py","evaluation/e01/tests/test_pdf_assets.py","evaluation/e01/tests/test_pdf_text_layer.py","evaluation/e01/tests/test_source_paragraphs.py","evaluation/e01/tests/test_intake_cli_contract.py","evaluation/e01/tests/test_pdf_production_cli.py"]' \
  --out "${E01_VALIDATION_DIR}/verifier_results/p03_test_suite.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 pytest -p no:cacheprovider -q evaluation/e01/tests/test_pdf_coordinates.py evaluation/e01/tests/test_pdf_extraction.py evaluation/e01/tests/test_pdf_metrics.py evaluation/e01/tests/test_pdf_assets.py evaluation/e01/tests/test_pdf_text_layer.py evaluation/e01/tests/test_source_paragraphs.py evaluation/e01/tests/test_intake_cli_contract.py evaluation/e01/tests/test_pdf_production_cli.py
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p03_stage_journal \
  --argv-redacted-json "$(jq -cn --arg p "${E01_ATTEMPT_IDENTITY}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-stage-journal","--attempt-identity",$p,"--strict","--rehash-all"]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p03_stage_journal.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-stage-journal --attempt-identity "${E01_ATTEMPT_IDENTITY}" --strict --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --command-id p03_git_scope \
  --argv-redacted-json "$(jq -cn --arg b "${E01_ACCEPTED_HEAD}" --arg h "${E01_HEAD_SHA}" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-git-scope","--stage","P03","--accepted-head",$b,"--head",$h]')" \
  --out "${E01_VALIDATION_DIR}/verifier_results/p03_git_scope.json" -- \
  uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-git-scope --stage P03 --accepted-head "${E01_ACCEPTED_HEAD}" --head "${E01_HEAD_SHA}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control seal-controller-verifier-index \
  --intent "${E01_VALIDATION_DIR}/validation_intent.json" --results-dir "${E01_VALIDATION_DIR}/verifier_results" \
  --out "${E01_VALIDATION_DIR}/verifier_index.lock.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-controller-acceptance \
  --validation-intent "${E01_VALIDATION_DIR}/validation_intent.json" \
  --verifier-index "${E01_VALIDATION_DIR}/verifier_index.lock.json" \
  --acceptance-outcome "${E01_ACCEPTANCE_OUTCOME}" \
  --out ".runtime/e01/${E01_BATCH_ID}/control/controller/accepted/P03.json"
```

非READY分支在三项只读复验后以75暂停，不创建controller acceptance，也不启动P04。阻塞解除或修复获批后，主控必须运行`write-controller-disposition --batch-id "${E01_BATCH_ID}" --stage P03 --closed-attempt-id ... --receipt ... --receipt-sha256 ... --controller-conclusion "${E01_CONTROLLER_CONCLUSION}" --authorized-next-attempt-id ... --resolution-evidence-ref ... --out ".runtime/e01/${E01_BATCH_ID}/control/controller/dispositions/P03/${E01_ATTEMPT_ID}.json"`；随后只可开启同stage的`NEW_AFTER_DISPOSITION`，其中accepted head保持closed receipt的logical accepted head，working base/current HEAD等于closed receipt head。不得为非READY receipt写acceptance或开启P04。

主控的六条 verifier 只能通过 `record-controller-verifier` 的 `--` 后 argv 执行，不得先裸跑再补记录；它们均为 `--frozen --no-sync` 且不写 repo。主控另外从已重哈希 handoff 确认 build report 的 `real_target_files_opened=0`、`paid_requests=0`、`registered_P03_handlers_without_implementation=0`。只有 sealed index 和 controller acceptance 都写成后才可开启 P04。
