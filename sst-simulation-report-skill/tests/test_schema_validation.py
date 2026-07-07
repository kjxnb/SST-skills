from pathlib import Path

import pytest

from scripts.config_utils import ConfigValidationError, load_and_validate_yaml


PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXAMPLES_DIR = PROJECT_ROOT / "examples"


def test_example_sweep_config_passes_schema_validation():
    payload = load_and_validate_yaml(EXAMPLES_DIR / "sweep_config.yaml", "sweep_config.schema.json")
    assert payload["project"]["name"] == "sst_dab_mock_test"
    assert payload["parameter_units"]["vin_v"] == "V"


def test_example_parameter_bounds_passes_schema_validation():
    payload = load_and_validate_yaml(EXAMPLES_DIR / "parameter_bounds.yaml", "parameter_bounds.schema.json")
    assert payload["vin_v"]["unit"] == "V"


def test_example_kpi_rules_passes_schema_validation():
    payload = load_and_validate_yaml(EXAMPLES_DIR / "kpi_rules.yaml", "kpi_rules.schema.json")
    assert payload["protection_triggered"]["fail_if_true"] is True


def test_sweep_config_missing_parameter_units_fails(tmp_path: Path):
    broken_config = tmp_path / "broken_sweep.yaml"
    broken_config.write_text(
        "project:\n"
        "  name: demo\n"
        "  topology: DAB\n"
        "  target_vout_v: 800\n"
        "  sample_rate_hz: 10000\n"
        "  duration_s: 0.1\n"
        "parameters:\n"
        "  vin_v: [600]\n"
        "  load_kw: [50]\n"
        "  switching_freq_hz: [20000]\n"
        "  phase_shift_deg: [10]\n"
        "  dead_time_ns: [100]\n"
        "  leakage_inductance_uh: [20]\n",
        encoding="utf-8",
    )

    with pytest.raises(ConfigValidationError, match="parameter_units"):
        load_and_validate_yaml(broken_config, "sweep_config.schema.json")


def test_parameter_bounds_missing_unit_fails(tmp_path: Path):
    broken_bounds = tmp_path / "broken_bounds.yaml"
    broken_bounds.write_text(
        "vin_v:\n"
        "  min: 500\n"
        "  max: 900\n",
        encoding="utf-8",
    )

    with pytest.raises(ConfigValidationError, match="unit"):
        load_and_validate_yaml(broken_bounds, "parameter_bounds.schema.json")


def test_kpi_rules_missing_protection_rule_fails(tmp_path: Path):
    broken_rules = tmp_path / "broken_rules.yaml"
    broken_rules.write_text(
        "efficiency:\n"
        "  warning_below: 0.965\n"
        "  fail_below: 0.95\n",
        encoding="utf-8",
    )

    with pytest.raises(ConfigValidationError, match="protection_triggered"):
        load_and_validate_yaml(broken_rules, "kpi_rules.schema.json")
