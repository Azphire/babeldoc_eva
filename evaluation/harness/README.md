# Reusable evaluation harness

This harness evaluates already-produced translation PDFs. It never invokes BabelDOC or
translation. E01 formulas, prompt, schema, penalty calculation, and aggregation are
called from `evaluation/e01`; project-specific directory discovery is isolated in
the modules under `evaluation/profiles`.

## Minimal manifest contract

Paths are resolved relative to the manifest file. `source_pdf` and `target_pdf` are the
only required evidence paths. Missing optional evidence produces a typed
`N_A_UNSUPPORTED`, `N_A_NO_CASE`, or `NOT_EVALUABLE` result without stopping PDF,
text-layer, visible-defect, and strict target-only layout evaluation.

```json
{
  "schema_version": 1,
  "run_id": "example_run",
  "arm_id": "translated_system_name",
  "documents": [
    {
      "sample_id": "sample-a",
      "direction": "en->zh",
      "source_pdf": "path/to/input.pdf",
      "target_pdf": "path/to/output.pdf",
      "decisions": "path/to/optional.decisions.json",
      "tracking": "path/to/optional.translate_tracking.json",
      "sidecars": {}
    }
  ]
}
```

The output atomic-result contract remains:

```json
{
  "metric_id": "layout.reference_free_overlap",
  "arm": "translated_system_name",
  "document_id": "sample-a",
  "item_id": "page:1",
  "status": "SCORED",
  "value": 0.0123,
  "reason": null,
  "evidence": {}
}
```

Legal statuses are `SCORED`, `N_A_UNSUPPORTED`, `N_A_NO_CASE`, `N_A_NO_CHAIN`,
`NOT_EVALUABLE`, and `RUNTIME_FAILED`. Values are never filled with zero for a missing
or unsupported case.

## Project T3 run

Use a Python environment containing this repository's dependencies (notably PyMuPDF and
OpenAI). The commands used for the first T3 evaluation are:

```text
python -B -m evaluation.harness.cli prepare --profile project_t3 --input examples/ci/output_T3 --run-id project_T3 --out evaluation/runs/project_T3
python -B -m evaluation.harness.cli automated-mqm --run evaluation/runs/project_T3 --model gpt-4o
# Run independent anonymous Reviewer A/B from agent_proxy/dispatch.json.
# Run Reviewer C only for agent_proxy/disagreements.json and save locked raw results.
python -B -m evaluation.harness.cli finalize --run evaluation/runs/project_T3
python -B -m evaluation.harness.cli verify --run evaluation/runs/project_T3
```

The automated command reads `OPENAI_API_KEY` from the environment and stores no secret.
It uses the frozen E01 `gpt-4o` prompt/schema and issues at most one call per packet. A
missing key or external failure remains a terminal item rather than being deleted.

## Any later translation result

No adapter is needed when a result can provide the minimal manifest:

```text
python -B -m evaluation.harness.cli prepare --manifest path/to/eval_manifest.json --out evaluation/runs/<run_id>
python -B -m evaluation.harness.cli automated-mqm --run evaluation/runs/<run_id> --model gpt-4o
# Complete independent A/B review from agent_proxy/dispatch.json and C only for disagreements.
python -B -m evaluation.harness.cli finalize --run evaluation/runs/<run_id>
python -B -m evaluation.harness.cli verify --run evaluation/runs/<run_id>
```

Generic manifests do not trigger private-directory guessing. T3-only ArticleIR,
classification, chain, HITL, typography, drop-cap, and Repair mappings live only in the
explicit profile and optional sidecar readers.

Agent packets use repository-relative evidence paths. Element-role packets render the
anonymous source page with the judged bbox outlined and exclude the classifier's
prediction and operation labels; those values remain only in the private blind map used
after A/B/C locking.

## Strict target-only layout definitions

Text boxes are non-empty, positive-area type-0 blocks from
`page.get_text("blocks")`. Image boxes are positive-area visible occurrences from
`page.get_image_info(hashes=True, xrefs=True)`, deduplicated by digest and rounded box.

- `layout.reference_free_overlap` sums every directed intersection/source-area ratio and
  divides the sum by N, not by N(N-1).
- `layout.reference_free_alignment` finds the nearest peer on each of six normalized
  same-axis coordinates, takes the lowest of those six costs for each element, and then
  averages elements. The cost is `-log(1-distance)`.
- N=0 is not evaluable for both metrics. N=1 gives overlap 0 and alignment not evaluable.
- Page values are not rounded; document values use page macro aggregation. Lower is
  better.

The legacy E01 `layout.overlap` and `layout.alignment` remain available for audit and are
marked `LEGACY_IMPLEMENTATION`; they are excluded from formal old/new comparison.
