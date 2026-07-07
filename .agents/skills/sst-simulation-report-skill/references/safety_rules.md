# Safety Rules

## Purpose

Define deterministic status-classification and review-escalation principles for the SST mock workflow.

This document ensures PASS/WARNING/FAIL/REVIEW behavior is explainable and consistent across scripts and reports.

## When to read

Read this file when you need to:

- explain case status outcomes to users;
- interpret review_items.csv generation logic;
- handle parse failures, KPI errors, or missing rules safely;
- enforce non-approval safety policy in agent responses.

## PASS / WARNING / FAIL / REVIEW Principles

- PASS: KPI and rule checks are within thresholds, and no forced review conditions exist.
- WARNING: KPI/rule value exceeds warning threshold but not fail threshold.
- FAIL: KPI/rule value exceeds fail threshold, or protection rule evaluates to fail.
- REVIEW: data quality or rule completeness prevents trustworthy automatic classification.

Case-level logic:

- any FAIL metric promotes case to FAIL;
- otherwise any WARNING metric promotes case to WARNING;
- KPI ERROR or parse-quality issues can force REVIEW paths;
- needs_review flag is orthogonal and can be true even when status is not REVIEW.

## Why protection_triggered Must Enter Engineer Review

- protection_triggered indicates protective boundary crossing in trace behavior;
- this event may hide unsafe operating modes not captured by scalar KPI thresholds;
- therefore it always requires manual engineer interpretation of evidence_file.

## Handling KPI ERROR / Parse Failure / Missing Rule

- parse failure or missing required result columns: mark parse as FAIL and propagate to KPI ERROR or REVIEW path.
- KPI ERROR: non-fail metrics should be promoted to REVIEW to avoid false PASS conclusions.
- missing rule for a metric: classify as REVIEW and generate explicit review item.
- review_items.csv must contain reason, metric, evidence_file, and suggested action for traceability.

## Non-Automatic Approval Policy

- The skill must never auto-approve engineering conclusions.
- Mock outputs support workflow regression and triage only.
- Final accept/reject decisions are the responsibility of qualified SST engineers.
