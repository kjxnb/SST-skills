import json
from pathlib import Path

import pandas as pd

from scripts.generate_cases import PARAMETER_ORDER, generate_cases


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_generate_cases_outputs_expected_case_matrix(tmp_path: Path):
    cases_path, meta_path = generate_cases(PROJECT_ROOT / "examples" / "sweep_config.yaml", tmp_path)

    cases_df = pd.read_csv(cases_path)
    meta = json.loads(meta_path.read_text(encoding="utf-8"))

    assert len(cases_df) == 216
    assert list(cases_df.columns) == ["case_id", *PARAMETER_ORDER]
    assert cases_df.iloc[0].to_dict() == {
        "case_id": "CASE_0001",
        "vin_v": 600,
        "load_kw": 50,
        "switching_freq_hz": 20000,
        "phase_shift_deg": 10,
        "dead_time_ns": 100,
        "leakage_inductance_uh": 20,
    }
    assert cases_df.iloc[-1]["case_id"] == "CASE_0216"
    assert meta["name"] == "sst_dab_mock_test"
    assert meta["parameter_order"] == PARAMETER_ORDER
