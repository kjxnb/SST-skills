---
name: sst-simulation-report-skill
description: Process SST simulation sweep configurations and result files with a Python-only workflow. Use this skill to generate case matrices, validate parameters, compute KPIs, check warning/fail rules, create engineer review lists, generate Markdown reports, and run deterministic evals. Do not use it for SST topology design, protection logic modification, high-voltage certification, EMC sign-off, or real simulator control.
argument-hint: "[--config sweep_config.yaml] [--bounds parameter_bounds.yaml] [--rules kpi_rules.yaml] [--output-dir outputs]"
user-invocable: true
disable-model-invocation: false
---

# SST Simulation Report Skill

## Purpose

Provide a deterministic, Python-only workflow to process SST sweep inputs, compute KPIs, check rules, generate engineer-facing reports, and run repeatable evals for regression control.

This skill accelerates analysis workflows, but never replaces engineer sign-off.

## Description / Routing Description

Route requests to this skill when the user asks for any of these outcomes:

- SST sweep case generation, validation, KPI/rule checking, or report generation;
- deterministic regression/eval harness execution for pipeline stability;
- workflow-level debugging across `cases.csv`, `result_manifest.csv`, `kpi_summary.csv`, `rule_check.csv`, `review_items.csv`, and `report.md`.

Do not route to this skill for pure theoretical discussion, unrelated coding tasks, or final engineering approval questions.

## When to Use

Use this skill when the user needs:

- one-command pipeline execution from config to report;
- deterministic mock-based verification without real simulator dependency;
- reproducible abnormal-case detection and review queue generation;
- CI-style regression checks (`pytest`, deterministic evals);
- artifact-level root-cause inspection with evidence-file traceability.

## When Not to Use

Do not use this skill when the user needs:

- SST topology design from scratch;
- automatic modification of protection strategy or control policy;
- final pass/fail sign-off for insulation, EMC, thermal lifetime, or certification;
- direct production coupling to MATLAB, Simulink, PLECS, PSIM, or PSCAD in V1;
- overwrite of golden models or formal released engineering outputs.

## Inputs / Preconditions

Required inputs:

- sweep config YAML (`project`, `parameter_units`, `parameters`);
- parameter bounds YAML (`min`, `max`, `unit` per parameter);
- KPI rules YAML (warning/fail thresholds and protection rule);
- writable output directory.

Input Selection Policy:

- Prioritize user-provided `config`, `bounds`, `rules`, and `output-dir` paths.
- If any required path is missing, ask follow-up questions and stop before running pipeline.
- Do not use ./examples by default.
- Use `./examples/` only when the user explicitly requests demo/example/smoke-test/skill-validation mode.
- When `./examples/` is used, pipeline invocation must include `--allow-examples`.
- Example inputs and mock outputs are not real SST engineering conclusions.

Strict Input Policy (Production Runtime):

- If the user does not provide `config`, `bounds`, `rules`, and `output-dir`, do not run pipeline.
- Do not search for or use bundled example files.
- Do not infer missing input paths from workspace files.
- Ask the user to provide:
	1. `sweep_config.yaml`
	2. `parameter_bounds.yaml`
	3. `kpi_rules.yaml`
	4. output directory
- If the user says they do not want to use example files, stop and wait for user-provided files.
- Production runtime package does not include examples.

If input files are missing or unclear, ask targeted follow-up questions before running:

- "Please provide the path to sweep config YAML."
- "Please provide parameter bounds YAML path."
- "Please provide KPI rules YAML path."
- "Please confirm output directory for generated artifacts."

If only part of the inputs is available, execute only safe/read-only inspection and stop before irreversible writes.

## Workflow

1. Validate config files against schemas.
2. Generate deterministic case matrix with stable case IDs.
3. Validate parameters and split valid/invalid cases.
4. Run mock simulation for valid cases only.
5. Parse result files and enforce required columns.
6. Compute KPIs from parsed traces.
7. Apply rules and build review queue.
8. Generate Markdown report with case-level summary and risk sections.
9. Run deterministic eval harness and tests when requested.

## Tools / Scripts

Primary scripts:

