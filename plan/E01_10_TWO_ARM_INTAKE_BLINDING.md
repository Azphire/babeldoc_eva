# P10 执行计划：两臂产物接入、固定全集与盲化

## 1. 角色、入口与停止点

本计划只供P10专用写入Agent `e01_p10_executor`执行。主控只有在P09已验收，且P09 `launch_accounting.lock.json`顶层`attempt_complete=true`、`protocol_valid=true`并证明12/12每行`process_spawn_count==1`、terminal state无歧义时才可创建并派发本Agent。terminal可以是`SUCCEEDED|TERMINAL_FAILED|BLOCKED_EXTERNAL`；已spawn后的数据失败仍进入P10固定全集。任一no-spawn、active、start ambiguity或unattempted row都禁止开启P10；不得从P09 receipt扩展launch invariants。写receipt后停止，不能执行P11。

本阶段只运行 P03/P04/P06 已实现并验收、P07 已冻结输入、P08/P09 已产生真实运行证据的 intake/extract/map/blind/verifier 命令。禁止新增或修改代码、schema、阈值、rubric、prompt、contract、run manifest 或 source freeze；发现实现错误时，executor只能写`ABORTED_PROTOCOL`关闭receipt并停止。只有主控可据此形成`PAUSED_PROTOCOL`并报告；同一batch不得回写或覆盖已验收build stage，只有用户授权全新batch后主控才可派发owner stage修复。

本阶段不评分、不调用 API、不创建 reviewer Agent、不解盲。

## 2. 环境、精确前置路径与开始重哈希

### 2.1 必需环境变量与路径推导

主控提供：

```text
E01_REPO_ROOT                 仓库绝对路径
E01_BATCH_ID                  主控冻结并派发的本批次 ID
E01_STAGE_ID                  固定 `P10`
E01_ATTEMPT_ID                主控派发的精确 `attempt-NNN`
E01_ATTEMPT_MODE              `NEW|RESUME_OPEN|NEW_AFTER_DISPOSITION`
E01_DISPATCH_GENERATION       主控派发的六位连续generation
E01_CONTROLLER_DISPOSITION    canonical disposition 路径或 `NONE`
E01_CONTROLLER_DISPOSITION_SHA256  disposition SHA-256 或 `NONE`
E01_ACCEPTED_HEAD             P09 主控验收的逻辑前驱HEAD SHA
E01_BASE_SHA                  本次dispatch瞬间current HEAD；恢复时可晚于accepted head
E01_STAGE_PLAN                固定 `plan/E01_10_TWO_ARM_INTAKE_BLINDING.md`
E01_EXECUTOR_AGENT_ID         当前P10 executor真实Agent ID
E01_PREV_ACCEPTANCE           主控已验收 P09 acceptance 的精确路径
E01_PREV_ACCEPTANCE_SHA256    上述 acceptance 的主控重算 SHA-256
E01_PREV_RECEIPT              同一 P09 attempt receipt 的精确路径
E01_PREV_RECEIPT_SHA256       上述 receipt 的主控重算 SHA-256
E01_PREV_HANDOFF              同一 P09 attempt handoff 的精确路径
E01_PREV_HANDOFF_SHA256       上述 handoff 的主控重算 SHA-256
E01_PREV_ATTEMPT_ID           精确 `attempt-NNN`
```

执行者运行：

