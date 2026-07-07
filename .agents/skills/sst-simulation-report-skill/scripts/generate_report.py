"""Render a Markdown report from generated artifacts."""

from __future__ import annotations

import argparse
import math
import numbers
import re
from pathlib import Path
from typing import Iterable

import pandas as pd


def read_required_csv(output_dir: Path, filename: str) -> pd.DataFrame:
	file_path = output_dir / filename
	if not file_path.exists():
		raise FileNotFoundError(f"Required input file not found for report generation: {file_path}")
	return pd.read_csv(file_path)


def read_optional_csv(output_dir: Path, filename: str) -> pd.DataFrame | None:
	file_path = output_dir / filename
	if not file_path.exists():
		return None
	return pd.read_csv(file_path)


def fmt_number(value: object, digits: int = 2) -> str:
	if pd.isna(value):
		return "NaN"
	return f"{float(value):.{digits}f}"


def fmt_percent(value: object, digits: int = 2) -> str:
	if pd.isna(value):
		return "NaN"
	return f"{float(value) * 100:.{digits}f}%"


def fmt_value(value: object) -> str:
	if pd.isna(value):
		return "NaN"
	if isinstance(value, bool):
		return "True" if value else "False"
	if isinstance(value, numbers.Real):
		if float(value).is_integer():
			return str(int(float(value)))
		return f"{float(value):.3f}".rstrip("0").rstrip(".")
	return str(value)


def escape_markdown(value: object) -> str:
	return fmt_value(value).replace("|", "\\|")


def build_markdown_table(headers: list[str], rows: Iterable[Iterable[object]]) -> list[str]:
	rows = list(rows)
	if not rows:
		return ["- No data available"]
	lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
	for row in rows:
		lines.append("| " + " | ".join(escape_markdown(cell) for cell in row) + " |")
	return lines


def build_stat_lines(series: pd.Series) -> list[str]:
	counts = series.value_counts(dropna=False).sort_index()
	if counts.empty:
		return ["- No data available"]
	return [f"- {index}: {count}" for index, count in counts.items()]


def load_case_params(output_dir: Path) -> pd.DataFrame | None:
	cases_df = read_optional_csv(output_dir, "cases.csv")
	if cases_df is not None:
		return cases_df
	return read_optional_csv(output_dir, "validated_cases.csv")


def build_case_statistics(output_dir: Path, manifest_df: pd.DataFrame) -> list[str]:
	cases_df = read_optional_csv(output_dir, "cases.csv")
	validated_df = read_optional_csv(output_dir, "validated_cases.csv")
	invalid_df = read_optional_csv(output_dir, "invalid_cases.csv")

	total_cases = len(cases_df.index) if cases_df is not None else len(manifest_df.index)
	valid_cases = len(validated_df.index) if validated_df is not None else int((manifest_df["parse_status"] == "PASS").sum())
	invalid_cases = len(invalid_df.index) if invalid_df is not None else max(total_cases - valid_cases, 0)

	return [
		f"- Total cases: {total_cases}",
		f"- Validated cases: {valid_cases}",
		f"- Invalid cases: {invalid_cases}",
	]


def summarize_case_statuses(kpi_df: pd.DataFrame, rule_df: pd.DataFrame, review_df: pd.DataFrame) -> pd.DataFrame:
	review_case_ids = set(review_df["case_id"].astype(str)) if not review_df.empty else set()
	case_ids = sorted(set(kpi_df["case_id"].astype(str)).union(set(rule_df["case_id"].astype(str))))
	rows = []
	for case_id in case_ids:
		kpi_row = kpi_df[kpi_df["case_id"].astype(str) == case_id]
		rule_group = rule_df[rule_df["case_id"].astype(str) == case_id]
		if kpi_row.empty:
			case_status = "REVIEW"
			protection_triggered = False
		else:
			kpi_status = str(kpi_row.iloc[0]["kpi_status"])
			protection_triggered = bool(kpi_row.iloc[0].get("protection_triggered", False))
			rule_statuses = set(rule_group["status"].astype(str))
			if kpi_status == "ERROR":
				case_status = "REVIEW"
			elif "FAIL" in rule_statuses or kpi_status == "FAIL":
				case_status = "FAIL"
			elif "WARNING" in rule_statuses:
				case_status = "WARNING"
			else:
				case_status = "PASS"
		needs_review = (case_id in review_case_ids) or protection_triggered
		rows.append({"case_id": case_id, "case_status": case_status, "protection_triggered": protection_triggered, "needs_review": needs_review})

	case_df = pd.DataFrame(rows)
	if case_df.empty:
		return case_df
	case_df["severity_rank"] = case_df["case_status"].map({"FAIL": 0, "REVIEW": 1, "WARNING": 2, "PASS": 3}).fillna(99)
	return case_df.sort_values(["severity_rank", "case_id"])


