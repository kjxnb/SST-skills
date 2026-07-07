"""Compute KPI summary metrics from result traces."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from scripts.config_utils import load_yaml
from scripts.parse_results import REQUIRED_RESULT_COLUMNS


KPI_SUMMARY_COLUMNS = [
	"case_id",
	"efficiency",
	"vout_mean_v",
	"vout_ripple_pct",
	"overshoot_pct",
	"steady_error_pct",
	"peak_current_a",
	"max_temp_c",
	"protection_triggered",
	"settling_time_s",
	"kpi_status",
	"kpi_message",
	"evidence_file",
]


def load_target_vout(project_config_path: str | Path) -> float:
	config_path = Path(project_config_path)
	if config_path.suffix.lower() == ".json":
		payload = json.loads(config_path.read_text(encoding="utf-8"))
		return float(payload["target_vout_v"])

	payload = load_yaml(config_path)
	if "project" in payload and "target_vout_v" in payload["project"]:
		return float(payload["project"]["target_vout_v"])

	raise KeyError(f"target_vout_v not found in {config_path}")


def normalize_bool_series(series: pd.Series) -> pd.Series:
	return series.map(lambda value: str(value).strip().lower() in {"true", "1", "yes"})


def compute_settling_time(result_df: pd.DataFrame, target_vout_v: float) -> float:
	tolerance = target_vout_v * 0.02
	within_band = (result_df["v_out_v"] - target_vout_v).abs() <= tolerance
	for index in range(len(result_df.index)):
		if bool(within_band.iloc[index:].all()):
			return float(result_df["time_s"].iloc[index])
	return math.nan


def calculate_case_kpis(result_df: pd.DataFrame, target_vout_v: float) -> dict[str, object]:
	missing_columns = [column for column in REQUIRED_RESULT_COLUMNS if column not in result_df.columns]
	if missing_columns:
		raise KeyError(f"Missing required columns: {', '.join(missing_columns)}")
	if result_df.empty:
		raise ValueError("Result dataframe has no rows.")

	steady_window_size = max(1, int(math.ceil(len(result_df.index) * 0.2)))
	steady_df = result_df.tail(steady_window_size).copy()
	protection_series = normalize_bool_series(result_df["protection_triggered"])

	mean_p_in = float(steady_df["p_in_w"].mean())
	if mean_p_in == 0:
		raise ZeroDivisionError("Mean input power is zero in the steady-state window.")

	vout_mean_v = float(steady_df["v_out_v"].mean())
	vout_ripple_pct = float((steady_df["v_out_v"].max() - steady_df["v_out_v"].min()) / vout_mean_v)
	efficiency = float(steady_df["p_out_w"].mean() / mean_p_in)
	overshoot_pct = float(max((result_df["v_out_v"].max() - target_vout_v) / target_vout_v, 0.0))
	steady_error_pct = float(abs(vout_mean_v - target_vout_v) / target_vout_v)
	peak_current_a = float(result_df["i_switch_peak_a"].max())
	max_temp_c = float(result_df["temperature_c"].max())
	protection_triggered = bool(protection_series.any())
	settling_time_s = compute_settling_time(result_df, target_vout_v)

	kpi_status = "FAIL" if protection_triggered else "PASS"
	kpi_message = "KPI calculation succeeded."
	if protection_triggered:
		kpi_message = "KPI calculation succeeded, but protection was triggered in the trace."
	elif math.isnan(settling_time_s):
		kpi_message = "KPI calculation succeeded, but the waveform never settled within the 2% band."

	return {
		"efficiency": efficiency,
		"vout_mean_v": vout_mean_v,
		"vout_ripple_pct": vout_ripple_pct,
		"overshoot_pct": overshoot_pct,
		"steady_error_pct": steady_error_pct,
		"peak_current_a": peak_current_a,
		"max_temp_c": max_temp_c,
		"protection_triggered": protection_triggered,
		"settling_time_s": settling_time_s,
		"kpi_status": kpi_status,
		"kpi_message": kpi_message,
	}


def build_error_row(case_id: str, evidence_file: str, message: str, status: str = "ERROR") -> dict[str, object]:
	return {
		"case_id": case_id,
		"efficiency": math.nan,
		"vout_mean_v": math.nan,
		"vout_ripple_pct": math.nan,
		"overshoot_pct": math.nan,
		"steady_error_pct": math.nan,
		"peak_current_a": math.nan,
		"max_temp_c": math.nan,
		"protection_triggered": False,
		"settling_time_s": math.nan,
		"kpi_status": status,
		"kpi_message": message,
		"evidence_file": evidence_file,
	}


def compute_kpis(result_manifest_csv: str | Path, project_config_path: str | Path, output_dir: str | Path) -> Path:
	manifest_df = pd.read_csv(result_manifest_csv)
	target_vout_v = load_target_vout(project_config_path)
	output_root = Path(output_dir)
	output_root.mkdir(parents=True, exist_ok=True)

	kpi_rows: list[dict[str, object]] = []
	for _, manifest_row in manifest_df.iterrows():
		case_id = str(manifest_row["case_id"])
		evidence_file = str(manifest_row["result_file"])
		parse_status = str(manifest_row["parse_status"])
		has_required_columns = bool(manifest_row["has_required_columns"])

		if parse_status != "PASS" or not has_required_columns:
			kpi_rows.append(
				build_error_row(
					case_id,
					evidence_file,
					f"Skipping KPI calculation because parse_status={parse_status}: {manifest_row['parse_message']}",
				)
			)
			continue

		try:
			result_df = pd.read_csv(evidence_file)
			calculated = calculate_case_kpis(result_df, target_vout_v)
			kpi_rows.append({"case_id": case_id, **calculated, "evidence_file": evidence_file})
		except Exception as exc:
			kpi_rows.append(build_error_row(case_id, evidence_file, f"KPI calculation failed: {exc}"))

	kpi_summary_path = output_root / "kpi_summary.csv"
	pd.DataFrame(kpi_rows, columns=KPI_SUMMARY_COLUMNS).to_csv(kpi_summary_path, index=False)
	return kpi_summary_path


def parse_args() -> argparse.Namespace:
	parser = argparse.ArgumentParser(description="Compute SST KPIs from parsed result files.")
	parser.add_argument("--result-manifest", required=True, help="Path to result_manifest.csv.")
	parser.add_argument("--project-config", required=True, help="Path to project_meta.json or sweep_config.yaml.")
	parser.add_argument("--output-dir", required=True, help="Directory where kpi_summary.csv will be written.")
	return parser.parse_args()


def main() -> None:
	args = parse_args()
	kpi_summary_path = compute_kpis(args.result_manifest, args.project_config, args.output_dir)
	print(f"KPI summary written to {kpi_summary_path}")


if __name__ == "__main__":
	main()
