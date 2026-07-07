import json
from pathlib import Path

import pandas as pd

from adapters.mock_adapter import RESULT_COLUMNS
from scripts.generate_cases import generate_cases
from scripts.simulate_sst_mock import simulate_sst_mock
from scripts.validate_parameters import validate_parameters


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_simulate_sst_mock_writes_expected_result_files(tmp_path: Path):
    cases_path, meta_path = generate_cases(PROJECT_ROOT / "examples" / "sweep_config.yaml", tmp_path)
    validated_path, _ = validate_parameters(cases_path, PROJECT_ROOT / "examples" / "parameter_bounds.yaml", tmp_path)

    results_root = simulate_sst_mock(validated_path, meta_path, tmp_path)
    sample_result = pd.read_csv(results_root / "CASE_0001" / "result.csv")

    assert list(sample_result.columns) == RESULT_COLUMNS
    assert len(sample_result) == 1000
    assert (results_root / "CASE_0216" / "result.csv").exists()


def test_simulate_sst_mock_can_generate_protection_triggered_case(tmp_path: Path):
    validated_path = tmp_path / "validated_cases.csv"
    pd.DataFrame(
        [
            {
                "case_id": "CASE_9001",
                "vin_v": 800,
                "load_kw": 200,
                "switching_freq_hz": 10000,
                "phase_shift_deg": 60,
                "dead_time_ns": 500,
                "leakage_inductance_uh": 100,
            }
        ]
    ).to_csv(validated_path, index=False)

    meta_path = tmp_path / "project_meta.json"
    meta_path.write_text(
        json.dumps(
            {
                "name": "protect_case",
                "topology": "DAB",
                "target_vout_v": 800,
                "sample_rate_hz": 10000,
                "duration_s": 0.1,
            }
        ),
        encoding="utf-8",
    )

    results_root = simulate_sst_mock(validated_path, meta_path, tmp_path)
    result_df = pd.read_csv(results_root / "CASE_9001" / "result.csv")

    assert result_df["protection_triggered"].any()
