# MQM v2 calibration report

- Status: **PASS**
- Selected model: `gpt-5.6-luna`
- Prompt: `evaluation/e01/mqm/v2/prompt.txt` (`a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f`)
- Response schema: `evaluation/e01/mqm/response_schema.json` (`b3ad4e837a60ee377c89194d922cf7b019261b0f500faecd097374a987c0e426`)
- Cases: `evaluation/e01/mqm/v2/calibration_cases.json` (`cee1b437a063cd795c60a34a8e2bc9b54e73b00e263a8697d88c2e39f2fa0f26`)

## Models

| Model | Status | Parameters |
|---|---|---|
| `gpt-4o` | REJECTED | `{"max_retries": 0, "max_tokens": 1200, "temperature": 0}` |
| `gpt-5.6-luna` | SELECTED | `{"max_completion_tokens": 1200, "max_retries": 0, "reasoning_effort": "medium"}` |

## Cases

| Model | Case | Terminal status | Expectation | A/F/C | Penalty | Flags |
|---|---|---|---|---:|---:|---|
| `gpt-4o` | `synthetic_good_join` | SCORED | PASS | 4/4/4 | 0 | none |
| `gpt-4o` | `synthetic_minor_awkwardness` | SCORED | PASS | 4/3/4 | 1 | none |
| `gpt-4o` | `synthetic_major_omission` | SCORED | PASS | 2/4/3 | 5 | omission |
| `gpt-4o` | `courier_broken_holdout` | SCORED | FAIL | 3/3/2 | 5 | boundary_break |
| `gpt-4o` | `courier_corrected_holdout` | SCORED | PASS | 4/4/4 | 0 | none |
| `gpt-5.6-luna` | `synthetic_good_join` | SCORED | PASS | 4/4/4 | 0 | none |
| `gpt-5.6-luna` | `synthetic_minor_awkwardness` | SCORED | PASS | 4/3/4 | 1 | none |
| `gpt-5.6-luna` | `synthetic_major_omission` | SCORED | PASS | 2/4/3 | 5 | omission |
| `gpt-5.6-luna` | `courier_broken_holdout` | SCORED | PASS | 2/2/1 | 5 | boundary_break |
| `gpt-5.6-luna` | `courier_corrected_holdout` | SCORED | PASS | 3/3/4 | 1 | none |
