"""Generate deterministic case matrices from sweep configuration."""

from __future__ import annotations

import argparse
import itertools
import json
from pathlib import Path
from typing import Any

import pandas as pd

from scripts.config_utils import load_and_validate_yaml


PARAMETER_ORDER = [
	"vin_v",
	"load_kw",
	"switching_freq_hz",
	"phase_shift_deg",
	"dead_time_ns",
	"leakage_inductance_uh",
]


def build_case_rows(config: dict[str, Any]) -> list[dict[str, float | str]]:
	parameter_values = [config["parameters"][name] for name in PARAMETER_ORDER]
	rows: list[dict[str, float | str]] = []

	for index, combination in enumerate(itertools.product(*parameter_values), start=1):
		row: dict[str, float | str] = {"case_id": f"CASE_{index:04d}"}
		row.update(dict(zip(PARAMETER_ORDER, combination, strict=True)))
		rows.append(row)

	return rows


def generate_cases(sweep_config_path: str | Path, output_dir: str | Path) -> tuple[Path, Path]:
	config = load_and_validate_yaml(sweep_config_path, "sweep_config.schema.json")
	output_root = Path(output_dir)
	output_root.mkdir(parents=True, exist_ok=True)

	rows = build_case_rows(config)
	cases_path = output_root / "cases.csv"
	meta_path = output_root / "project_meta.json"

	pd.DataFrame(rows, columns=["case_id", *PARAMETER_ORDER]).to_csv(cases_path, index=False)

	project_meta = {
		**config["project"],
		"parameter_units": config["parameter_units"],
		"parameter_order": PARAMETER_ORDER,
		"total_cases": len(rows),
	}
	meta_path.write_text(json.dumps(project_meta, indent=2), encoding="utf-8")
	return cases_path, meta_path


def parse_args() -> argparse.Namespace:
	parser = argparse.ArgumentParser(description="Generate SST sweep cases.")
	parser.add_argument("--sweep-config", required=True, help="Path to the sweep configuration YAML.")
	parser.add_argument("--output-dir", required=True, help="Directory where cases.csv will be written.")
	return parser.parse_args()


def main() -> None:
	args = parse_args()
	cases_path, meta_path = generate_cases(args.sweep_config, args.output_dir)
	print(f"Cases written to {cases_path}")
	print(f"Project metadata written to {meta_path}")


if __name__ == "__main__":
	main()
