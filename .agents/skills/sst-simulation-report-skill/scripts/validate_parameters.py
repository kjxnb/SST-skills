"""Validate generated cases against parameter boundaries."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from scripts.config_utils import load_and_validate_yaml
from scripts.generate_cases import PARAMETER_ORDER


def validate_case_row(row: pd.Series, bounds: dict[str, dict[str, float | str]]) -> str | None:
	reasons: list[str] = []

	for parameter_name in PARAMETER_ORDER:
		if parameter_name not in bounds:
			raise KeyError(f"Missing boundary definition for parameter: {parameter_name}")

		value = row[parameter_name]
		parameter_bounds = bounds[parameter_name]
		minimum = parameter_bounds["min"]
		maximum = parameter_bounds["max"]

		if value < minimum:
			reasons.append(f"{parameter_name}={value} below min={minimum}")
		if value > maximum:
			reasons.append(f"{parameter_name}={value} exceeds max={maximum}")

	return "; ".join(reasons) if reasons else None


def validate_parameters(cases_csv_path: str | Path, parameter_bounds_path: str | Path, output_dir: str | Path) -> tuple[Path, Path]:
	bounds = load_and_validate_yaml(parameter_bounds_path, "parameter_bounds.schema.json")
	cases_df = pd.read_csv(cases_csv_path)
	output_root = Path(output_dir)
	output_root.mkdir(parents=True, exist_ok=True)

	invalid_rows: list[dict[str, object]] = []
	valid_rows: list[dict[str, object]] = []

	for _, row in cases_df.iterrows():
		invalid_reason = validate_case_row(row, bounds)
		row_dict = row.to_dict()
		if invalid_reason:
			invalid_rows.append({**row_dict, "invalid_reason": invalid_reason})
		else:
			valid_rows.append(row_dict)

	validated_path = output_root / "validated_cases.csv"
	invalid_path = output_root / "invalid_cases.csv"

	pd.DataFrame(valid_rows, columns=cases_df.columns).to_csv(validated_path, index=False)
	pd.DataFrame(invalid_rows, columns=[*cases_df.columns, "invalid_reason"]).to_csv(invalid_path, index=False)
	return validated_path, invalid_path


def parse_args() -> argparse.Namespace:
	parser = argparse.ArgumentParser(description="Validate SST cases against parameter boundaries.")
	parser.add_argument("--cases-csv", required=True, help="Path to generated cases.csv.")
	parser.add_argument("--parameter-bounds", required=True, help="Path to parameter boundary YAML.")
	parser.add_argument("--output-dir", required=True, help="Directory where validation outputs will be written.")
	return parser.parse_args()


def main() -> None:
	args = parse_args()
	validated_path, invalid_path = validate_parameters(args.cases_csv, args.parameter_bounds, args.output_dir)
	print(f"Validated cases written to {validated_path}")
	print(f"Invalid cases written to {invalid_path}")


if __name__ == "__main__":
	main()
