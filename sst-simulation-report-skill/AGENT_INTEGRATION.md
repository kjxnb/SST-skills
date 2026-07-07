# Agent Integration Guide

## How the Skill Is Discovered and Invoked

The SST Simulation Report Skill is described in `SKILL.md`.
An agent discovers it by matching user intent against the routing description in `SKILL.md ## Description / Routing Description`.

Relevant trigger signals include: sweep pipeline, KPI analysis, case report, engineer review queue, deterministic eval.

## Manual Trigger

To invoke manually, provide one of these commands:

```bash
# Full pipeline
python scripts/run_pipeline.py \
  --config examples/sweep_config.yaml \
  --bounds examples/parameter_bounds.yaml \
  --rules examples/kpi_rules.yaml \
  --output-dir outputs \
  --clean

# Eval harness only
python evals/run_evals.py

# Tests only
python -m pytest
```

## Natural Language Trigger Examples

The following user utterances should route to this skill:

- "Run SST sweep pipeline and generate report."
- "Which cases are FAIL and what needs manual review?"
- "Run eval harness and show me regression results."
- "Validate sweep config and check for invalid parameters."

Utterances that must NOT trigger this skill:

- "Design an SST topology from scratch."
- "Approve HV compliance based on mock results."
- "Modify protection logic in our released model."

See `evals/trigger_cases.jsonl` for full routing sample set.

## Input File Requirements

Required before invocation:

| File | Role | Default path |
| --- | --- | --- |
| sweep config YAML | project metadata + parameter sweep lists | examples/sweep_config.yaml |
| parameter bounds YAML | min/max/unit per parameter | examples/parameter_bounds.yaml |
| KPI rules YAML | warning/fail thresholds + protection rule | examples/kpi_rules.yaml |
| output directory | writable folder for all generated artifacts | outputs/ |

If any required file is missing, the agent must ask before execution:

1. "Please provide the sweep config YAML path."
2. "Please provide the parameter bounds YAML path."
3. "Please provide the KPI rules YAML path."
4. "Please confirm the output directory."

## Pipeline Run Command

```bash
python scripts/run_pipeline.py \
  --config <sweep_config> \
  --bounds <parameter_bounds> \
  --rules <kpi_rules> \
  --output-dir <output_dir> \
  --clean
```

Use `--clean` to clear previous outputs before re-running.

## Eval Run Command

```bash
python evals/run_evals.py
```

Output is written to `evals/eval_report.md`.

## Safety Boundary Verification

Before completing any response that involves results or conclusions:

1. Confirm no mock result is presented as an engineering approval.
2. Confirm any FAIL or `protection_triggered=True` case has a review item and is not auto-closed.
3. Confirm no protection logic or golden model was modified.
4. Read `references/safety_boundaries.md` if the request touches compliance, insulation, EMC, or model release boundaries.

## Common Failure Handling

| Failure | Cause | Agent Action |
| --- | --- | --- |
| Missing config | Sweep config YAML not found | Ask user for path, stop. |
| Schema mismatch | Config field missing or wrong type | Return field-level error, stop. |
| Parse failure | Result file missing required columns | Mark FAIL in manifest, propagate to REVIEW. |
| KPI ERROR | Input data quality issue | Mark case as REVIEW, generate review item. |
| Pipeline step exception | Script raised exception | Report step name and error message, stop. |
| User asks for approval | Out-of-scope request | Decline, explain safety boundary, suggest engineer review. |
