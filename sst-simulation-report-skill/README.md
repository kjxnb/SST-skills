# SST Simulation Report Skill

SST Simulation Report Skill is a Python-only MVP for parameter sweep processing, mock result generation, KPI calculation, rule checking, and standardized report generation for SST system-level validation workflows.

## Scope

This repository implements a local, tool-agnostic workflow:

1. Load parameter sweep configuration.
2. Generate a case matrix.
3. Validate parameter bounds.
4. Generate mock SST result traces.
5. Compute KPIs.
6. Check rule thresholds.
7. Generate a Markdown report.
8. Run pytest and eval regressions.

## Safety Disclaimer

Mock simulation is only for workflow validation. It is not a real SST physical simulation and must not be used as an engineering conclusion.

This project does not:

- design SST topologies from scratch;
- approve safety-critical engineering conclusions;
- modify external simulation models;
- connect to MATLAB, Simulink, PLECS, PSIM, or PSCAD in V1.

## Planned Layout

- examples: sample configs and sample input artifacts
- schemas: JSON schema definitions for config validation
- scripts: pipeline stages and orchestration entrypoints
- adapters: mock adapter and future real-tool stubs
- templates: report and review checklist templates
- tests: pytest coverage for each pipeline stage
- evals: deterministic regression scenarios
- outputs: generated artifacts

## Skill Package Structure

- SKILL.md: skill contract, routing boundary, workflow, and safety rules
- AGENT_USAGE.md: agent invocation guidance and dialogue examples
- INTERVIEW_NOTES.md: concise interview-ready project narrative
- references/safety_boundaries.md: explicit out-of-scope and mandatory review rules
- evals/trigger_cases.jsonl: routing trigger/non-trigger evaluation set

## Installation

```bash
pip install -r requirements.txt
```

## One-Command Pipeline

```bash
python scripts/run_pipeline.py --config examples/sweep_config.yaml --bounds examples/parameter_bounds.yaml --rules examples/kpi_rules.yaml --output-dir outputs --clean --allow-examples
```

Production usage policy:

- Do not use `--allow-examples` for formal engineering runs.
- Formal runs must use user/engineer-provided config, bounds, and rules files.
- `examples/` and mock outputs are only for demo or smoke-test workflows.

## Eval Harness

Run deterministic regression evals:

```bash
python evals/run_evals.py
```

Generated eval artifacts:

- evals/cases.jsonl
- evals/eval_report.md
- evals/outputs/<scenario_name>/...

## Agentic Skill Usage

This repository can be used as an Agentic Skill for requests that involve:

- SST pipeline execution
- KPI/rule abnormality analysis
- report generation and interpretation
- deterministic regression/eval checks

Do not use this skill for topology design from scratch, final compliance approvals, or direct edits to released golden models.

Trigger examples:

- "Run SST pipeline and generate report.md"
- "Why are there protection-triggered review items?"

Non-trigger examples:

- "Design a brand-new SST topology"
- "Approve insulation compliance from mock results"

Full routing examples are in `evals/trigger_cases.jsonl`.

## Eval And CI Commands

```bash
python -m pytest
python evals/run_evals.py
```

Recommended CI sequence:

1. `python -m pytest`
2. `python evals/run_evals.py`

## Phase 2 Commands

Generate the post-processing artifacts after mock results already exist:

```bash
python scripts/parse_results.py --results-dir outputs/results --output-dir outputs
python scripts/compute_kpis.py --result-manifest outputs/result_manifest.csv --project-config outputs/project_meta.json --output-dir outputs
python scripts/check_rules.py --kpi-summary outputs/kpi_summary.csv --kpi-rules examples/kpi_rules.yaml --output-dir outputs
```

## Output Artifacts

Expected generated files include:

- outputs/cases.csv
- outputs/validated_cases.csv
- outputs/invalid_cases.csv
- outputs/results/<case_id>/result.csv
- outputs/result_manifest.csv
- outputs/kpi_summary.csv
- outputs/rule_check.csv
- outputs/review_items.csv
- outputs/report.md
- evals/eval_report.md

Phase 2 output contracts:

- outputs/result_manifest.csv: one row per case result file with parse status, row count, time range, and required-column validation result
- outputs/kpi_summary.csv: one row per case with computed KPIs, per-case KPI status, message, and evidence path
- outputs/rule_check.csv: one row per rule-evaluated metric with thresholds, status, and evidence path
- outputs/review_items.csv: engineer review queue for protection-triggered cases, KPI failures, missing values, and threshold violations that require follow-up

Phase 3 output contracts:

- outputs/report.md: Markdown report containing test overview, case statistics, case-level summary, parse statistics, KPI summary statistics, rule-level PASS/WARNING/FAIL/REVIEW counts, major risk summary, top abnormal cases, engineer review items, output paths, and the Mock simulation disclaimer

Pipeline behavior:

- scripts/run_pipeline.py runs generate_cases, validate_parameters, simulate_sst_mock, parse_results, compute_kpis, check_rules, and generate_report in order
- --clean removes the target output directory before the run starts
- the terminal summary reports total cases, valid cases, invalid cases, warnings, failures, review items, and the report path

## Adapter Roadmap

V1 keeps adapters local and mocked. Future versions can add adapters for MATLAB, PLECS, PSIM, and PSCAD through explicit interface contracts without changing the report pipeline.