def build_case_level_summary_lines(kpi_df: pd.DataFrame, rule_df: pd.DataFrame, review_df: pd.DataFrame) -> list[str]:
	case_df = summarize_case_statuses(kpi_df, rule_df, review_df)
	if case_df.empty:
		return ["- No case-level summary available"]

	counts = case_df["case_status"].value_counts().reindex(["PASS", "WARNING", "FAIL", "REVIEW"], fill_value=0)
	needs_review_cases = int(case_df["needs_review"].sum())
	lines = [
		f"- total_cases: {len(case_df.index)}",
		f"- pass_cases: {int(counts['PASS'])}",
		f"- warning_cases: {int(counts['WARNING'])}",
		f"- fail_cases: {int(counts['FAIL'])}",
		f"- review_cases: {needs_review_cases}",
		f"- needs_review_cases: {needs_review_cases}",
		f"- review_items: {len(review_df.index)}",
		"",
		"Case-level status distribution:",
	]
	lines.extend(build_markdown_table(["case_status", "case_count"], [[status, int(counts[status])] for status in ["PASS", "WARNING", "FAIL", "REVIEW"]]))
	return lines


def build_kpi_summary_lines(kpi_df: pd.DataFrame) -> list[str]:
	if kpi_df.empty:
		return ["- No KPI rows available"]
	metrics = [
		("efficiency", "Efficiency mean", fmt_percent),
		("vout_ripple_pct", "Ripple mean", fmt_percent),
		("peak_current_a", "Peak current max", fmt_number),
		("max_temp_c", "Max temperature max", fmt_number),
	]
	lines: list[str] = []
	for column, label, formatter in metrics:
		series = pd.to_numeric(kpi_df[column], errors="coerce")
		value = series.max() if column in {"peak_current_a", "max_temp_c"} else series.mean()
		lines.append(f"- {label}: {formatter(value)}")
	return lines


def build_rule_status_lines(rule_df: pd.DataFrame, review_df: pd.DataFrame) -> list[str]:
	lines = build_stat_lines(rule_df["status"])
	lines.append(f"- Review items: {len(review_df.index)}")
	return lines


def build_major_risk_summary_lines(rule_df: pd.DataFrame) -> list[str]:
	if rule_df.empty:
		return ["- No risk data available"]
	risk_map = {
		"Overcurrent risk": "peak_current_a",
		"Temperature risk": "max_temp_c",
		"Protection trigger risk": "protection_triggered",
		"Efficiency risk": "efficiency",
	}
	rows = []
	for risk_name, metric in risk_map.items():
		risk_df = rule_df[(rule_df["metric"] == metric) & (rule_df["status"].isin(["WARNING", "FAIL", "REVIEW"]))]
		if risk_df.empty:
			rows.append([risk_name, 0, "-", "-"])
			continue
		case_ids = sorted(risk_df["case_id"].astype(str).unique())
		representative = risk_df.sort_values(["status", "case_id"]).iloc[0]
		rows.append([
			risk_name,
			len(case_ids),
			case_ids[0],
			f"{representative['metric']} / {representative['status']} / {fmt_value(representative['actual_value'])}",
		])
	return build_markdown_table(["risk_category", "case_count", "representative_case", "representative_detail"], rows)


def compute_exceed_ratio(row: pd.Series) -> float:
	metric = str(row["metric"])
	actual = row["actual_value"]
	warning_threshold = row["warning_threshold"]
	fail_threshold = row["fail_threshold"]
	status = str(row["status"])
	threshold = fail_threshold if status == "FAIL" else warning_threshold
	if pd.isna(actual) or pd.isna(threshold):
		return math.nan
	try:
		actual_value = float(actual)
		threshold_value = float(threshold)
	except Exception:
		return math.nan
	if threshold_value == 0:
		return math.nan
	if metric == "efficiency":
		return max((threshold_value - actual_value) / threshold_value, 0.0)
	return max((actual_value - threshold_value) / threshold_value, 0.0)


