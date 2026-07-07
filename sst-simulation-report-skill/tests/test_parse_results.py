from pathlib import Path

import pandas as pd

from adapters.mock_adapter import RESULT_COLUMNS
from scripts.generate_cases import generate_cases
from scripts.parse_results import parse_results
from scripts.simulate_sst_mock import simulate_sst_mock
from scripts.validate_parameters import validate_parameters


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_parse_results_reads_normal_result_files(tmp_path: Path):
	cases_path, meta_path = generate_cases(PROJECT_ROOT / "examples" / "sweep_config.yaml", tmp_path)
	validated_path, _ = validate_parameters(cases_path, PROJECT_ROOT / "examples" / "parameter_bounds.yaml", tmp_path)
	results_root = simulate_sst_mock(validated_path, meta_path, tmp_path)

	manifest_path = parse_results(results_root, tmp_path)
	manifest_df = pd.read_csv(manifest_path)

	assert len(manifest_df) == 216
	assert set(manifest_df["parse_status"]) == {"PASS"}
	assert set(manifest_df["has_required_columns"]) == {True}


def test_parse_results_marks_missing_required_columns_as_fail(tmp_path: Path):
	results_root = tmp_path / "results"
	case_dir = results_root / "CASE_BAD"
	case_dir.mkdir(parents=True, exist_ok=True)
	pd.DataFrame(
		[
			{
				"time_s": 0.0,
				"v_out_v": 100.0,
				"i_out_a": 10.0,
				"v_bus_v": 400.0,
				"i_switch_peak_a": 200.0,
				"p_out_w": 950.0,
				"temperature_c": 75.0,
				"protection_triggered": False,
			}
		]
	).to_csv(case_dir / "result.csv", index=False)

	manifest_path = parse_results(results_root, tmp_path)
	manifest_df = pd.read_csv(manifest_path)
	row = manifest_df.iloc[0]

	assert row["case_id"] == "CASE_BAD"
	assert row["parse_status"] == "FAIL"
	assert row["has_required_columns"] in {False, 0}
	assert "Missing required columns" in row["parse_message"]