```bash
set -euo pipefail
: "${E01_REPO_ROOT:?missing E01_REPO_ROOT}"
: "${E01_BATCH_ID:?missing E01_BATCH_ID}"
: "${E01_STAGE_ID:?missing E01_STAGE_ID}"
: "${E01_ATTEMPT_ID:?missing E01_ATTEMPT_ID}"
: "${E01_ATTEMPT_MODE:?missing E01_ATTEMPT_MODE}"
: "${E01_DISPATCH_GENERATION:?missing E01_DISPATCH_GENERATION}"
: "${E01_CONTROLLER_DISPOSITION:?missing E01_CONTROLLER_DISPOSITION}"
: "${E01_CONTROLLER_DISPOSITION_SHA256:?missing E01_CONTROLLER_DISPOSITION_SHA256}"
: "${E01_ACCEPTED_HEAD:?missing E01_ACCEPTED_HEAD}"
: "${E01_BASE_SHA:?missing E01_BASE_SHA}"
: "${E01_STAGE_PLAN:?missing E01_STAGE_PLAN}"
: "${E01_EXECUTOR_AGENT_ID:?missing E01_EXECUTOR_AGENT_ID}"
: "${E01_PREV_ACCEPTANCE:?missing E01_PREV_ACCEPTANCE}"
: "${E01_PREV_ACCEPTANCE_SHA256:?missing E01_PREV_ACCEPTANCE_SHA256}"
: "${E01_PREV_RECEIPT:?missing E01_PREV_RECEIPT}"
: "${E01_PREV_RECEIPT_SHA256:?missing E01_PREV_RECEIPT_SHA256}"
: "${E01_PREV_HANDOFF:?missing E01_PREV_HANDOFF}"
: "${E01_PREV_HANDOFF_SHA256:?missing E01_PREV_HANDOFF_SHA256}"
: "${E01_PREV_ATTEMPT_ID:?missing E01_PREV_ATTEMPT_ID}"
case "$E01_BATCH_ID" in e01-?*) ;; *) exit 64;; esac
case "$E01_BATCH_ID" in *[!A-Za-z0-9._-]*|*..*) exit 64;; esac
case "$E01_ATTEMPT_ID" in attempt-[0-9][0-9][0-9]) ;; *) exit 64;; esac
case "$E01_DISPATCH_GENERATION" in [0-9][0-9][0-9][0-9][0-9][0-9]) ;; *) exit 64;; esac
case "$E01_PREV_ATTEMPT_ID" in attempt-[0-9][0-9][0-9]) ;; *) exit 64;; esac
test "$E01_STAGE_ID" = "P10"
test "$E01_STAGE_PLAN" = "plan/E01_10_TWO_ARM_INTAKE_BLINDING.md"
E01_STAGE_DIR=".runtime/e01/$E01_BATCH_ID/control/stages/$E01_STAGE_ID/$E01_ATTEMPT_ID"
cd "$E01_REPO_ROOT"
test "$(git rev-parse --show-toplevel)" = "$E01_REPO_ROOT"
git cat-file -e "${E01_ACCEPTED_HEAD}^{commit}"
git cat-file -e "${E01_BASE_SHA}^{commit}"
test "$(git rev-parse HEAD)" = "$E01_BASE_SHA"
git merge-base --is-ancestor "$E01_ACCEPTED_HEAD" "$E01_BASE_SHA"

# attempt 前唯一 predecessor preflight；失败时直接停止且不创建 P10 receipt。
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-accepted-predecessor \
  --acceptance "$E01_PREV_ACCEPTANCE" --acceptance-sha256 "$E01_PREV_ACCEPTANCE_SHA256" \
  --receipt "$E01_PREV_RECEIPT" --receipt-sha256 "$E01_PREV_RECEIPT_SHA256" \
  --handoff "$E01_PREV_HANDOFF" --handoff-sha256 "$E01_PREV_HANDOFF_SHA256" \
  --attempt-id "$E01_PREV_ATTEMPT_ID" --expected-stage P09 \
  --batch-id "$E01_BATCH_ID" --accepted-head "$E01_ACCEPTED_HEAD" --strict
test "$(uv run --frozen --no-sync --project evaluation/e01 e01-eval control accepted-head --acceptance "$E01_PREV_ACCEPTANCE")" = "$E01_ACCEPTED_HEAD"

uv run --frozen --no-sync --project evaluation/e01 e01-eval control init-stage-attempt \
  --batch-id "$E01_BATCH_ID" --stage "$E01_STAGE_ID" --attempt-id "$E01_ATTEMPT_ID" \
  --mode "$E01_ATTEMPT_MODE" --dispatch-generation "$E01_DISPATCH_GENERATION" \
  --accepted-head "$E01_ACCEPTED_HEAD" --working-base "$E01_BASE_SHA" \
  --controller-disposition "$E01_CONTROLLER_DISPOSITION" \
  --controller-disposition-sha256 "$E01_CONTROLLER_DISPOSITION_SHA256" \
  --plan "$E01_STAGE_PLAN" \
  --out "$E01_STAGE_DIR/attempt_identity.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-stage-journal \
  --attempt-identity "$E01_STAGE_DIR/attempt_identity.json" --strict --rehash-all
test "$(jq -er '.batch_id' evaluation/e01/frozen/audit/batch_identity.lock.json)" = "$E01_BATCH_ID"
E01_P10_DIR="$E01_STAGE_DIR"
E01_P09_RECEIPT="$E01_PREV_RECEIPT"
E01_P09_HANDOFF="$E01_PREV_HANDOFF"
E01_P10_RECEIPT="$E01_P10_DIR/receipt.json"
E01_P10_HANDOFF="$E01_P10_DIR/handoff_manifest.json"
E01_ARTIFACT_INDEX="$E01_STAGE_DIR/artifact_index.json"
E01_RECEIPT_INPUT="$E01_STAGE_DIR/receipt_write_input.json"
E01_PRIOR_RECEIPT_INDEX="$E01_STAGE_DIR/prior_accepted_receipts.json"
E01_LAUNCH_ACCOUNTING="evaluation/e01/reports/$E01_BATCH_ID/launch_accounting.lock.json"
E01_TRANSLATION_SUMMARY="evaluation/e01/reports/$E01_BATCH_ID/translation_run_summary.json"
test -f "$E01_P09_RECEIPT"
test -f "$E01_P09_HANDOFF"
```

acceptance/receipt/handoff路径、SHA与attempt ID必须绑定同一P09 attempt。predecessor preflight在identity前失败时直接停止，由主控报告`PAUSED_PROTOCOL`，不得写伪receipt。`NEW`要求accepted=base=current；`NEW_AFTER_DISPOSITION`要求base=current=关闭P10 receipt HEAD而accepted保持P09锚点；`RESUME_OPEN`要求同一未关闭attempt下一generation、base=current并由journal绑定origin descendant。所有值只接受主控显式派发；不得从锁文件反推batch，不得扫描attempt目录、最大编号、mtime或latest。

### 2.2 精确依赖锁

```text
evaluation/e01/contracts/status_contract.v1.json
evaluation/e01/contracts/metric_registry.v1.json
evaluation/e01/contracts/aggregation_contract.v1.json
evaluation/e01/contracts/pdf_metric_contract.v1.json
evaluation/e01/contracts/pdf_intake.v1.json
evaluation/e01/contracts/continuity_term_contract.v1.json
evaluation/e01/contracts/proxy_review_contract.v1.json
evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json
evaluation/e01/schemas/artifact_index.schema.json
evaluation/e01/schemas/review_packet.schema.json
evaluation/e01/schemas/custom_gpt4o_seam_mqm_request_item.v1.schema.json
evaluation/e01/schemas/mqm_auto_anonymous_manifest.v1.schema.json
evaluation/e01/provenance/pdf_dependencies.lock.json
evaluation/e01/frozen/audit/source_manifest.lock.json
evaluation/e01/frozen/audit/historical_artifacts.lock.json
evaluation/e01/frozen/audit/upstream_capabilities.lock.json
evaluation/e01/frozen/source/evaluation_freeze.lock.json
evaluation/e01/frozen/source/document_universe.lock.json
evaluation/e01/frozen/source/page_universe.lock.json
evaluation/e01/frozen/source/source_paragraph_universe.lock.jsonl
evaluation/e01/frozen/source/page_boundary_universe.lock.json
evaluation/e01/frozen/source/scoped_column_truth_universe.lock.json
evaluation/e01/frozen/source/column_transition_universe.lock.json
evaluation/e01/frozen/source/positive_seam_universe.lock.jsonl
evaluation/e01/frozen/source/term_decision_universe.lock.json
evaluation/e01/frozen/source/term_occurrence_universe.lock.jsonl
evaluation/e01/frozen/source/page_kind_universe.lock.json
evaluation/e01/frozen/source/drop_cap_keep_universe.lock.json
evaluation/e01/frozen/source/fixed_asset_universe.lock.jsonl
evaluation/e01/frozen/source/page_furniture_universe.lock.jsonl
evaluation/e01/frozen/source/primary_grid_universe.lock.jsonl
evaluation/e01/frozen/source/reading_order_universe.lock.jsonl
evaluation/e01/frozen/source/formula_placeholder_universe.lock.jsonl
evaluation/e01/frozen/source/search_query_universe.lock.jsonl
evaluation/e01/frozen/source/pure_image_page_universe.lock.json
evaluation/e01/frozen/source/official_editorial_sites.lock.json
evaluation/e01/frozen/source/historical_operand_refs.lock.json
evaluation/e01/frozen/source/glossary_universe.lock.json
evaluation/e01/frozen/run/run_manifest.lock.json
evaluation/e01/reports/$E01_BATCH_ID/launch_accounting.lock.json
```

