# Interview Notes

## One-Line Project Intro

SST Simulation Report Skill is a Python-only, deterministic workflow that turns sweep configs into KPI/rule outputs, engineer review queues, and a readable report with regression eval support.

## Why This Module

- It is a high-leverage integration layer across data validation, KPI computation, rule checking, and reporting.
- It provides traceability from case input to review decision.
- It is easy to regression-test with deterministic mock data.

## Why Development Works Without MATLAB

- Core logic is pipeline orchestration and data contracts, not vendor-specific solver features.
- Mock adapter provides deterministic traces to validate all downstream stages.
- This enables early development of validation, KPI, rule, report, and eval layers before real-tool integration.

## Skill vs Normal Script

- Script: executes one fixed command flow.
- Skill: includes routing boundary, safety policy, precondition checks, follow-up questioning, and acceptance criteria.
- Skill adds repeatable trigger logic and reusable behavior for agentic operation.

## How to Validate

- Unit and integration tests: `python -m pytest`
- Deterministic eval harness: `python evals/run_evals.py`
- Artifact checks: confirm report sections, counts, review queue, and evidence file traceability.

## Safety Boundary Handling

- Never treat mock outputs as final engineering conclusions.
- Any FAIL or `protection_triggered=True` is forced into engineer review.
- Do not auto-modify protection logic or overwrite golden models.
- Do not provide final compliance approvals.

## Likely Follow-Up Questions and Suggested Answers

Q: How do you ensure deterministic behavior?
A: Fixed scenario inputs, deterministic mock formulas, and strict count assertions in eval harness.

Q: How do you prevent unsafe automation?
A: Hard safety boundaries in SKILL and references, plus forced manual review for FAIL/protection/error paths.

Q: How would you integrate real simulators later?
A: Add adapter-based execution with temporary directories, preserving current output contracts and safety gates.

Q: Why emphasize evidence files?
A: They provide per-case traceability for audits, debugging, and engineer review decisions.