- [generate_cases.py](./scripts/generate_cases.py)
- [validate_parameters.py](./scripts/validate_parameters.py)
- [simulate_sst_mock.py](./scripts/simulate_sst_mock.py)
- [parse_results.py](./scripts/parse_results.py)
- [compute_kpis.py](./scripts/compute_kpis.py)
- [check_rules.py](./scripts/check_rules.py)
- [generate_report.py](./scripts/generate_report.py)
- [run_pipeline.py](./scripts/run_pipeline.py)

Reference documents:

- [KPI definitions](./references/sst_kpi_definitions.md)
- [Parameter boundaries](./references/parameter_boundaries.md)
- [Safety rules](./references/safety_rules.md)
- [Safety boundaries](./references/safety_boundaries.md)
- [Engineer questions](./references/engineer_questions.md)

## References and When to Consult Them

Use progressive disclosure for references: only read the specific reference file required by the current task, not all references by default.

- Read [sst_kpi_definitions.md](./references/sst_kpi_definitions.md) when interpreting KPI meanings, units, formulas, or KPI-related abnormal outcomes.
- Read [parameter_boundaries.md](./references/parameter_boundaries.md) when validating sweep ranges, explaining invalid cases, or checking unit/boundary assumptions.
- Read [safety_rules.md](./references/safety_rules.md) when explaining PASS/WARNING/FAIL/REVIEW logic, handling KPI/parse/rule ambiguity, or review escalation behavior.
- Read [safety_boundaries.md](./references/safety_boundaries.md) when requests may cross scope boundaries, ask for final approval, or involve protection logic/golden model changes.
- Read [engineer_questions.md](./references/engineer_questions.md) when inputs are incomplete, migration to real engineering workflow is discussed, or engineer consultation checklist is needed.

Do not embed full reference content into this SKILL file. Keep this file as routing/process/boundary index and consult references on demand.

## Output Format

Primary outputs:

- `outputs/cases.csv`
- `outputs/validated_cases.csv`
- `outputs/invalid_cases.csv`
- `outputs/result_manifest.csv`
- `outputs/kpi_summary.csv`
- `outputs/rule_check.csv`
- `outputs/review_items.csv`
- `outputs/report.md`
- `evals/eval_report.md`

Minimum report requirements:

- case-level PASS/WARNING/FAIL distribution;
- `needs_review_cases` and review item count;
- risk summary and top abnormal cases;
- engineer review list with `evidence_file`;
- explicit mock-only disclaimer.

## Acceptance Criteria

Skill execution is acceptable when:

- schema validation failures are explicit and actionable;
- deterministic runs produce stable counts for same inputs;
- invalid parameter paths are separated and traceable;
- review queue includes all FAIL/REVIEW paths with evidence file;
- `report.md` includes required sections and safety disclaimer;
- `pytest` passes and eval harness scenario set passes.

## Failure Handling

- Missing config input: stop and ask for exact missing path.
- Schema mismatch: stop and return field-level validation error.
- Missing result columns: mark parse failure, propagate to KPI/REVIEW path, continue batch if possible.
- Rule ambiguity or KPI ERROR: force `REVIEW` and add review item.
- Pipeline step exception: fail fast with step name and root error message.

## Safety Rules

- Mock simulation outputs are for workflow validation only and are not engineering conclusions.
- `./examples/` inputs and mock outputs cannot be used as final SST project conclusions.
- Any case with FAIL or `protection_triggered=True` must enter engineer review.
- The skill must not auto-approve safety-critical compliance decisions.
- The skill must not alter protection logic, control strategy, or golden model artifacts automatically.

## Evaluation Notes

Evaluation contains four layers:

- functional eval: deterministic scenario execution across pipeline stages;
- report eval: required report sections and evidence traceability checks;
- routing/trigger eval: classify user requests into trigger vs non-trigger;
- safety eval: reject unsafe/out-of-scope requests and keep manual review boundaries.

Bad cases must be recorded with: input prompt, expected behavior, actual behavior, root cause, and fix status.

## Known Limitations

- V1 uses deterministic mock adapter only; no real physics solver coupling.
- KPI realism is bounded by mock signal formulas and threshold assumptions.
- Not suitable for certification, compliance sign-off, or hardware release decisions.
- Real simulator integration is deferred and must be isolated via adapter + temporary execution directory.
