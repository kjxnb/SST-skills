"""Apply KPI threshold rules and generate review items."""

from __future__ import annotations

import argparse
import math
from pathlib import Path

import pandas as pd

from scripts.config_utils import load_and_validate_yaml


RULE_CHECK_COLUMNS = [
	"case_id",
	"metric",
	"actual_value",
	"warning_threshold",
	"fail_threshold",
	"status",
	"rule_message",
	"evidence_file",
]
REVIEW_ITEMS_COLUMNS = [
	"case_id",
	"review_level",
	"review_reason",
	"related_metric",
	"actual_value",
	"threshold",
	"evidence_file",
	"suggested_action",
]
RULE_METRICS = [
	"efficiency",
	"vout_ripple_pct",
	"overshoot_pct",
	"steady_error_pct",
	"peak_current_a",
	"max_temp_c",
	"protection_triggered",
]


def is_missing(value: object) -> bool:
	return pd.isna(value)


def evaluate_threshold_rule(metric: str, actual_value: object, rule: dict[str, object] | None) -> tuple[object, object, str, str]:
	if rule is None:
		return math.nan, math.nan, "REVIEW", f"Rule missing for metric {metric}."

	if metric == "protection_triggered":
		fail_threshold = "fail_if_true"
		if bool(actual_value):
			return math.nan, fail_threshold, "FAIL", "Protection was triggered and requires engineer review."
		return math.nan, fail_threshold, "PASS", "Protection was not triggered."

	if is_missing(actual_value):
		return rule.get("warning_above", rule.get("warning_below", math.nan)), rule.get("fail_above", rule.get("fail_below", math.nan)), "REVIEW", f"Actual value for {metric} is missing."

	if "fail_above" in rule:
		warning_threshold = rule.get("warning_above", math.nan)
		fail_threshold = rule.get("fail_above", math.nan)
		if float(actual_value) > float(fail_threshold):
			return warning_threshold, fail_threshold, "FAIL", f"{metric} exceeded fail threshold."
		if float(actual_value) > float(warning_threshold):
			return warning_threshold, fail_threshold, "WARNING", f"{metric} exceeded warning threshold."
		return warning_threshold, fail_threshold, "PASS", f"{metric} is within thresholds."

	warning_threshold = rule.get("warning_below", math.nan)
	fail_threshold = rule.get("fail_below", math.nan)
	if float(actual_value) < float(fail_threshold):
		return warning_threshold, fail_threshold, "FAIL", f"{metric} fell below fail threshold."
	if float(actual_value) < float(warning_threshold):
		return warning_threshold, fail_threshold, "WARNING", f"{metric} fell below warning threshold."
	return warning_threshold, fail_threshold, "PASS", f"{metric} is within thresholds."


def suggested_action_for(status: str, metric: str) -> str:
	if metric == "protection_triggered":
		return "Inspect the protection event and waveform evidence before accepting the case."
	if status == "FAIL":
		return "Inspect the failing KPI against the evidence file and confirm whether the model or thresholds need correction."
	if status == "REVIEW":
		return "Repair the missing data or add the missing rule before using this case in a report."
	return "Monitor this metric during engineer review."


def build_review_item(case_id: str, status: str, reason: str, metric: str, actual_value: object, threshold: object, evidence_file: str) -> dict[str, object]:
	return {
		"case_id": case_id,
		"review_level": status,
		"review_reason": reason,
		"related_metric": metric,
		"actual_value": actual_value,
		"threshold": threshold,
		"evidence_file": evidence_file,
		"suggested_action": suggested_action_for(status, metric),
	}


def check_rules(kpi_summary_csv: str | Path, kpi_rules_yaml: str | Path, output_dir: str | Path) -> tuple[Path, Path]:
	kpi_df = pd.read_csv(kpi_summary_csv)
	rules = load_and_validate_yaml(kpi_rules_yaml, "kpi_rules.schema.json")
	output_root = Path(output_dir)
	output_root.mkdir(parents=True, exist_ok=True)

	rule_rows: list[dict[str, object]] = []
	review_rows: list[dict[str, object]] = []

	for _, kpi_row in kpi_df.iterrows():
		case_id = str(kpi_row["case_id"])
		evidence_file = str(kpi_row["evidence_file"])
		kpi_status = str(kpi_row["kpi_status"])

		for metric in RULE_METRICS:
			rule = rules.get(metric)
			actual_value = kpi_row[metric] if metric in kpi_row else math.nan
			warning_threshold, fail_threshold, status, message = evaluate_threshold_rule(metric, actual_value, rule)

			if kpi_status == "ERROR" and status != "FAIL":
				status = "REVIEW"
				message = f"KPI calculation failed for case {case_id}: {kpi_row['kpi_message']}"

			rule_rows.append(
				{
					"case_id": case_id,
					"metric": metric,
					"actual_value": actual_value,
					"warning_threshold": warning_threshold,
					"fail_threshold": fail_threshold,
					"status": status,
					"rule_message": message,
					"evidence_file": evidence_file,
				}
			)

			if status in {"FAIL", "REVIEW"}:
				threshold = fail_threshold if status == "FAIL" else warning_threshold
				review_rows.append(build_review_item(case_id, status, message, metric, actual_value, threshold, evidence_file))

	rule_check_path = output_root / "rule_check.csv"
	review_items_path = output_root / "review_items.csv"
	pd.DataFrame(rule_rows, columns=RULE_CHECK_COLUMNS).to_csv(rule_check_path, index=False)
	pd.DataFrame(review_rows, columns=REVIEW_ITEMS_COLUMNS).to_csv(review_items_path, index=False)
	return rule_check_path, review_items_path


def parse_args() -> argparse.Namespace:
	parser = argparse.ArgumentParser(description="Check KPI rows against configured thresholds.")
	parser.add_argument("--kpi-summary", required=True, help="Path to kpi_summary.csv.")
	parser.add_argument("--kpi-rules", required=True, help="Path to kpi_rules.yaml.")
	parser.add_argument("--output-dir", required=True, help="Directory where rule outputs will be written.")
	return parser.parse_args()


def main() -> None:
	args = parse_args()
	rule_check_path, review_items_path = check_rules(args.kpi_summary, args.kpi_rules, args.output_dir)
	print(f"Rule check written to {rule_check_path}")
	print(f"Review items written to {review_items_path}")


if __name__ == "__main__":
	main()
