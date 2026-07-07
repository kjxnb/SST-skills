# Engineer Questions

## Purpose

Provide a structured question checklist for consulting SST engineers when moving from deterministic mock workflow to real engineering workflow.

## When to read

Read this file when:

- input assumptions are unclear or incomplete;
- KPI/rule outcomes are ambiguous;
- report structure is not sufficient for engineering review;
- workflow is being migrated from mock data to real simulator results.

## Model Questions

- Which converter topology and operating modes are in scope for this analysis?
- Which non-ideal effects must be represented before results are engineer-actionable?
- What are the accepted model validation checkpoints against golden model or hardware evidence?

## Parameter Questions

- Which parameter ranges are physically valid versus only convenient for sweep coverage?
- Which parameters require coupling constraints (for example frequency versus dead time)?
- Which boundary values are hard safety constraints and who owns their updates?

## KPI Questions

- Which KPI thresholds are normative for this project phase?
- Which KPIs are mandatory for release gates versus monitoring-only metrics?
- How should conflicting KPI outcomes be prioritized in engineer review?

## Result Format Questions

- What required columns must exist in real result files beyond current mock schema?
- What sampling rate and duration are minimum acceptable for KPI fidelity?
- What evidence format is required for review traceability and audits?

## Report Template Questions

- Which report sections are mandatory for sign-off meetings?
- Should case-level status and needs_review be shown as separate dimensions?
- What additional risk summaries are needed for stakeholders?

## Safety Boundary Questions

- Which actions must always require human approval before execution?
- What is the escalation path for requests that cross model or compliance boundaries?
- Which simulator integrations are allowed in controlled environments only?

## Manual Review Questions

- Who is responsible for reviewing FAIL and protection-triggered cases?
- What evidence must be attached before a review item can be closed?
- What SLAs or priority rules apply to unresolved review items?

## Migration Note

These questions are intended to close gaps between mock workflow assumptions and real engineering governance before external simulator or result import adoption.