### 2.3 开始前重哈希与运行证据复核

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "$E01_P09_RECEIPT" --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "$E01_P09_RECEIPT" --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt-chain --tip-acceptance "$E01_PREV_ACCEPTANCE" --tip-acceptance-sha256 "$E01_PREV_ACCEPTANCE_SHA256" --from P01 --through P09 --rehash-all --out "$E01_PRIOR_RECEIPT_INDEX"
test -f "$E01_PRIOR_RECEIPT_INDEX"
E01_P03_RECEIPT="$(jq -er '.[] | select(.stage_id == "P03") | .receipt_path' "$E01_PRIOR_RECEIPT_INDEX")"
E01_P04_RECEIPT="$(jq -er '.[] | select(.stage_id == "P04") | .receipt_path' "$E01_PRIOR_RECEIPT_INDEX")"
E01_P06_RECEIPT="$(jq -er '.[] | select(.stage_id == "P06") | .receipt_path' "$E01_PRIOR_RECEIPT_INDEX")"
test -f "$E01_P03_RECEIPT" && test -f "$E01_P04_RECEIPT" && test -f "$E01_P06_RECEIPT"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "$E01_P03_RECEIPT" --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "$E01_P03_RECEIPT" --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "$E01_P04_RECEIPT" --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "$E01_P04_RECEIPT" --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "$E01_P06_RECEIPT" --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "$E01_P06_RECEIPT" --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval contracts verify-evaluator-bundle --bundle evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json --rehash-all --expected-handlers 81
uv run --frozen --no-sync --project evaluation/e01 e01-eval source-freeze verify --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" --deny-target-access --rehash-all --strict
PYTHONDONTWRITEBYTECODE=1 python -B evaluation/e01/bootstrap/verify_p01.py --repo-root "$E01_REPO_ROOT" --strict --rehash-all
uv run --frozen --no-sync --project evaluation/e01 e01-eval translate verify-batch --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" --expected-samples 12 --max-spawns-per-sample 1
test -f "$E01_LAUNCH_ACCOUNTING" && test -f "$E01_TRANSLATION_SUMMARY"
jq -e '
  .schema_version == "e01.launch_accounting.v1" and
  .attempt_complete == true and .protocol_valid == true and
  (.rows | length == 12) and
  ([.rows[].sample_id] | unique | length == 12) and
  ([.rows[].process_spawn_count] | all(. == 1)) and
  ([.rows[].terminal_state] | all(. == "SUCCEEDED" or . == "TERMINAL_FAILED" or . == "BLOCKED_EXTERNAL")) and
  ([.rows[] | select(.start_ambiguous == true or .active == true or .unattempted == true)] | length == 0)
' "$E01_LAUNCH_ACCOUNTING" >/dev/null
```

先以P02 journal写`PREDECESSOR_VERIFIED`并绑定P09三件套与prior-chain hash；intake/extract/map/blind里程碑、HEAD前进和terminal preparation也必须走同一append-only journal。P09 handoff必须精确列出`$E01_LAUNCH_ACCOUNTING`和`$E01_TRANSLATION_SUMMARY`的path/hash且重哈希匹配；receipt只提供共同invariants，P10不从receipt读取逐行launch facts。attempt建立后的任何predecessor artifact、保护输入、run-owner或launch accounting漂移按第12节关闭为`ABORTED_PROTOCOL`，不能让executor直接写PAUSED或向用户报告。

人工标注的原始 authority 是仓库根目录 `reviews/` 与 `corpus/`，不是压缩包；P10 不重新解释这些原始文件，只消费 P07 冻结 source locks，并由 `source-freeze verify` 重哈希其 authority chain。

## 3. 两个 arm 的固定定义

| P02 `arm_id` | 描述性 `arm_label` | 根路径 | 准确语义 |
| --- | --- | --- | --- |
| `historical` | `upstream_historical_run` | `examples/ci/output_baseline` | 用户先前运行的纯上游输出；配置和 sidecar 只按留存证据陈述 |
| `new` | `upstream_gpt4o_human_glossary_once` | `examples/ci/output_gpt4o_terms_once_v1` | 未修改上游代码、GPT-4o、8 文档传人工 glossary、4 文档不传、auto glossary off 的一次配置运行 |

不得把新臂叫“默认 upstream”，不得把任何一臂叫 article-level、Repair 或 HITL treatment。两臂配置是否足够可比只由本阶段的证据门禁判断。

## 4. Artifact intake：每种产物独立记账

每个 `sample_id × arm_id` 固定生成一行 artifact record。不能用一个混合状态同时表达 PDF 和 sidecar。必须分别保存：

```text
launch_terminal_state (new arm only):
  SUCCEEDED | TERMINAL_FAILED | BLOCKED_EXTERNAL

pdf_state:
  PRESENT_VALID | MISSING | AMBIGUOUS | PRESENT_INVALID

tracking_state:
  PRESENT_SUPPORTED | PRESENT_SCHEMA_UNSUPPORTED | ABSENT | NOT_EXPECTED_CAPABILITY_ABSENT | AMBIGUOUS

working_state:
  PRESENT | ABSENT | AMBIGUOUS

log_state:
  PRESENT | ABSENT | AMBIGUOUS

usage_evidence:
  PRESENT | ABSENT | NOT_EXPOSED_BY_UPSTREAM | AMBIGUOUS
