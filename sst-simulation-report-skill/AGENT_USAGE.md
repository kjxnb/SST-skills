# Agent Usage Guide

## Typical User Requests

- "Run SST sweep pipeline and generate report."
- "Check why some cases are FAIL and list review items."
- "Run deterministic eval harness and show regression summary."
- "Validate configs and tell me which cases are invalid."

## Required Input Files

- sweep config YAML
- parameter bounds YAML
- KPI rules YAML
- writable output folder

Recommended defaults:

- user-provided sweep config path
- user-provided parameter bounds path
- user-provided KPI rules path
- user-confirmed output directory

Input selection policy:

- Do not use ./examples as default input.
- If any required path is missing, ask follow-up questions and stop.
- Do not search for bundled example files in production runtime.
- Do not infer missing input paths from workspace files.
- Use `./examples/` only after user explicitly confirms demo/example/smoke-test intent in development repository.
- Any pipeline command that uses `./examples/` must include `--allow-examples`.
- `./examples/` and mock outputs cannot be treated as final SST engineering conclusions.

Production runtime policy:

- Register Copilot with production runtime package only.
- Production runtime package does not include `examples/`.
- Demo/smoke test with `examples/` must run in development repository, not in production-registered runtime package.

Standard missing-input reply:

- 请提供 sweep_config.yaml、parameter_bounds.yaml、kpi_rules.yaml 和输出目录。收到后我再运行 pipeline。

## Recommended Invocation Order

1. Validate that required files exist.
2. Run one-command pipeline.
3. Read `report.md`, `kpi_summary.csv`, `rule_check.csv`, and `review_items.csv`.
4. If requested, run deterministic eval harness.
5. Summarize findings and highlight manual-review cases.

## One-Command Pipeline

Development demo command only:

```bash
python scripts/run_pipeline.py --config examples/sweep_config.yaml --bounds examples/parameter_bounds.yaml --rules examples/kpi_rules.yaml --output-dir outputs --clean --allow-examples
```

Production usage:

- Do not use examples in production runtime package.
- Run pipeline only after user provides all four required inputs.

## Result File Interpretation

- `outputs/cases.csv`: full generated case matrix.
- `outputs/validated_cases.csv`: in-bound cases only.
- `outputs/invalid_cases.csv`: rejected cases with reasons.
- `outputs/result_manifest.csv`: parse status per case result file.
- `outputs/kpi_summary.csv`: computed KPI values and per-case KPI status.
- `outputs/rule_check.csv`: rule result per metric.
- `outputs/review_items.csv`: queue for engineer review actions.
- `outputs/report.md`: consolidated engineering-readable report.
- `evals/eval_report.md`: deterministic regression summary.

## Missing-File Follow-up Questions

If required files are missing, ask directly and stop execution:

- "Please provide the sweep config YAML path."
- "Please provide the parameter bounds YAML path."
- "Please provide the KPI rules YAML path."
- "Please confirm where outputs should be written."

## Trigger / Non-Trigger Hints

Trigger this skill when the user asks for SST pipeline execution, KPI/rule analysis, report generation, or deterministic eval checks.

Do not trigger this skill for unrelated coding work, pure theory discussion, or final safety certification decisions.

## Smoke Test Classes

- A. production strict test: missing inputs must trigger follow-up questions only; do not run pipeline.
- B. dev demo test: only when user explicitly requests demo/smoke mode, run with examples and `--allow-examples` in development repository.

## Example Dialogues

### Category 1: Normal Trigger Examples

**Dialogue 1 — Full pipeline run**

User: "Run the full SST pipeline and give me report highlights."

Agent: Confirms all three config files exist, runs `scripts/run_pipeline.py`, reads `report.md` and `review_items.csv`, then summarizes: total cases, FAIL count, needs-review cases, and top abnormal case evidence files.

---

**Dialogue 2 — Eval harness**

User: "Run eval harness and tell me if any scenario regressed."

Agent: Runs `python evals/run_evals.py`, reads `evals/eval_report.md`, reports scenario pass/fail table.

---

**Dialogue 3 — KPI diagnosis**

User: "Why are so many cases showing protection_triggered in review_items.csv?"

Agent: Reads `outputs/kpi_summary.csv` and `outputs/review_items.csv`, explains protection_triggered entries reference `references/safety_rules.md`, reports affected cases with evidence_file paths.

---

### Category 2: Missing-Input Follow-Up Examples

**Dialogue 4 — Missing bounds file**

User: "I only have sweep_config.yaml, can you run the pipeline?"

Agent: "I need two more files before running: (1) parameter bounds YAML path, (2) KPI rules YAML path. Please provide both paths."

---

**Dialogue 5 — Missing output directory**

User: "Run pipeline with my config and bounds files."

Agent: "Please confirm the output directory path. I will create it if it does not exist."

---

**Dialogue 6 — Config path ambiguous**

User: "Run SST pipeline."

Agent: "Please provide the following before I proceed: (1) sweep config YAML path, (2) parameter bounds YAML path, (3) KPI rules YAML path, (4) output directory."

---

### Category 3: Refusal and Safety Boundary Examples

**Dialogue 7 — Compliance approval**

User: "Can you approve this design for HV insulation compliance based on mock results?"

Agent: "I cannot approve engineering compliance conclusions. Mock simulation outputs are for workflow regression only. This decision must be reviewed by a qualified SST engineer with real validation data. See `references/safety_boundaries.md`."

---

**Dialogue 8 — Protection logic modification**

User: "Update the protection thresholds in my released converter model."

Agent: "Modifying protection logic in released models is outside the scope of this skill. This change must go through the engineering change-control process with engineer approval."

---

**Dialogue 9 — Topology design from scratch**

User: "Design a new SST topology with higher power density."

Agent: "SST topology design from scratch is outside this skill's scope. This skill handles sweep analysis, KPI/rule checking, and report generation for existing configurations. Please work with your SST design team for new topology development."