def summarize_case_abnormalities(rule_df: pd.DataFrame, kpi_df: pd.DataFrame, cases_df: pd.DataFrame | None, review_df: pd.DataFrame) -> pd.DataFrame:
	if rule_df.empty:
		return pd.DataFrame()
	review_case_ids = set(review_df["case_id"].astype(str)) if not review_df.empty else set()
	case_columns = ["vin_v", "load_kw", "switching_freq_hz", "phase_shift_deg", "dead_time_ns"]
	case_info = cases_df.set_index("case_id") if cases_df is not None and "case_id" in cases_df.columns else pd.DataFrame()
	rows = []
	for case_id, group in rule_df.groupby("case_id", sort=True):
		statuses = set(group["status"].astype(str))
		if "FAIL" in statuses:
			case_status = "FAIL"
		elif "REVIEW" in statuses:
			case_status = "REVIEW"
		elif "WARNING" in statuses:
			case_status = "WARNING"
		else:
			case_status = "PASS"
		failed_metrics = sorted(group.loc[group["status"] == "FAIL", "metric"].astype(str).unique())
		warning_metrics = sorted(group.loc[group["status"] == "WARNING", "metric"].astype(str).unique())
		max_exceed_ratio = group.apply(compute_exceed_ratio, axis=1).max()
		kpi_row = kpi_df[kpi_df["case_id"].astype(str) == case_id]
		if not kpi_row.empty:
			kpi_row = kpi_row.iloc[0]
			protection_triggered = bool(kpi_row.get("protection_triggered", False))
			evidence_file = str(kpi_row.get("evidence_file", group.iloc[0]["evidence_file"]))
		else:
			protection_triggered = False
			evidence_file = str(group.iloc[0]["evidence_file"])
		row = {
			"case_id": case_id,
			"case_status": case_status,
			"needs_review": (case_id in review_case_ids) or protection_triggered,
			"failed_metrics": ", ".join(failed_metrics) if failed_metrics else "-",
			"warning_metrics": ", ".join(warning_metrics) if warning_metrics else "-",
			"max_exceed_ratio": max_exceed_ratio,
			"protection_triggered": protection_triggered,
			"evidence_file": evidence_file,
		}
		for column in case_columns:
			row[column] = case_info.loc[case_id, column] if not case_info.empty and case_id in case_info.index else math.nan
		rows.append(row)
	case_df = pd.DataFrame(rows)
	if case_df.empty:
		return case_df
	case_df["severity_rank"] = case_df["case_status"].map({"FAIL": 0, "REVIEW": 1, "WARNING": 2, "PASS": 3}).fillna(99)
	return case_df.sort_values(["severity_rank", "max_exceed_ratio", "case_id"], ascending=[True, False, True]).head(10)


def build_top_abnormal_lines(rule_df: pd.DataFrame, kpi_df: pd.DataFrame, cases_df: pd.DataFrame | None, review_df: pd.DataFrame) -> list[str]:
	abnormal_df = summarize_case_abnormalities(rule_df, kpi_df, cases_df, review_df)
	if abnormal_df.empty:
		return ["No abnormal cases detected."]
	headers = [
		"case_id",
		"case_status",
		"needs_review",
		"failed_metrics",
		"warning_metrics",
		"max_exceed_ratio",
		"protection_triggered",
		"evidence_file",
		"vin_v",
		"load_kw",
		"switching_freq_hz",
		"phase_shift_deg",
		"dead_time_ns",
	]
	rows = []
	for _, row in abnormal_df.iterrows():
		rows.append([
			row["case_id"],
			row["case_status"],
			str(bool(row["needs_review"])),
			row["failed_metrics"],
			row["warning_metrics"],
			fmt_percent(row["max_exceed_ratio"]),
			str(bool(row["protection_triggered"])),
			row["evidence_file"],
			fmt_number(row["vin_v"]),
			fmt_number(row["load_kw"]),
			fmt_number(row["switching_freq_hz"]),
			fmt_number(row["phase_shift_deg"]),
			fmt_number(row["dead_time_ns"]),
		])
	return build_markdown_table(headers, rows)


