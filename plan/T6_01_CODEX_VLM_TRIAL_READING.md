# T6-01: GPT-5.6 Sol sub-agent magazine trial-reading evaluation

## 1. Objective and scope

Add a blind multimodal trial-reading comparison for only the final project and
baseline PDFs in three independent groups:

| group | publications | pages | direction |
|---|---:|---:|---|
| T5 | 12 | 85 | zh-en 52 pages; en-zh 33 pages |
| NEA | 1 | 24 | en-zh |
| nuclear | 1 | 36 | zh-en |

The question is: when an ordinary target-language reader continuously samples
the finished translated publication, which version is clearer, more natural,
easier to understand, and easier to navigate? Existing MQM, terminology, LTCR,
layout geometry, and `page_visual` results are never shown to reviewers.

No `OPENAI_API_KEY`, OpenAI SDK, external judging API, symlink, extra branch, or
worktree is used. Review work is performed only by fresh Codex sub-agents with
`model=gpt-5.6-sol`, `reasoning_effort=high`, and `fork_turns=none`. The file
harness never launches a model and only prepares, validates, anonymizes, maps,
and aggregates files.

Only `evaluation/**` and this plan may change. `babeldoc/**`, input PDFs,
translation outputs, and existing evaluation results remain read-only.

## 2. Roles and separation

- `vtr_implementation` is the sole implementation/preparation role. It creates
  the harness, three independent prompts, schemas, frozen input record,
  anonymous renders/text layers, and task JSON. It never scores.
- `boundary_b01` through `boundary_b07` see only source images, source text,
  and explicitly non-authoritative machine hints. They label source page and
  adjacent-boundary structure and cannot see translated candidates.
- `reader_bXX_r1` and `reader_bXX_r2` independently read the same complete
  anonymous publications. R2 receives a complete A/B reversal of R1, while one
  candidate identity remains fixed throughout a publication. Readers cannot
  see source PDFs, mappings, manifests, metrics, or each other's results.
- `adjudicator_bXX` handles only material disputes and sees anonymous evidence,
  source-boundary labels, and both anonymous reasons. It cannot see real arms
  or other metrics.

The controller only launches these roles, validates files, maps anonymous
tokens, runs deterministic aggregation, writes the reports, and commits. It
does not inspect or score pages, rewrite reasons, infer winners from old
metrics, expose arm identity, or fabricate a missing result. Invalid output is
returned to the same role for correction.

## 3. Frozen inputs and stop gates

Preferred manifests:

- T5: `evaluation/runs/project_T5/input_manifest.json` and
  `evaluation/runs/project_T5/baseline_reference/input_manifest.json`.
- NEA: `evaluation/runs/project_NEA/project/input_manifest.json` and its
  `baseline_reference/input_manifest.json`.
- nuclear: local project/baseline manifests when present; otherwise read-only
  discovery through `evaluation/profiles/project_nuclear.py` and the two
  nuclear output roots, with hashes checked against the comparison report.

T5 must be exactly: `ABB-zh`, `AramcoWorld-en-v2`, `bull-zh`,
`CERNCourier-en`, `Courier-en`, `Courier-zh`, `FD-en-v2`, `fd-zh`,
`HuaweiTech-zh`, `ITU-zh`, `Vogue-en`, and `WIPO-zh`, totaling 85 pages in
each arm. NEA must be only `NEA_Arts-whole-en`, 24 pages. Nuclear must be only
`nuclear-fuel-cycle-bulletin-zh`, 36 pages.

Preparation stops before any reviewer launch if a PDF is missing/unreadable,
arm page counts differ, a frozen set or page count differs, target language is
ambiguous, rendering fails, or anonymous directories/mapping are incomplete.

## 4. Anonymous evidence

Render every final candidate page at a 3x matrix (about 216 dpi) into ordinary
PNG files beneath random-digest document and candidate directories. No path
component beneath `anonymous/` may contain `project`, `baseline`, `T5`, `NEA`,
`nuclear`, or `BabelDOC`. Do not use symlinks.

For every page, extract `page.get_text("blocks", sort=True)` and save the page
number, block bounding box, text, and normalized-text SHA-256. Images remain
the primary review evidence; text assists only with small type.

The only real mapping is
`.runtime/evaluation/trial_reading/<run_hash>/candidate_mapping.json`. It is
never placed in the anonymous task tree or sent to a reviewer.

## 5. Source-boundary labels

Each source page is one of `reading_content`,
`intentional_blank_or_nonreading`, or `unclear`. Each adjacent in-document
boundary is one of `same_article`, `new_article_or_section`,
`non_reading_or_blank`, or `unclear`.

Expected adjacent boundaries are T5 73, NEA 23, nuclear 35, total 131.
ArticleIR membership, page-kind values, and `boundary_kind=page` chain data are
marked `machine_hint`; actual source images control the judgment.
`reference_integrity=false` or a chain/article conflict never overrides the
visual judgment. An article ending partway through a page may still continue
as `same_article`. Insufficient evidence remains `unclear` and later continuity
is N/A.

## 6. Fixed batches and launch order

| batch | publications | pages |
|---|---|---:|
| B01 | ABB-zh; Courier-en | 17 |
| B02 | AramcoWorld-en-v2; Courier-zh | 17 |
| B03 | bull-zh; ITU-zh | 17 |
| B04 | CERNCourier-en; FD-en-v2; Vogue-en | 16 |
| B05 | fd-zh; HuaweiTech-zh; WIPO-zh | 18 |
| B06 | NEA_Arts-whole-en | 24 |
| B07 | nuclear-fuel-cycle-bulletin-zh | 36 |

