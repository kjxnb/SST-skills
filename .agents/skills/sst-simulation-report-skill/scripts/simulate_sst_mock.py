"""Generate mock SST time-series results for validated cases."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from adapters.mock_adapter import MockSstAdapter


def simulate_sst_mock(validated_cases_csv: str | Path, project_meta_json: str | Path, output_dir: str | Path) -> Path:
	validated_df = pd.read_csv(validated_cases_csv)
	project_meta = json.loads(Path(project_meta_json).read_text(encoding="utf-8"))
	output_root = Path(output_dir)
	results_root = output_root / "results"
	results_root.mkdir(parents=True, exist_ok=True)

	adapter = MockSstAdapter()

	for _, row in validated_df.iterrows():
		case_id = row["case_id"]
		case_dir = results_root / str(case_id)
		case_dir.mkdir(parents=True, exist_ok=True)
		result_df = adapter.generate_result(row.to_dict(), project_meta)
		result_df.to_csv(case_dir / "result.csv", index=False)

	return results_root


def parse_args() -> argparse.Namespace:
	parser = argparse.ArgumentParser(description="Generate mock SST results for validated cases.")
	parser.add_argument("--validated-cases", required=True, help="Path to validated_cases.csv.")
	parser.add_argument("--project-meta", required=True, help="Path to project_meta.json.")
	parser.add_argument("--output-dir", required=True, help="Directory where results/ will be created.")
	return parser.parse_args()


def main() -> None:
	args = parse_args()
	results_root = simulate_sst_mock(args.validated_cases, args.project_meta, args.output_dir)
	print(f"Mock results written under {results_root}")


if __name__ == "__main__":
	main()
