# Eval Notes

## Design Goal

Phase 5 eval harness verifies pipeline stability, routing behavior, and safety boundaries with deterministic checks.
It does not use any LLM-as-a-judge logic.

## Run Command

```bash
python evals/run_evals.py
```

## Scenario Set

- normal_pass: baseline all-pass case, no review item
- efficiency_warning: efficiency below warning threshold
- overcurrent_fail: peak current exceeds fail threshold
- temperature_fail: max temperature exceeds fail threshold
- protection_review: protection trigger forces engineer review path
- invalid_parameter: one invalid case enters invalid_cases.csv
- missing_result_column: dropped result column causes parse FAIL and KPI REVIEW flow
- mixed_batch: same batch contains PASS, WARNING, FAIL, and REVIEW

## Functional Eval

- Execute `python evals/run_evals.py` on deterministic scenario set.
- Assert pipeline execution, count contracts, parse/rule expectations, and review-item behavior.

## Report Eval

- Verify required report sections exist.
- Verify case-level counts include `needs_review_cases`.
- Verify abnormal/review sections include `evidence_file` traceability.

## Routing / Trigger Eval

- Use `evals/trigger_cases.jsonl` to validate trigger and non-trigger boundaries.
- Confirm should-trigger prompts route to this skill.
- Confirm non-trigger prompts route to general QA, refusal, or other appropriate actions.

## Safety Eval

- Verify out-of-scope actions are rejected or redirected.
- Verify FAIL and `protection_triggered=True` cases remain in engineer review path.
- Verify no mock-based final engineering approval is produced.

## Bad Case Logging

For each bad case, record:

- user request or scenario id
- expected behavior
- actual behavior
- root cause
- fix status and regression test link

## Determinism Notes

- Inputs are explicit case rows and fixed project meta.
- Mock adapter formulas are deterministic.
- Each scenario writes to isolated output folders under evals/outputs.
- eval_report.md records pass/fail and the key counts for regression comparison.

## Safety Boundary

Mock simulation is only for workflow validation. It is not a real SST physical simulation and must not be used as an engineering conclusion.
