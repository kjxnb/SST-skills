import json
import math
from pathlib import Path

import pandas as pd

from scripts.compute_kpis import compute_kpis
from scripts.parse_results import parse_results


def make_project_meta(path: Path, target_vout_v: float = 100.0) -> Path:
    path.write_text(
        json.dumps(
            {
                "name": "kpi_test_project",
                "topology": "DAB",
                "target_vout_v": target_vout_v,
                "sample_rate_hz": 100.0,
                "duration_s": 0.1,
            }
        ),
        encoding="utf-8",
    )
    return path


def make_result_file(case_dir: Path, rows: list[dict[str, object]]) -> Path:
    case_dir.mkdir(parents=True, exist_ok=True)
    result_path = case_dir / "result.csv"
    pd.DataFrame(rows).to_csv(result_path, index=False)
    return result_path


def test_compute_kpis_outputs_expected_fields_and_values(tmp_path: Path):
    results_root = tmp_path / "results"
    rows = []
    vout_values = [110, 104, 102, 101, 100, 99, 101, 100, 101, 102]
    current_values = [180, 190, 200, 210, 220, 230, 240, 250, 260, 255]
    temperature_values = [70, 72, 73, 74, 75, 76, 77, 78, 81, 82]
    for index, vout in enumerate(vout_values):
        rows.append(
            {
                "time_s": index * 0.01,
                "v_out_v": vout,
                "i_out_a": 10,
                "v_bus_v": 400,
                "i_switch_peak_a": current_values[index],
                "p_in_w": 1052.6315789473683,
                "p_out_w": 1000,
                "temperature_c": temperature_values[index],
                "protection_triggered": False,
            }
        )
    make_result_file(results_root / "CASE_OK", rows)
    manifest_path = parse_results(results_root, tmp_path)
    project_meta_path = make_project_meta(tmp_path / "project_meta.json")

    kpi_summary_path = compute_kpis(manifest_path, project_meta_path, tmp_path)
    kpi_df = pd.read_csv(kpi_summary_path)

    assert list(kpi_df.columns) == [
        "case_id",
        "efficiency",
        "vout_mean_v",
        "vout_ripple_pct",
        "overshoot_pct",
        "steady_error_pct",
        "peak_current_a",
        "max_temp_c",
        "protection_triggered",
        "settling_time_s",
        "kpi_status",
        "kpi_message",
        "evidence_file",
    ]
    row = kpi_df.iloc[0]
    assert row["case_id"] == "CASE_OK"
    assert math.isclose(row["efficiency"], 0.95, rel_tol=1e-6)
    assert math.isclose(row["vout_mean_v"], 101.5, rel_tol=1e-6)
    assert math.isclose(row["vout_ripple_pct"], 1.0 / 101.5, rel_tol=1e-6)
    assert math.isclose(row["overshoot_pct"], 0.10, rel_tol=1e-6)
    assert math.isclose(row["steady_error_pct"], 0.015, rel_tol=1e-6)
    assert math.isclose(row["peak_current_a"], 260.0, rel_tol=1e-6)
    assert math.isclose(row["max_temp_c"], 82.0, rel_tol=1e-6)
    assert row["protection_triggered"] in {False, 0}
    assert math.isclose(row["settling_time_s"], 0.02, rel_tol=1e-6)
    assert row["kpi_status"] == "PASS"


def test_compute_kpis_handles_bad_case_without_blocking_good_case(tmp_path: Path):
    results_root = tmp_path / "results"
    good_rows = [
        {
            "time_s": index * 0.01,
            "v_out_v": 100,
            "i_out_a": 10,
            "v_bus_v": 400,
            "i_switch_peak_a": 200,
            "p_in_w": 1000,
            "p_out_w": 950,
            "temperature_c": 70,
            "protection_triggered": False,
        }
        for index in range(10)
    ]
    make_result_file(results_root / "CASE_GOOD", good_rows)
    bad_case_dir = results_root / "CASE_BAD"
    bad_case_dir.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([{"time_s": 0.0, "v_out_v": 100.0}]).to_csv(bad_case_dir / "result.csv", index=False)

    manifest_path = parse_results(results_root, tmp_path)
    project_meta_path = make_project_meta(tmp_path / "project_meta.json")
    kpi_summary_path = compute_kpis(manifest_path, project_meta_path, tmp_path)
    kpi_df = pd.read_csv(kpi_summary_path)

    status_map = {row["case_id"]: row["kpi_status"] for _, row in kpi_df.iterrows()}
    assert status_map["CASE_GOOD"] == "PASS"
    assert status_map["CASE_BAD"] == "ERROR"