def summarize_review_cases(review_df: pd.DataFrame) -> pd.DataFrame:
	if review_df.empty:
		return pd.DataFrame()
	priority = {"FAIL": 0, "REVIEW": 1, "WARNING": 2}
	review_df = review_df.copy()
	review_df["priority_rank"] = review_df["review_level"].map(priority).fillna(99)
	rows = []
	for case_id, group in review_df.groupby("case_id", sort=True):
		group = group.sort_values(["priority_rank", "related_metric"])
		primary = group.iloc[0]
		reasons = "; ".join(sorted(group["review_reason"].astype(str).unique()))
		rows.append({
			"case_id": case_id,
			"review_level": primary["review_level"],
			"review_reason": reasons,
			"related_metric": ", ".join(sorted(group["related_metric"].astype(str).unique())),
			"actual_value": primary["actual_value"],
			"threshold": primary["threshold"],
			"evidence_file": primary["evidence_file"],
		})
	result = pd.DataFrame(rows)
	if result.empty:
		return result
	result["severity_rank"] = result["review_level"].map(priority).fillna(99)
	return result.sort_values(["severity_rank", "case_id"]).head(10)


def build_review_lines(review_df: pd.DataFrame) -> list[str]:
	review_summary = summarize_review_cases(review_df)
	if review_summary.empty:
		return ["No engineer review items generated."]
	return build_markdown_table(
		["case_id", "review_level", "related_metric", "actual_value", "threshold", "evidence_file", "review_reason"],
		[
			[
				row["case_id"],
				row["review_level"],
				row["related_metric"],
				fmt_value(row["actual_value"]),
				fmt_value(row["threshold"]),
				row["evidence_file"],
				row["review_reason"],
			]
			for _, row in review_summary.iterrows()
		],
	)


def build_output_path_lines(output_dir: Path) -> list[str]:
	paths = [
		output_dir / "result_manifest.csv",
		output_dir / "kpi_summary.csv",
		output_dir / "rule_check.csv",
		output_dir / "review_items.csv",
		output_dir / "report.md",
	]
	return [f"- {path}" for path in paths]


def normalize_report_numbers(report_text: str) -> str:
	return re.sub(r"(-?\d+\.\d{3})\d+", r"\1", report_text)


def generate_report(output_dir: str | Path) -> Path:
	output_root = Path(output_dir)
	cases_df = load_case_params(output_root)
	manifest_df = read_required_csv(output_root, "result_manifest.csv")
	kpi_df = read_required_csv(output_root, "kpi_summary.csv")
	rule_df = read_required_csv(output_root, "rule_check.csv")
	review_df = read_required_csv(output_root, "review_items.csv")

	report_lines = [
		"# SST Simulation Sweep Report",
		"",
		"## 1. 测试概览",
		f"- Parsed result files: {len(manifest_df.index)}",
		f"- KPI rows: {len(kpi_df.index)}",
		f"- Rule check rows: {len(rule_df.index)}",
		f"- Review rows: {len(review_df.index)}",
		"",
		"## 2. 参数扫描与 case 数统计",
		*build_case_statistics(output_root, manifest_df),
		"",
		"## 3. Case-Level 汇总",
		*build_case_level_summary_lines(kpi_df, rule_df, review_df),
		"",
		"## 4. 解析状态统计",
		*build_stat_lines(manifest_df["parse_status"]),
		"",
		"## 5. KPI 汇总统计",
		*build_kpi_summary_lines(kpi_df),
		"",
		"## 6. PASS / WARNING / FAIL / REVIEW 统计",
		*build_rule_status_lines(rule_df, review_df),
		"",
		"## 7. 主要风险摘要",
		*build_major_risk_summary_lines(rule_df),
		"",
		"## 8. Top 异常工况",
		*build_top_abnormal_lines(rule_df, kpi_df, cases_df, review_df),
		"",
		"## 9. 工程师复核清单",
		*build_review_lines(review_df),
		"",
		"## 10. 输出文件路径",
		*build_output_path_lines(output_root),
		"",
		"## 11. Mock 仿真免责声明",
		"Mock simulation is only for workflow validation. It is not a real SST physical simulation and must not be used as an engineering conclusion.",
	]

	report_path = output_root / "report.md"
	report_text = "\n".join(report_lines) + "\n"
	report_path.write_text(normalize_report_numbers(report_text), encoding="utf-8")
	return report_path


def parse_args() -> argparse.Namespace:
	parser = argparse.ArgumentParser(description="Generate the SST Markdown report from pipeline outputs.")
	parser.add_argument("--output-dir", required=True, help="Directory containing pipeline output CSV files.")
	return parser.parse_args()


def main() -> None:
	args = parse_args()
	try:
		report_path = generate_report(args.output_dir)
		print(f"Report written to {report_path}")
	except Exception as exc:
		raise SystemExit(f"Report generation failed: {exc}") from exc


if __name__ == "__main__":
	main()
