"""Run the SST simulation report pipeline end to end."""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
	sys.path.insert(0, str(PROJECT_ROOT))

from scripts.check_rules import check_rules
from scripts.compute_kpis import compute_kpis
from scripts.generate_cases import generate_cases
from scripts.generate_report import generate_report
from scripts.parse_results import parse_results
from scripts.simulate_sst_mock import simulate_sst_mock
from scripts.validate_parameters import validate_parameters


def clean_output_dir(output_dir: Path) -> None:
	if output_dir.exists():
		shutil.rmtree(output_dir)
	output_dir.mkdir(parents=True, exist_ok=True)


def build_summary(output_dir: Path) -> dict[str, object]:
	cases_df = pd.read_csv(output_dir / "cases.csv")
	validated_df = pd.read_csv(output_dir / "validated_cases.csv")
	invalid_df = pd.read_csv(output_dir / "invalid_cases.csv")
	rule_df = pd.read_csv(output_dir / "rule_check.csv")
	review_df = pd.read_csv(output_dir / "review_items.csv")

	return {
		"total_cases": len(cases_df.index),
		"valid_cases": len(validated_df.index),
		"invalid_cases": len(invalid_df.index),
		"warnings": int((rule_df["status"] == "WARNING").sum()),
		"failures": int((rule_df["status"] == "FAIL").sum()),
		"review_items": len(review_df.index),
		"report_path": str(output_dir / "report.md"),
	}


def run_pipeline(config: str | Path, bounds: str | Path, rules: str | Path, output_dir: str | Path, clean: bool = False) -> dict[str, object]:
	output_root = Path(output_dir)
	if clean:
		clean_output_dir(output_root)
	else:
		output_root.mkdir(parents=True, exist_ok=True)

	steps = [
		("generate_cases", lambda: generate_cases(config, output_root)),
		("validate_parameters", lambda: validate_parameters(output_root / "cases.csv", bounds, output_root)),
		("simulate_sst_mock", lambda: simulate_sst_mock(output_root / "validated_cases.csv", output_root / "project_meta.json", output_root)),
		("parse_results", lambda: parse_results(output_root / "results", output_root)),
		("compute_kpis", lambda: compute_kpis(output_root / "result_manifest.csv", output_root / "project_meta.json", output_root)),
		("check_rules", lambda: check_rules(output_root / "kpi_summary.csv", rules, output_root)),
		("generate_report", lambda: generate_report(output_root)),
	]

	for step_name, step_action in steps:
		try:
			step_action()
		except Exception as exc:
			raise RuntimeError(f"Pipeline failed at step '{step_name}': {exc}") from exc

	return build_summary(output_root)


def parse_args() -> argparse.Namespace:
	parser = argparse.ArgumentParser(description="Run the SST Simulation Report pipeline end to end.")
	parser.add_argument("--config", required=True, help="Path to the sweep configuration YAML.")
	parser.add_argument("--bounds", required=True, help="Path to the parameter bounds YAML.")
	parser.add_argument("--rules", required=True, help="Path to the KPI rules YAML.")
	parser.add_argument("--output-dir", required=True, help="Directory where all outputs will be written.")
	parser.add_argument("--clean", action="store_true", help="Delete the output directory before running the pipeline.")
	return parser.parse_args()


def main() -> None:
	args = parse_args()
	try:
		summary = run_pipeline(args.config, args.bounds, args.rules, args.output_dir, clean=args.clean)
		print(f"Total cases: {summary['total_cases']}")
		print(f"Valid cases: {summary['valid_cases']}")
		print(f"Invalid cases: {summary['invalid_cases']}")
		print(f"Warnings: {summary['warnings']}")
		print(f"Failures: {summary['failures']}")
		print(f"Review items: {summary['review_items']}")
		print(f"Report path: {summary['report_path']}")
	except Exception as exc:
		raise SystemExit(str(exc)) from exc


if __name__ == "__main__":
	main()
