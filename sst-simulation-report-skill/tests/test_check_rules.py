from pathlib import Path

import pandas as pd

from scripts.check_rules import check_rules


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_check_rules_generates_warning_fail_and_review_items(tmp_path: Path):
	kpi_path = tmp_path / "kpi_summary.csv"
	pd.DataFrame(
		[
			{
				"case_id": "CASE_PASS",
				"efficiency": 0.98,
				"vout_mean_v": 800.0,
				"vout_ripple_pct": 0.02,
				"overshoot_pct": 0.02,
				"steady_error_pct": 0.01,
				"peak_current_a": 200.0,
				"max_temp_c": 75.0,
				"protection_triggered": False,
				"settling_time_s": 0.02,
				"kpi_status": "PASS",
				"kpi_message": "KPI calculation succeeded.",
				"evidence_file": "outputs/results/CASE_PASS/result.csv",
			},
			{
				"case_id": "CASE_RIPPLE",
				"efficiency": 0.98,
				"vout_mean_v": 800.0,
				"vout_ripple_pct": 0.04,
				"overshoot_pct": 0.02,
				"steady_error_pct": 0.01,
				"peak_current_a": 220.0,
				"max_temp_c": 78.0,
				"protection_triggered": False,
				"settling_time_s": 0.02,
				"kpi_status": "PASS",
				"kpi_message": "KPI calculation succeeded.",
				"evidence_file": "outputs/results/CASE_RIPPLE/result.csv",
			},
			{
				"case_id": "CASE_CURRENT",
				"efficiency": 0.98,
				"vout_mean_v": 800.0,
				"vout_ripple_pct": 0.02,
				"overshoot_pct": 0.02,
				"steady_error_pct": 0.01,
				"peak_current_a": 320.0,
				"max_temp_c": 78.0,
				"protection_triggered": False,
				"settling_time_s": 0.02,
				"kpi_status": "PASS",
				"kpi_message": "KPI calculation succeeded.",
				"evidence_file": "outputs/results/CASE_CURRENT/result.csv",
			},
			{
				"case_id": "CASE_PROTECT",
				"efficiency": 0.92,
				"vout_mean_v": 780.0,
				"vout_ripple_pct": 0.06,
				"overshoot_pct": 0.12,
				"steady_error_pct": 0.06,
				"peak_current_a": 330.0,
				"max_temp_c": 102.0,
				"protection_triggered": True,
				"settling_time_s": 0.05,
				"kpi_status": "FAIL",
				"kpi_message": "Protection triggered.",
				"evidence_file": "outputs/results/CASE_PROTECT/result.csv",
			},
			{
				"case_id": "CASE_ERROR",
				"efficiency": float("nan"),
				"vout_mean_v": float("nan"),
				"vout_ripple_pct": float("nan"),
				"overshoot_pct": float("nan"),
				"steady_error_pct": float("nan"),
				"peak_current_a": float("nan"),
				"max_temp_c": float("nan"),
				"protection_triggered": False,
				"settling_time_s": float("nan"),
				"kpi_status": "ERROR",
				"kpi_message": "KPI calculation failed.",
				"evidence_file": "outputs/results/CASE_ERROR/result.csv",
			},
		]
	).to_csv(kpi_path, index=False)

	rule_check_path, review_items_path = check_rules(
		kpi_path,
		PROJECT_ROOT / "examples" / "kpi_rules.yaml",
		tmp_path,
	)

	rule_df = pd.read_csv(rule_check_path)
	review_df = pd.read_csv(review_items_path)

	ripple_row = rule_df[(rule_df["case_id"] == "CASE_RIPPLE") & (rule_df["metric"] == "vout_ripple_pct")].iloc[0]
	overcurrent_row = rule_df[(rule_df["case_id"] == "CASE_CURRENT") & (rule_df["metric"] == "peak_current_a")].iloc[0]
	protection_row = rule_df[(rule_df["case_id"] == "CASE_PROTECT") & (rule_df["metric"] == "protection_triggered")].iloc[0]
	error_row = rule_df[(rule_df["case_id"] == "CASE_ERROR") & (rule_df["metric"] == "efficiency")].iloc[0]

	assert ripple_row["status"] == "WARNING"
	assert overcurrent_row["status"] == "FAIL"
	assert protection_row["status"] == "FAIL"
	assert error_row["status"] == "REVIEW"
	assert "CASE_PROTECT" in set(review_df["case_id"])
	assert "CASE_ERROR" in set(review_df["case_id"])
