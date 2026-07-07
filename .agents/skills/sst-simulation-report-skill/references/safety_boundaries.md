# Safety Boundaries

## Purpose

Define non-negotiable boundaries for what this skill can and cannot do, so agent routing and safety behavior remain stable.

## When to read

Read this file when:

- a user asks for actions that may exceed workflow scope;
- a request involves real simulator integration planning;
- a request asks for final engineering approval;
- a request suggests changing protection logic or golden model artifacts.

## Out of Scope Actions

- Do not design SST topology from scratch.
- Do not modify protection logic automatically.
- Do not decide final pass/fail for high-voltage insulation, EMC, or thermal reliability.
- Do not overwrite or replace golden model artifacts.

## Real Simulator Integration Boundary

- Real simulator execution is not part of V1.
- Any future simulator integration must run through an adapter layer.
- External tool execution must use an isolated temporary directory, not direct writes to formal model folders.
- External result import or simulator connection must include manual engineer confirmation before conclusions are reported.

## Mandatory Engineer Review Conditions

- Any `FAIL` case must enter engineer review.
- Any case with `protection_triggered=True` must enter engineer review.
- Any parse ambiguity, missing required result columns, or KPI computation error must enter engineer review.

## Decision Responsibility

The skill can organize data and generate deterministic reports, but final engineering judgment remains with qualified engineers.
