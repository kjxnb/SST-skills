"""Parse result files and enforce required columns."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
from pandas.errors import EmptyDataError

from adapters.mock_adapter import RESULT_COLUMNS


REQUIRED_RESULT_COLUMNS = RESULT_COLUMNS
MANIFEST_COLUMNS = [
	"case_id",
	"result_file",
	"row_count",
	"time_start_s",
	"time_end_s",
	"has_required_columns",
	"parse_status",
	"parse_message",
]


def inspect_result_file(case_id: str, result_file: Path) -> dict[str, object]:
	manifest_row: dict[str, object] = {
		"case_id": case_id,
		"result_file": str(result_file),
		"row_count": 0,
		"time_start_s": None,
		"time_end_s": None,
		"has_required_columns": False,
		"parse_status": "FAIL",
		"parse_message": "Result file not processed.",
	}

	if not result_file.exists():
		manifest_row["parse_message"] = "Result file does not exist."
		return manifest_row

	try:
		result_df = pd.read_csv(result_file)
	except EmptyDataError:
		manifest_row["parse_message"] = "Result file is empty."
		return manifest_row
	except Exception as exc:
		manifest_row["parse_status"] = "ERROR"
		manifest_row["parse_message"] = f"Failed to read result file: {exc}"
		return manifest_row

	manifest_row["row_count"] = int(len(result_df.index))
	if result_df.empty:
		manifest_row["parse_message"] = "Result file has no data rows."
		return manifest_row

	missing_columns = [column for column in REQUIRED_RESULT_COLUMNS if column not in result_df.columns]
	if missing_columns:
		manifest_row["parse_message"] = f"Missing required columns: {', '.join(missing_columns)}"
		return manifest_row

	manifest_row["has_required_columns"] = True
	manifest_row["time_start_s"] = float(result_df["time_s"].iloc[0])
	manifest_row["time_end_s"] = float(result_df["time_s"].iloc[-1])
	manifest_row["parse_status"] = "PASS"
	manifest_row["parse_message"] = "Result file parsed successfully."
	return manifest_row


def parse_results(results_dir: str | Path, output_dir: str | Path) -> Path:
	results_root = Path(results_dir)
	if not results_root.exists():
		raise FileNotFoundError(f"Results directory not found: {results_root}")

	output_root = Path(output_dir)
	output_root.mkdir(parents=True, exist_ok=True)

	manifest_rows: list[dict[str, object]] = []
	case_dirs = sorted(path for path in results_root.iterdir() if path.is_dir())
	for case_dir in case_dirs:
		manifest_rows.append(inspect_result_file(case_dir.name, case_dir / "result.csv"))

	manifest_path = output_root / "result_manifest.csv"
	pd.DataFrame(manifest_rows, columns=MANIFEST_COLUMNS).to_csv(manifest_path, index=False)
	return manifest_path


def parse_args() -> argparse.Namespace:
	parser = argparse.ArgumentParser(description="Parse SST mock result files into a manifest.")
	parser.add_argument("--results-dir", required=True, help="Directory containing per-case result folders.")
	parser.add_argument("--output-dir", required=True, help="Directory where result_manifest.csv will be written.")
	return parser.parse_args()


def main() -> None:
	args = parse_args()
	manifest_path = parse_results(args.results_dir, args.output_dir)
	print(f"Result manifest written to {manifest_path}")


if __name__ == "__main__":
	main()
