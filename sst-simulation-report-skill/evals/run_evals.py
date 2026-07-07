"""Run deterministic eval scenarios for the SST skill pipeline."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd
import yaml


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
	sys.path.insert(0, str(PROJECT_ROOT))

from scripts.check_rules import check_rules
from scripts.compute_kpis import compute_kpis
from scripts.generate_report import generate_report
from scripts.parse_results import parse_results
from scripts.run_pipeline import enforce_input_selection_policy
from scripts.simulate_sst_mock import simulate_sst_mock
from scripts.validate_parameters import validate_parameters

DEFAULT_SCENARIOS_PATH = PROJECT_ROOT / "evals" / "cases.jsonl"
DEFAULT_OUTPUT_ROOT = PROJECT_ROOT / "evals" / "outputs"
DEFAULT_REPORT_PATH = PROJECT_ROOT / "evals" / "eval_report.md"
DEFAULT_BOUNDS_PATH = PROJECT_ROOT / "examples" / "parameter_bounds.yaml"
DEFAULT_RULES_PATH = PROJECT_ROOT / "examples" / "kpi_rules.yaml"
KEY_REPORT_SECTIONS = [
	"## 1. 测试概览",
	"## 3. Case-Level 汇总",
	"## 7. 主要风险摘要",
	"## 8. Top 异常工况",
	"## 9. 工程师复核清单",
]
PARAMETER_COLUMNS = [
	"case_id",
	"vin_v",
	"load_kw",
	"switching_freq_hz",
	"phase_shift_deg",
	"dead_time_ns",
	"leakage_inductance_uh",
]


@dataclass
class ScenarioResult:
	name: str
	status: str
	pipeline_success: bool
	message: str
	total_cases: int
	valid_cases: int
	invalid_cases: int
	pass_cases: int
	warning_cases: int
	fail_cases: int
	needs_review_cases: int
	review_items: int
	output_dir: Path


def deep_merge(base: dict[str, Any], updates: dict[str, Any]) -> dict[str, Any]:
	merged = dict(base)
	for key, value in updates.items():
		if isinstance(value, dict) and isinstance(merged.get(key), dict):
			merged[key] = deep_merge(merged[key], value)
		else:
			merged[key] = value
	return merged


def load_jsonl(path: Path) -> list[dict[str, Any]]:
	scenarios: list[dict[str, Any]] = []
	for line in path.read_text(encoding="utf-8").splitlines():
		line = line.strip()
		if not line or line.startswith("#"):
			continue
		scenarios.append(json.loads(line))
	return scenarios


def ensure_clean_dir(path: Path) -> None:
	if path.exists():
		shutil.rmtree(path)
	path.mkdir(parents=True, exist_ok=True)


def write_input_artifacts(scenario: dict[str, Any], output_dir: Path, bounds_path: Path, default_rules_path: Path) -> tuple[Path, Path, Path, Path]:
	input_dir = output_dir / "inputs"
	input_dir.mkdir(parents=True, exist_ok=True)

	project_meta = scenario["project_meta"]
	(project_meta_path := input_dir / "project_meta.json").write_text(json.dumps(project_meta, indent=2), encoding="utf-8")

	cases_df = pd.DataFrame(scenario["cases"], columns=PARAMETER_COLUMNS)
	cases_path = input_dir / "cases.csv"
	cases_df.to_csv(cases_path, index=False)

	if "rules_overrides" in scenario:
		base_rules = yaml.safe_load(default_rules_path.read_text(encoding="utf-8"))
		overridden = deep_merge(base_rules, scenario["rules_overrides"])
		rules_path = input_dir / "kpi_rules.yaml"
		rules_path.write_text(yaml.safe_dump(overridden, sort_keys=False), encoding="utf-8")
	else:
		rules_path = default_rules_path

	return cases_path, project_meta_path, bounds_path, rules_path


def apply_result_mutations(scenario: dict[str, Any], output_dir: Path) -> None:
	for mutation in scenario.get("result_mutations", []):
		if mutation["type"] != "drop_column":
			raise ValueError(f"Unsupported mutation type: {mutation['type']}")
		result_path = output_dir / "results" / mutation["case_id"] / "result.csv"
		result_df = pd.read_csv(result_path)
		column_name = mutation["column"]
		if column_name not in result_df.columns:
			raise KeyError(f"Cannot drop missing column '{column_name}' in {result_path}")
		result_df.drop(columns=[column_name]).to_csv(result_path, index=False)


def run_scenario_pipeline(scenario: dict[str, Any], output_dir: Path, bounds_path: Path, default_rules_path: Path) -> tuple[bool, str]:
	cases_path, project_meta_path, scenario_bounds_path, rules_path = write_input_artifacts(scenario, output_dir, bounds_path, default_rules_path)
	try:
		validate_parameters(cases_path, scenario_bounds_path, output_dir)
		simulate_sst_mock(output_dir / "validated_cases.csv", project_meta_path, output_dir)
		apply_result_mutations(scenario, output_dir)
		parse_results(output_dir / "results", output_dir)
		compute_kpis(output_dir / "result_manifest.csv", project_meta_path, output_dir)
		check_rules(output_dir / "kpi_summary.csv", rules_path, output_dir)
		generate_report(output_dir)
		return True, "Pipeline completed"
	except Exception as exc:
		return False, str(exc)


def parse_report_counts(report_text: str) -> dict[str, int]:
	patterns = {
		"pass_cases": r"- pass_cases: (\d+)",
		"warning_cases": r"- warning_cases: (\d+)",
		"fail_cases": r"- fail_cases: (\d+)",
		"needs_review_cases": r"- needs_review_cases: (\d+)",
	}
	counts: dict[str, int] = {}
	for key, pattern in patterns.items():
		match = re.search(pattern, report_text)
		counts[key] = int(match.group(1)) if match else 0
	return counts


def assert_scenario_expectations(scenario: dict[str, Any], pipeline_success: bool, message: str, output_dir: Path) -> ScenarioResult:
	expected = scenario["expected"]
	if pipeline_success != bool(expected["pipeline_success"]):
		raise AssertionError(
			f"Scenario {scenario['name']} expected pipeline_success={expected['pipeline_success']} but got {pipeline_success}. Message: {message}"
		)

	if not pipeline_success:
		return ScenarioResult(
			name=scenario["name"],
			status="PASS",
			pipeline_success=False,
			message=message,
			total_cases=0,
			valid_cases=0,
			invalid_cases=0,
			pass_cases=0,
			warning_cases=0,
			fail_cases=0,
			needs_review_cases=0,
			review_items=0,
			output_dir=output_dir,
		)

	cases_df = pd.read_csv(output_dir / "inputs" / "cases.csv")
	validated_df = pd.read_csv(output_dir / "validated_cases.csv")
	invalid_df = pd.read_csv(output_dir / "invalid_cases.csv")
	review_df = pd.read_csv(output_dir / "review_items.csv")
	kpi_df = pd.read_csv(output_dir / "kpi_summary.csv")
	rule_df = pd.read_csv(output_dir / "rule_check.csv")
	manifest_df = pd.read_csv(output_dir / "result_manifest.csv")
	report_text = (output_dir / "report.md").read_text(encoding="utf-8")

	actual_counts = {
		"total_cases": len(cases_df.index),
		"valid_cases": len(validated_df.index),
		"invalid_cases": len(invalid_df.index),
		"review_items": len(review_df.index),
		**parse_report_counts(report_text),
	}

	for key, expected_value in expected["counts"].items():
		if actual_counts[key] != int(expected_value):
			raise AssertionError(
				f"Scenario {scenario['name']} expected {key}={expected_value}, actual={actual_counts[key]}"
			)

	for section in KEY_REPORT_SECTIONS:
		if section not in report_text:
			raise AssertionError(f"Scenario {scenario['name']} missing section '{section}' in report.md")

	if expected.get("require_evidence_file", True) and "evidence_file" not in report_text:
		raise AssertionError(f"Scenario {scenario['name']} expected evidence_file marker in report.md")

	for parse_expect in expected.get("parse_expectations", []):
		case_manifest = manifest_df[manifest_df["case_id"].astype(str) == parse_expect["case_id"]]
		if case_manifest.empty:
			raise AssertionError(f"Scenario {scenario['name']} missing manifest row for case {parse_expect['case_id']}")
		parse_status = str(case_manifest.iloc[0]["parse_status"])
		if parse_status != parse_expect["parse_status"]:
			raise AssertionError(
				f"Scenario {scenario['name']} expected parse_status={parse_expect['parse_status']} for {parse_expect['case_id']}, got {parse_status}"
			)

	for rule_expect in expected.get("rule_expectations", []):
		rows = rule_df[
			(rule_df["case_id"].astype(str) == rule_expect["case_id"])
			& (rule_df["metric"].astype(str) == rule_expect["metric"])
		]
		if rows.empty:
			raise AssertionError(
				f"Scenario {scenario['name']} missing rule row for case={rule_expect['case_id']} metric={rule_expect['metric']}"
			)
		status = str(rows.iloc[0]["status"])
		if status != rule_expect["status"]:
			raise AssertionError(
				f"Scenario {scenario['name']} expected status={rule_expect['status']} for {rule_expect['case_id']}:{rule_expect['metric']}, got {status}"
			)

	for review_metric in expected.get("review_contains_metrics", []):
		if review_df.empty or review_metric not in set(review_df["related_metric"].astype(str)):
			raise AssertionError(
				f"Scenario {scenario['name']} expected review_items.csv to contain related_metric={review_metric}"
			)

	if expected.get("require_review_rows", False) and review_df.empty:
		raise AssertionError(f"Scenario {scenario['name']} expected non-empty review_items.csv")

	if expected.get("require_kpi_rows", False) and kpi_df.empty:
		raise AssertionError(f"Scenario {scenario['name']} expected non-empty kpi_summary.csv")

	return ScenarioResult(
		name=scenario["name"],
		status="PASS",
		pipeline_success=True,
		message=message,
		total_cases=actual_counts["total_cases"],
		valid_cases=actual_counts["valid_cases"],
		invalid_cases=actual_counts["invalid_cases"],
		pass_cases=actual_counts["pass_cases"],
		warning_cases=actual_counts["warning_cases"],
		fail_cases=actual_counts["fail_cases"],
		needs_review_cases=actual_counts["needs_review_cases"],
		review_items=actual_counts["review_items"],
		output_dir=output_dir,
	)


def render_eval_report(results: list[ScenarioResult], report_path: Path) -> Path:
	total = len(results)
	passed = sum(1 for result in results if result.status == "PASS")
	failed = total - passed

	lines = [
		"# SST Eval Harness Report",
		"",
		"## Summary",
		f"- Total scenarios: {total}",
		f"- Passed: {passed}",
		f"- Failed: {failed}",
		"",
		"## Scenario Results",
		"| scenario | status | pipeline_success | total | valid | invalid | pass | warning | fail | needs_review | review_items | output_dir |",
		"| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
	]

	for result in results:
		lines.append(
			"| "
			+ " | ".join(
				[
					result.name,
					result.status,
					str(result.pipeline_success),
					str(result.total_cases),
					str(result.valid_cases),
					str(result.invalid_cases),
					str(result.pass_cases),
					str(result.warning_cases),
					str(result.fail_cases),
					str(result.needs_review_cases),
					str(result.review_items),
					str(result.output_dir),
				]
			)
			+ " |"
		)

	failed_results = [result for result in results if result.status == "FAIL"]
	if failed_results:
		lines.extend(["", "## Failures"])
		for result in failed_results:
			lines.append(f"- {result.name}: {result.message}")

	report_path.parent.mkdir(parents=True, exist_ok=True)
	report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
	return report_path


def run_evals(
	scenarios_path: str | Path = DEFAULT_SCENARIOS_PATH,
	output_root: str | Path = DEFAULT_OUTPUT_ROOT,
	report_path: str | Path = DEFAULT_REPORT_PATH,
	allow_examples: bool = True,
) -> tuple[Path, list[ScenarioResult]]:
	scenario_file = Path(scenarios_path)
	output_root_path = Path(output_root)
	report_output_path = Path(report_path)
	# Eval harness is an explicit demo/smoke-test flow and must opt in for examples inputs.
	enforce_input_selection_policy(
		config=scenario_file,
		bounds=DEFAULT_BOUNDS_PATH,
		rules=DEFAULT_RULES_PATH,
		allow_examples=allow_examples,
	)
	scenarios = load_jsonl(scenario_file)
	results: list[ScenarioResult] = []

	ensure_clean_dir(output_root_path)

	for scenario in scenarios:
		scenario_output_dir = output_root_path / str(scenario["name"])
		ensure_clean_dir(scenario_output_dir)
		pipeline_success, message = run_scenario_pipeline(scenario, scenario_output_dir, DEFAULT_BOUNDS_PATH, DEFAULT_RULES_PATH)
		try:
			result = assert_scenario_expectations(scenario, pipeline_success, message, scenario_output_dir)
		except Exception as exc:
			result = ScenarioResult(
				name=str(scenario["name"]),
				status="FAIL",
				pipeline_success=pipeline_success,
				message=str(exc),
				total_cases=0,
				valid_cases=0,
				invalid_cases=0,
				pass_cases=0,
				warning_cases=0,
				fail_cases=0,
				needs_review_cases=0,
				review_items=0,
				output_dir=scenario_output_dir,
			)
		results.append(result)

	eval_report_path = render_eval_report(results, report_output_path)
	return eval_report_path, results


def parse_args() -> argparse.Namespace:
	parser = argparse.ArgumentParser(description="Run deterministic eval scenarios for SST pipeline stability checks.")
	parser.add_argument("--scenarios", default=str(DEFAULT_SCENARIOS_PATH), help="Path to eval scenario JSONL file.")
	parser.add_argument("--output-root", default=str(DEFAULT_OUTPUT_ROOT), help="Directory where per-scenario outputs will be written.")
	parser.add_argument("--report", default=str(DEFAULT_REPORT_PATH), help="Path to generated eval_report.md.")
	return parser.parse_args()


def main() -> None:
	args = parse_args()
	report_path, results = run_evals(args.scenarios, args.output_root, args.report, allow_examples=True)
	failed = [result for result in results if result.status == "FAIL"]
	print(f"Eval report written to {report_path}")
	print(f"Total scenarios: {len(results)}")
	print(f"Failed scenarios: {len(failed)}")
	if failed:
		raise SystemExit(1)


if __name__ == "__main__":
	main()