```

每种状态都有独立 path list、SHA-256、size、schema/version、producer/batch binding、required-by-capability boolean 和 reason code。规则：

- 历史 12 份 PDF 依 P01 hard gate 必须各自唯一且 `PRESENT_VALID`；漂移为 `BLOCKED_AUTHORITY`；
- 新臂 12 行必须分别从 P09 launch-accounting 读取且各自恰有一个 `SUCCEEDED|TERMINAL_FAILED|BLOCKED_EXTERNAL`；这三个 terminal bucket 各自计数并守恒为12，不能合并成 success/failure boolean；
- 新臂 `TERMINAL_FAILED|BLOCKED_EXTERNAL` 若无有效产物，对应 `pdf_state=MISSING`，不能用历史 PDF代填；即使 `SUCCEEDED` 也必须重新做 PDF intake，不能直接信 launch label；
- optional sidecar 的 `ABSENT` 不自动改变 `pdf_state`；
- P08 spec为`SUPPORTED_REQUIRED`而新臂sidecar缺失时写`tracking_state=ABSENT`与`REQUIRED_EVIDENCE_MISSING`；PDF state独立，不因sidecar缺失伪装成PDF invalid；
- P08 spec为`UNSUPPORTED_CAPABILITY_ABSENT`且sidecar确实不存在时写`tracking_state=NOT_EXPECTED_CAPABILITY_ABSENT`；只有`seam.upstream_capture_confusion`可据此为`UNSUPPORTED/CAPABILITY_ABSENT`，其他handler仍按各自predicate处理。若反而出现可解析tracking，视为P01/P08 capability evidence conflict并阻塞，不能静默改写capability；
- tracking schema unsupported 不等于 PDF invalid；
- 不使用“第一个 glob 命中”；多个候选固定为 `AMBIGUOUS`；
- tracking 中不存在的 source/final/prompt/raw 字段为 explicit unknown，不能推断。

## 5. 抽取与 source-target mapping

1. 对所有 valid PDF 运行 P03 统一抽取，锁定 page、text span、glyph、image、bbox、raster 与 hash；
2. 对所有存在的 tracking 运行 P04 versioned read-only adapter；
3. mapping 优先级固定为：原生稳定 identity → tracking text 与局部 PDF span 唯一匹配 → source/target paragraph candidate → P14 proxy；
4. 全 PDF 全局搜索不能替代 occurrence region mapping；重复文本、hyphenation、ligature、多 text layer 均保留候选；
5. P10 只冻结 candidate、confidence 与证据，不做术语合规、LTCR、MQM 或视觉评分。

## 6. 在评分前锁定全部 item universe

从 P07 source lock 读取动态计数并乘两臂。`item_universes.lock.json` 必须恰好包含：

| canonical universe name | 精确分母 |
| --- | ---: |
| `document_arm` | `12 × 2 = 24` |
| `page_arm` | `85 × 2 = 170` |
| `positive_seam_arm` | `25 × 2 = 50` |
| `cross_arm_pairs` | `25`，每个arm-neutral key恰有`historical`与`new`两个operand |
| `page_boundary_arm` | `73 × 2 = 146` |
| `column_transition_arm` | `C_full × 2`，`C_full` 取 P07 完整栏转移全集 |
| `scoped_column_truth_arm` | `24 × 2 = 48`，只作 subset tag，不能替代完整栏全集 |
| `glossary_decision_arm` | `107 × 2 = 214`，107 条规定术语 row 全部保留，即使 zero-occurrence/nested/out-of-scope |
| `term_occurrence_arm` | `N_occ × 2`，`N_occ` 取 P07 eligible source occurrence 全集 |
| `page_kind_arm` | `53 × 2 = 106` |
| `drop_cap_keep_arm` | `4 × 2 = 8` |
| `fixed_asset_arm` | `A_fixed × 2` |
| `page_furniture_arm` | `F_furniture × 2` |
| `primary_grid_arm` | `G_grid × 2` |
| `reading_order_arm` | `R_order × 2` |
| `formula_placeholder_arm` | `Q_formula × 2` |
| `search_query_arm` | `S_query × 2` |
| `pure_image_page_arm` | `I_pure × 2` |
| `source_paragraph_arm` | `P_source × 2` |
| `official_editorial_site_arm` | `O_official × 2`，`O_official` 取 P07 source-source official site lock |
| `automated_mqm_anonymous` | `25 × 2 = 50`，与 `positive_seam_arm` 一一双射但使用独立匿名 ID/packet |

`C_full/N_occ/A_fixed/F_furniture/G_grid/R_order/Q_formula/S_query/I_pure/P_source/O_official` 必须来自 `evaluation_freeze.lock.json` 引用的具体 lock 与 hash；不能从 target 反推，也不能在 P10 重定义。每个 universe row 保存 `source_item_id`、`arm_id`、direction、sample/page、subtype、source-lock reference 和预期 downstream owner；`automated_mqm_anonymous` 的公开 row 例外只保存匿名 ID 与 packet commitment，真实字段只在 sealed map。`cross_arm_pairs`只由P10定义一次并由P16产出terminal；blind alias不能另建operand identity。

每个固定 item 都必须生成，但 item outcome 只能按 P02 封闭枚举：

- 某个 `sample_id × arm_id` 的整个 target PDF artifact 不存在或未通过 identity/openability intake 时标 `ARM_UNAVAILABLE`，其依赖该 artifact 的 metric row 后续为 `NOT_EVALUABLE/ARM_OUTPUT_UNAVAILABLE`；不能给其中每个 expected item伪造“缺失”实例；
- valid arm artifact 存在且该页本身缺失时标 `PAGE_MISSING`；
- valid arm artifact和目标页都存在，且 source lock 证明某 expected unit 应出现、但在固定 mapping/extraction 中确实不存在时，才标 `EXPECTED_TARGET_ITEM_MISSING`；
- mapping 多候选或证据不足用对应 `UNRESOLVED/NOT_ASSESSABLE`，不能改写成 missing；
- `OUTPUT_MISSING` 不是合法 item outcome，任何阶段不得写入。

页/单元缺失、mapping unresolved、sidecar absent 的固定 item仍在 universe 中各记账一次。禁止删除失败文档、unknown、负例或视觉效果差的页面。

## 7. 盲化

P06 冻结 blinder 生成：

```text
.runtime/e01/$E01_BATCH_ID/blind/sealed_blind_map.json
.runtime/e01/$E01_BATCH_ID/blind/sealed_automated_mqm_map.json
.runtime/e01/$E01_BATCH_ID/packets/base/**
evaluation/e01/frozen/target/automated_mqm_anonymous_universe.lock.json
```

sealed map 保存匿名 document/page/item、真实 arm 和 X/Y position；X/Y按 P07 seed 反向平衡。主控只验 hash，不读取 map。公开 packet base 必须移除路径、真实文件名、arm、历史/新标签、model、glossary状态、tracking provenance 与任何自动评价结果；raster 移除 metadata并匿名命名。

25个正接缝的canonical identity必须严格使用P02公式：

```text
arm_neutral_seam_pair_key = lowercase_hex(
  SHA256(LP("e01-arm-neutral-seam-pair-v1", canonical_source_seam_id))
)
arm_seam_operand_key = lowercase_hex(
  SHA256(LP("e01-arm-seam-operand-v1", arm_neutral_seam_pair_key, operand_arm_id))
)
```

neutral key输入严禁包含arm、输出文件名、匿名packet ID或target text。P10冻结一个TARGET_SENSITIVE的`cross_arm_pairs.lock.json`，root keys恰为`schema_version,batch_id,formula_ref,source_positive_seam_universe_path,source_positive_seam_universe_sha256,row_count,rows,body_sha256`；`schema_version=e01.cross_arm_pairs.v1`、`formula_ref`绑定P02合同hash、`row_count=25`。每行keys恰为`arm_neutral_seam_pair_key,canonical_source_seam_id,members`，`members`固定按arm ID字节序含两项且每项只有`operand_arm_id,arm_seam_operand_key`；arm集合恰为`historical,new`，50个operand key无重复、无缺臂。`body_sha256`是移除自身后的JCS hash。该lock是canonical operand mapping，不是blind view；主控只验hash，P11/P12/P13 judge/P14 reviewer及任何公开packet都不得读取。

`sealed_blind_map.json`与`sealed_automated_mqm_map.json`必须使用两个不相交匿名ID namespace和各自独立commitment；blind token只是对应canonical operand的view alias，不能作为join key或新operand key。`intake blind`必须一次原子地物化两个view map、两个commitment、TARGET_SENSITIVE cross-arm map、public automated universe和packet base；不允许分步重抽seed或覆盖。任一公开manifest、packet、crop文件名/metadata、dispatch plan、judge request均不得含neutral key、arm operand key、真实arm或跨view crosswalk。

两份view map各自密封行绑定canonical operand key，但在该consumer结果全部terminal seal前不可读取。P13/P14各自finalizer只在本阶段结果全seal后读取自己对应view map与`cross_arm_pairs.lock.json`，输出`arm_neutral_seam_pair_key + arm_seam_operand_key + operand_arm_id`；P16只按neutral key配对并验证每key恰有historical/new。禁止用两个匿名namespace互相匹配、用target相似度猜臂或沿用旧的arm-specific join key。

automated MQM 使用独立 50 项 blind universe。`sealed_automated_mqm_map.json` 保存 `anonymous_mqm_id -> positive_seam_arm item` 的唯一双射、真实 arm/document/seam identity 和 commitment；公开 `automated_mqm_anonymous_universe.lock.json` 只含 50 个随机匿名 ID、ordered packet slot和 map commitment，不含任何真实 arm/doc/item。P12 只能通过冻结的受控 builder 消费 sealed map，按这些 ID 物化 `.runtime/e01/{batch}/candidates/mqm_auto/anonymous_request_items.lock.jsonl` 和同目录 `manifest.lock.json`。manifest 严格满足 `mqm_auto_anonymous_manifest.v1.schema.json`、`additionalProperties=false`，且只有 `schema_version,batch_id,producer_command_id,items_path,items_sha256,row_count,public_anonymous_universe_path,public_anonymous_universe_sha256,public_universe_commitment_sha256,continuity_term_contract_sha256,request_item_schema_sha256,manifest_schema_sha256,eligible_count,fixed_non_submission_count,ordered_anonymous_packet_ids_sha256,eligibility_partition_sha256,one_to_one_accounting_sha256,manifest_body_sha256`。其中 `schema_version=mqm_auto_anonymous_manifest.v1`、`producer_command_id=measure.seams.v1`、`row_count=50`、`eligible_count+fixed_non_submission_count=50`，并按 P05 冻结 JCS/hash 合同绑定 items/schema/universe/commitment；不含真实 arm/doc/item。

`anonymous_request_items.lock.jsonl` 每行严格满足该 schema 的 oneOf 且 `additionalProperties=false`：eligible 行只能有 `schema_version,anonymous_packet_id,eligibility=ELIGIBLE,item_outcome=SCORED,source_language,target_language,complete_source_unit,source_left_context,source_right_context,target_window,source_character_offsets,target_character_offsets,deterministic_completeness_status,source_packet_sha256,target_packet_sha256`；fixed non-submission 行只能有 `schema_version,anonymous_packet_id,eligibility=NOT_SUBMITTED_FIXED_REASON,item_outcome,not_submitted_reason,source_packet_sha256,target_packet_sha256`，且 `item_outcome==not_submitted_reason`。fixed reason 封闭为 `SOURCE_POINT_UNRESOLVED|ARM_UNAVAILABLE|PAGE_MISSING|EXPECTED_TARGET_ITEM_MISSING|MAPPING_UNRESOLVED|MULTIPLE_PLAUSIBLE|EXTRACTION_FAILED|NOT_ASSESSABLE`。不得额外塞入 rubric/prompt/arm/path 字段；prompt/rubric 只由 P05/P13 冻结 request contract 以 hash 绑定，不是 row 字段。P13 的 request builder/自动 judge只能读该 anonymous items/manifest，不能读任一 sealed map、真实路径或 proxy map。

P13 必须先为 50/50 anonymous request 各写 immutable terminal response lock，随后才允许受控 finalize 命令读取 map：

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval mqm-auto finalize \
  --batch-id "$E01_BATCH_ID" \
  --items ".runtime/e01/$E01_BATCH_ID/candidates/mqm_auto/anonymous_request_items.lock.jsonl" \
  --budget-lock ".runtime/e01/$E01_BATCH_ID/mqm-auto/evaluation_budget.lock.json" \
  --unblind-map ".runtime/e01/$E01_BATCH_ID/blind/sealed_automated_mqm_map.json" \
  --require-all-anonymous-locked
```

每个 anonymous slot 都必须有一个 terminal response lock；若对应 arm/page/operand unavailable，该 lock 明确写 input-unavailable且不发模型请求，不能删除 slot。finalize 在所有 judge/request subprocess 已结束后才把已锁分数映回 arm/item；缺少任一 anonymous terminal lock 时拒绝解盲。P16 只消费 P13 已 finalize 的 ledger，不负责也不得首次解开 automated MQM map。

P14 A/B 结果锁定前不得解盲。P10 仅构造 base packet；alignment 与 compliance 的派生 packet由 P12 先锁定 deterministic alignment 后生成。

## 8. Comparability 证据门禁

逐 sample 比较：source SHA/page/direction、产品 commit和依赖、provider/model证据、prompt/temperature/layout flags、cache、auto-glossary与其他配置。只有所有非 intervention 字段都已知且相同、唯一已知差异是人工 glossary时，才允许 P16生成描述性 paired delta。

任一字段 unknown 或存在额外差异，P10只在 `comparability.lock.json` 写 provisional evidence verdict：

```text
execution_status=NOT_EVALUABLE
reason_code=NONCOMPARABLE_ARMS
measurement_method=DETERMINISTIC
claim_scope=NONE
```

即使配置可比，每臂只有一次运行，也不得做显著性或因果声明。P10不写任何 terminal metric row；`diagnostic.upstream_configuration_comparability` 的 execution stage是 P16。

P10 evidence row使用独立 comparability schema，不占用 metric logical key。P16生成 terminal row时才使用 `metric_id=diagnostic.upstream_configuration_comparability`、`arm_id=cross_arm`、`subtype_id=all`及 registry允许的 document/direction/overall strata，并绑定本 batch唯一 P06 bundle hash。P10不得预占、重复或动态扩展这些键。

## 9. 工具与 fork 策略

- PDF第三方依赖object：`tool_strategy=PINNED_DEPENDENCY`，P10 `stage_action=CALL_UNCHANGED`；P03 extractor/raster/structure object保持`NEW_IMPLEMENTATION`，P10 `stage_action=EXECUTE_FROZEN_IMPLEMENTATION`，不fork；
- upstream tracking producer object：`READ_ONLY_REFERENCE`、P10 `CONSUME_READ_ONLY`；P04 adapter/mapping object保持`NEW_IMPLEMENTATION`、P10 `EXECUTE_FROZEN_IMPLEMENTATION`，不补producer trace；
- P06 blinder/packet sanitizer object保持`NEW_IMPLEMENTATION`，P10 `EXECUTE_FROZEN_IMPLEMENTATION`，不改prompt/schema；
- P08 launcher acceptance与P09 sealed`launch_accounting.lock.json` object：`READ_ONLY_REFERENCE`、P10 `CONSUME_READ_ONLY`；逐行launch facts只从handoff artifact读取，不从receipt扩展；
- BabelDOC产品object：`REUSE_UNCHANGED`、P10 `stage_action=VALIDATE_FROZEN_IMPLEMENTATION`；两臂输出object：`READ_ONLY_REFERENCE`、P10 `CONSUME_READ_ONLY`；
- `tools/eval_report.py`：`DO_NOT_FORK`，本阶段不调用；
- 不写新脚本、不改 evaluator、不创建 reviewer、不调用模型。

每个action都写入P02 stage-action evidence并引用immutable object ID；不得把`EXECUTE_FROZEN_IMPLEMENTATION`误写为新的`REUSE_UNCHANGED` strategy。

## 10. 执行命令

以下命令必须与 P03/P04/P06 handoff 中冻结的 CLI/hash 一致：

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval intake arms --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval intake extract --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID"
uv run --frozen --no-sync --project evaluation/e01 e01-eval intake map --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID"
uv run --frozen --no-sync --project evaluation/e01 e01-eval intake freeze-universes --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID"
uv run --frozen --no-sync --project evaluation/e01 e01-eval intake blind --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" --freeze-proxy-map --freeze-automated-mqm-map --freeze-cross-arm-pairs
uv run --frozen --no-sync --project evaluation/e01 e01-eval intake verify --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" --require-all-universes --strict
```

本阶段不得运行任何未在P03/P04/P06验收handoff中登记的动态命令；缺命令或冻结命令不符时，executor必须按第12节写`ABORTED_PROTOCOL`关闭receipt、`next_stage_suggested=null`并停止。executor不得写`PAUSED_*`或向用户报告控制结论；主控映射并报告。P10不能补代码或覆盖同batch已验收owner stage，只有用户授权全新batch后主控才可派发修复。

## 11. 输出与完整 verifier

```text
evaluation/e01/frozen/target/artifact_index.lock.json
evaluation/e01/frozen/target/item_universes.lock.json
evaluation/e01/frozen/target/comparability.lock.json
evaluation/e01/frozen/target/automated_mqm_anonymous_universe.lock.json
evaluation/e01/frozen/target/cross_arm_pairs.lock.json
.runtime/e01/$E01_BATCH_ID/intake/pdf_elements/**
.runtime/e01/$E01_BATCH_ID/intake/tracking/**
.runtime/e01/$E01_BATCH_ID/intake/mapping_candidates/**
.runtime/e01/$E01_BATCH_ID/intake/rasters/**
.runtime/e01/$E01_BATCH_ID/blind/sealed_blind_map.json
.runtime/e01/$E01_BATCH_ID/blind/sealed_automated_mqm_map.json
.runtime/e01/$E01_BATCH_ID/packets/base/**
evaluation/e01/reports/$E01_BATCH_ID/intake_summary.json
$E01_P10_RECEIPT
$E01_P10_HANDOFF
$E01_ARTIFACT_INDEX
$E01_RECEIPT_INPUT
$E01_PRIOR_RECEIPT_INDEX
```

`intake verify --require-all-universes` 必须逐一验证：

- `document_arm=24`、`page_arm=170`、`positive_seam_arm=50`、`page_boundary_arm=146`、`glossary_decision_arm=214`、`page_kind_arm=106`、`drop_cap_keep_arm=8`；
- `2×C_full` 与 scoped 48 的集合关系；
- `2×N_occ` 且每个 occurrence 恰好映射两个 arm item；
- `2×A_fixed/F_furniture/G_grid/R_order/Q_formula/S_query/I_pure/P_source/O_official`，逐一绑定 P07 对应 source lock/hash；
- `automated_mqm_anonymous=50`，与50个 positive seam arm items唯一双射、公开ID无arm/doc/item泄漏、sealed automated map commitment匹配；
- `cross_arm_pairs=25`，每个neutral key严格按P02公式从source seam生成，恰含historical/new两个不同arm operand key；公开packet/manifest/dispatch中neutral/operand key和跨view crosswalk出现次数均为0；
- 冻结给 P12 的 anonymous request-item 合同恰好允许上述 eligible/fixed 两支字段，fixed reason 全部属于封闭枚举，公开 manifest 只绑定 50 IDs/packet hashes、items/schema/universe/commitment hashes；
- P09 launch-accounting 的12个 new-arm rows各自且仅属于 `SUCCEEDED|TERMINAL_FAILED|BLOCKED_EXTERNAL` 一个 bucket，三类计数之和=12且每行spawn count=1；
- 每个固定 item 在合法 outcome 中恰好记账一次；`ARM_UNAVAILABLE`、`PAGE_MISSING`、`EXPECTED_TARGET_ITEM_MISSING` 条件互斥且证据满足，`OUTPUT_MISSING` 出现次数必须为0；
- 每个 sample/arm 的 PDF、tracking、working、log、usage evidence 状态各自恰好一个；
- blind packet-base public ID 集合等于 P06/P07 预授权的可进入代理评审全集，两个 sealed map hash存在且未被主控输出；P10 不依据 target 结果提前筛选“实际需要评审”的子集，P12 锁定 deterministic alignment 后才生成该精确候选子集和50项 automated MQM anonymous operand manifest。

## 12. 执行者封账、主控验收与停止

执行者先运行：

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval intake verify --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" --require-all-universes --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy verify-blind-base --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval contracts verify-evaluator-bundle --bundle evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json --rehash-all --expected-handlers 81
uv run --frozen --no-sync --project evaluation/e01 e01-eval source-freeze verify --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" --deny-target-access --rehash-all --strict
PYTHONDONTWRITEBYTECODE=1 python -B evaluation/e01/bootstrap/verify_p01.py --repo-root "$E01_REPO_ROOT" --strict --rehash-all
```

先以`eval(e01): freeze two-arm intake and blinded universes`提交允许的tracked locks/report；此后不得再改变tracked HEAD。commit必须用`HEAD_ADVANCED`绑定从`E01_ACCEPTED_HEAD`起的完整commit和changed-path digest；RESUME发现未封账commit用`RECOVERED_HEAD_ADVANCE`。逐arm artifact states、全部universe、comparability verdict、sealed map hash、零评分/零reviewer/零API证明只进入handoff artifacts/reports。

READY分支只用P02 producer物化`$E01_ARTIFACT_INDEX/$E01_RECEIPT_INPUT`，固定`executor_outcome=READY_FOR_VALIDATION --next-stage P11`。attempt建立后遇到authority漂移、权限、语义歧义或实现/命令/schema/protocol错误，分别使用`BLOCKED_AUTHORITY|BLOCKED_PERMISSION|BLOCKED_PLAN_AMBIGUITY|ABORTED_PROTOCOL`；禁止executor写PAUSED。blocked/aborted完整关闭分支固定：

下面五个`E01_*_UNCHANGED/RESPECTED`值必须由canonical test result投影为字面量`true|false`，不能硬编码成有利值。

```bash
E01_BLOCK_EVIDENCE="${E01_BLOCK_TEST_RESULT}"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-artifact-index \
  --attempt-identity "$E01_STAGE_DIR/attempt_identity.json" \
  --artifact-spec "block_evidence|${E01_BLOCK_EVIDENCE}|null|INTERNAL|application/json" \
  --out "$E01_ARTIFACT_INDEX"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control build-receipt-input \
  --attempt-identity "$E01_STAGE_DIR/attempt_identity.json" \
  --executor-agent-id "$E01_EXECUTOR_AGENT_ID" \
  --executor-outcome "$E01_EXECUTOR_OUTCOME" \
  --test-result "$E01_BLOCK_TEST_RESULT" \
  --invariant "plan_hashes_unchanged=${E01_PLAN_HASHES_UNCHANGED}" --invariant "branch_unchanged=${E01_BRANCH_UNCHANGED}" \
  --invariant "worktree_unchanged=${E01_WORKTREE_UNCHANGED}" --invariant "protected_hashes_unchanged=${E01_PROTECTED_HASHES_UNCHANGED}" \
  --invariant "stage_scope_respected=${E01_STAGE_SCOPE_RESPECTED}" --invariant next_stage_started=false \
  --output-artifact-id block_evidence --next-stage NONE \
  --block-code "$E01_BLOCK_CODE" --block-evidence-ref "$E01_BLOCK_EVIDENCE" \
  --out "$E01_RECEIPT_INPUT"
```

该evidence必须来自本attempt正式producer或`record-executor-test`，不得手写。可恢复turn中断保持attempt open并由主控派发同attempt下一`RESUME_OPEN` generation；predecessor preflight失败在attempt前停止，两者都不写receipt。READY或关闭分支都必须先以`TERMINAL_PREPARED`绑定artifact index、receipt input和prior index hash；`$E01_PRIOR_RECEIPT_INDEX`必须原样重哈希使用。然后统一执行：

```bash
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-handoff --stage "$E01_STAGE_ID" --batch-id "$E01_BATCH_ID" --attempt-id "$E01_ATTEMPT_ID" --artifact-index "$E01_ARTIFACT_INDEX" --out "$E01_STAGE_DIR/handoff_manifest.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-receipt --stage "$E01_STAGE_ID" --batch-id "$E01_BATCH_ID" --attempt-id "$E01_ATTEMPT_ID" --plan "$E01_STAGE_PLAN" --accepted-head "$E01_ACCEPTED_HEAD" --receipt-input "$E01_RECEIPT_INPUT" --handoff "$E01_STAGE_DIR/handoff_manifest.json" --prior-receipt-index "$E01_PRIOR_RECEIPT_INDEX" --out "$E01_STAGE_DIR/receipt.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "$E01_STAGE_DIR/receipt.json" --strict
uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "$E01_STAGE_DIR/receipt.json" --rehash-all
```

receipt精确写入`$E01_P10_RECEIPT`，handoff精确写入`$E01_P10_HANDOFF`。executor写完后立即停止，不得写PASS/PAUSED、向用户报告、读取sealed map或启动P11。只有READY receipt才进入下列主控只读验收；blocked/aborted receipt由主控映射暂停，不创建acceptance。主控随后运行：

```bash
E01_P10_ACCEPTED_HEAD_SHA="$(jq -er '.accepted_head_sha | select(test("^[0-9a-f]{40}$"))' "$E01_P10_RECEIPT")"
E01_P10_HEAD_SHA="$(jq -er '.head_sha | select(test("^[0-9a-f]{40}$"))' "$E01_P10_RECEIPT")"
test "$E01_P10_ACCEPTED_HEAD_SHA" = "$E01_ACCEPTED_HEAD"
E01_RECEIPT="$E01_P10_RECEIPT"
E01_HANDOFF="$E01_P10_HANDOFF"
E01_HEAD_SHA="$E01_P10_HEAD_SHA"
E01_VALIDATION_DIR=".runtime/e01/$E01_BATCH_ID/control/controller/validation/P10/$E01_ATTEMPT_ID"
: "${E01_ACCEPTANCE_OUTCOME:?controller must derive P10 acceptance outcome from sealed handoff artifacts}"
case "$E01_ACCEPTANCE_OUTCOME" in STAGE_ACCEPTED|STAGE_ACCEPTED_WITH_DATA_FAILURES) ;; *) exit 64;; esac

uv run --frozen --no-sync --project evaluation/e01 e01-eval control begin-controller-validation \
  --batch-id "$E01_BATCH_ID" --stage P10 --attempt-id "$E01_ATTEMPT_ID" \
  --receipt "$E01_RECEIPT" --handoff "$E01_HANDOFF" \
  --expected-head "$E01_HEAD_SHA" --plan "$E01_STAGE_PLAN" \
  --expect-command p10.verify_stage_journal \
  --expect-command p10.verify_receipt \
  --expect-command p10.verify_handoff \
  --expect-command p10.verify_git_scope \
  --expect-command p10.verify_intake \
  --expect-command p10.verify_blind_base \
  --expect-command p10.verify_contract_bundle \
  --expect-command p10.verify_source_freeze \
  --expect-command p10.verify_p01 \
  --out "$E01_VALIDATION_DIR/validation_intent.json"

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p10.verify_stage_journal \
  --argv-redacted-json "$(jq -cn --arg p "$E01_STAGE_DIR/attempt_identity.json" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-stage-journal","--attempt-identity",$p,"--strict","--rehash-all"]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p10.verify_stage_journal.json" \
  -- uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-stage-journal --attempt-identity "$E01_STAGE_DIR/attempt_identity.json" --strict --rehash-all

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p10.verify_receipt \
  --argv-redacted-json "$(jq -cn --arg p "$E01_RECEIPT" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-receipt","--receipt",$p,"--strict"]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p10.verify_receipt.json" \
  -- uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-receipt --receipt "$E01_RECEIPT" --strict

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p10.verify_handoff \
  --argv-redacted-json "$(jq -cn --arg p "$E01_RECEIPT" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-handoff","--receipt",$p,"--rehash-all"]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p10.verify_handoff.json" \
  -- uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-handoff --receipt "$E01_RECEIPT" --rehash-all

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p10.verify_git_scope \
  --argv-redacted-json "$(jq -cn --arg b "$E01_P10_ACCEPTED_HEAD_SHA" --arg h "$E01_P10_HEAD_SHA" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","control","verify-git-scope","--stage","P10","--accepted-head",$b,"--head",$h]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p10.verify_git_scope.json" \
  -- uv run --frozen --no-sync --project evaluation/e01 e01-eval control verify-git-scope --stage P10 --accepted-head "$E01_P10_ACCEPTED_HEAD_SHA" --head "$E01_P10_HEAD_SHA"

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p10.verify_intake \
  --argv-redacted-json "$(jq -cn --arg r "$E01_REPO_ROOT" --arg b "$E01_BATCH_ID" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","intake","verify","--repo-root",$r,"--batch-id",$b,"--require-all-universes","--strict"]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p10.verify_intake.json" \
  -- uv run --frozen --no-sync --project evaluation/e01 e01-eval intake verify --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" --require-all-universes --strict

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p10.verify_blind_base \
  --argv-redacted-json "$(jq -cn --arg r "$E01_REPO_ROOT" --arg b "$E01_BATCH_ID" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","proxy","verify-blind-base","--repo-root",$r,"--batch-id",$b,"--strict"]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p10.verify_blind_base.json" \
  -- uv run --frozen --no-sync --project evaluation/e01 e01-eval proxy verify-blind-base --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" --strict

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p10.verify_contract_bundle \
  --argv-redacted-json '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","contracts","verify-evaluator-bundle","--bundle","evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json","--rehash-all","--expected-handlers","81"]' \
  --out "$E01_VALIDATION_DIR/verifier_results/p10.verify_contract_bundle.json" \
  -- uv run --frozen --no-sync --project evaluation/e01 e01-eval contracts verify-evaluator-bundle --bundle evaluation/e01/frozen/contracts/evaluator_contract_bundle.lock.json --rehash-all --expected-handlers 81

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p10.verify_source_freeze \
  --argv-redacted-json "$(jq -cn --arg r "$E01_REPO_ROOT" --arg b "$E01_BATCH_ID" '["uv","run","--frozen","--no-sync","--project","evaluation/e01","e01-eval","source-freeze","verify","--repo-root",$r,"--batch-id",$b,"--deny-target-access","--rehash-all","--strict"]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p10.verify_source_freeze.json" \
  -- uv run --frozen --no-sync --project evaluation/e01 e01-eval source-freeze verify --repo-root "$E01_REPO_ROOT" --batch-id "$E01_BATCH_ID" --deny-target-access --rehash-all --strict

uv run --frozen --no-sync --project evaluation/e01 e01-eval control record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" --command-id p10.verify_p01 \
  --argv-redacted-json "$(jq -cn --arg r "$E01_REPO_ROOT" '["env","PYTHONDONTWRITEBYTECODE=1","python","-B","evaluation/e01/bootstrap/verify_p01.py","--repo-root",$r,"--strict","--rehash-all"]')" \
  --out "$E01_VALIDATION_DIR/verifier_results/p10.verify_p01.json" \
  -- env PYTHONDONTWRITEBYTECODE=1 python -B evaluation/e01/bootstrap/verify_p01.py --repo-root "$E01_REPO_ROOT" --strict --rehash-all

uv run --frozen --no-sync --project evaluation/e01 e01-eval control seal-controller-verifier-index \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" \
  --results-dir "$E01_VALIDATION_DIR/verifier_results" \
  --out "$E01_VALIDATION_DIR/verifier_index.lock.json"
uv run --frozen --no-sync --project evaluation/e01 e01-eval control write-controller-acceptance \
  --validation-intent "$E01_VALIDATION_DIR/validation_intent.json" \
  --verifier-index "$E01_VALIDATION_DIR/verifier_index.lock.json" \
  --acceptance-outcome "$E01_ACCEPTANCE_OUTCOME" \
  --out ".runtime/e01/$E01_BATCH_ID/control/controller/accepted/P10.json"
```

`E01_ACCEPTANCE_OUTCOME=STAGE_ACCEPTED` 仅用于全部 intake/盲化产物完整且无 data failure；存在 arm 级或 item 级数据失败但全集、协议、哈希和盲化仍完整时用 `STAGE_ACCEPTED_WITH_DATA_FAILURES`；protocol/runtime/authority failure 不得写 acceptance。九个实际 verifier 命令必须 frozen、no-sync、只读，除 canonical `validation/P10/$E01_ATTEMPT_ID` 与 `accepted/P10.json` 外不得产生 controller 文件。acceptance 写成后主控才可开启 P11；不得执行任何 P11 metric。