Reset context between publications and forbid cross-publication content/style
comparison. Run at most six source-boundary agents concurrently (B01-B06),
then B07. Run at most three reader batches concurrently, with two independent
readers per batch. Run at most one adjudicator per batch and only if required.

The controller messages contain only the absolute prompt path, task path,
output instruction, inspection boundaries, and no-sub-agent instruction.

## 7. Page and continuity protocol

The scored page `p` has a `p-1, p, p+1` window when those pages exist, and the
reviewer may inspect other pages in the same anonymous publication.

Each candidate receives 1-5 scores for `legibility_comfort`,
`navigation_reading_order`, `local_language_readability`,
`editorial_integration`, and directly judged `overall_readability`:

- 5: effortless, highly finished, no material interference.
- 4: easy, with only minor local issues.
- 3: readable, but recurring visible obstacles.
- 2: difficult, with frequent or serious problems.
- 1: essentially unusable as a normal finished reading product.

Normal continuation must not reduce a page score: mid-sentence, paragraph,
quote, list, caption, argument, missing article conclusion, a natural next-page
continuation, and the middle of a long article are neutral. Only visible
repetition, missing continuation, an unjoinable next opening, grammar broken
after joining, abrupt topic/reference/terminology loss, or page order hiding
the continuation can lower continuity.

Continuity is recorded only on the later page's `inbound_boundary`, and only
for `same_article`, as two 1-5 scores plus a winner. Other source labels produce
null/N/A. Never double-penalize the earlier page ending.

`NOT_SCORABLE` is limited to corrupt images, a source intentional blank or
non-reading page where both candidates lack reading content, or insufficient
evidence. A candidate accidentally empty when source reading content exists is
still scored, normally with `missing_visible_content` evidence. Ties are valid,
and all judgments require concrete observable evidence.

## 8. Disputes and atomic result rules

Adjudicate if any of these occurs after mapping both rounds to candidate tokens:

- overall preference differs, including winner versus tie;
- the same candidate/dimension differs by more than one point;
- a `same_article` continuity winner differs;
- one review is `NOT_SCORABLE` and the other is scored;
- key-defect presence is opposite;
- input validity differs.

Without adjudication, numeric scores are the R1/R2 mean and the shared verdict
is final. For an adjudicated atomic item, numeric scores use the median of R1,
R2, and the fresh adjudicator score; verdicts use majority vote. Project,
baseline, and tie as three different votes yields tie plus
`UNRESOLVED_THREE_WAY`.

## 9. Aggregation and reports

`VTR-Page` directly averages valid page `overall_readability`; `VTR-Flow`
directly averages valid `same_article` inbound-continuity scores. Report both
arm means, project-minus-baseline, and project/tie/baseline counts, plus the
four page subdimensions.

T5 reports all 12 publications, the 85-page atomic micro-average, 52-page
zh-en and 33-page en-zh atomic micro-averages, and valid boundary
micro-averages by direction. Do not average publication means for direction
rows. NEA (24 pages) and nuclear (36 pages) remain independent and are never
pooled into T5 or a 14-publication headline.

Persist common run data under `evaluation/runs/trial_reading/` and group output
under each group's `trial_reading/`, with provenance, source/page/boundary
JSONL, paired CSVs, by-document/by-direction CSVs, and `summary.md`. Also write
each group comparison report and a side-by-side overview with no combined
score.

Every raw/final result records backend/model/reasoning, prompt path/hash, task
hash, candidate image hashes, reviewer role/task name, source-boundary label,
review status, and adjudication status. Reports call the system a “GPT-5.6 Sol
multimodal judge” using “two independent order-swapped reviews”; do not record
API request IDs, usage, or token cost.

Reports include corpus/denominators, protocol, source-boundary method,
continuation protection, per-publication and T5 direction results, independent
NEA/nuclear results, all metrics and W/T/L, order-swap instability,
adjudication rate, N/A/unclear counts, representative visible evidence, and
limitations: black-box judge, possible small-Chinese-type recognition effects,
reader-experience construct, distinct roles for MQM/terminology/deterministic
layout metrics, and single-publication limits for NEA/nuclear.

## 10. File-only commands

```text
python -B -m evaluation.harness.trial_reading prepare --group T5
python -B -m evaluation.harness.trial_reading prepare --group NEA
python -B -m evaluation.harness.trial_reading prepare --group nuclear
python -B -m evaluation.harness.trial_reading validate-boundaries --group <group>
python -B -m evaluation.harness.trial_reading prepare-reviews --group <group>
python -B -m evaluation.harness.trial_reading prepare-adjudication --group <group>
python -B -m evaluation.harness.trial_reading finalize --group <group>
python -B -m evaluation.harness.trial_reading verify --all
```

These commands never call a model. Preparation additionally runs one anonymous
task/schema smoke check. No new test files or production deployment extensions
are added.

## 11. Completion gate

Complete only when there are exactly 12/85 T5, 1/24 NEA, and 1/36 nuclear
inputs; 145 page items; 131 source adjacent-boundary labels; legal R1 and R2
results for every page; every material dispute adjudicated or explicitly
unresolved; all results mapped to real arms; T5 document/direction aggregation;
independent NEA/nuclear reports; all three comparison reports and overview;
unchanged protected PDFs, prior results, and `babeldoc/**`; and no out-of-scope
worktree changes. The controller then creates one commit and does not push.
