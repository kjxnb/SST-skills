from pathlib import Path

import pandas as pd
import pytest
import yaml

from scripts.generate_cases import generate_cases
from scripts.validate_parameters import validate_parameters


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_validate_parameters_all_cases_pass_example_bounds(tmp_path: Path):
    cases_path, _ = generate_cases(PROJECT_ROOT / "examples" / "sweep_config.yaml", tmp_path)

    validated_path, invalid_path = validate_parameters(
        cases_path,
        PROJECT_ROOT / "examples" / "parameter_bounds.yaml",
        tmp_path,
    )

    validated_df = pd.read_csv(validated_path)
    invalid_df = pd.read_csv(invalid_path)

    assert len(validated_df) == 216
    assert invalid_df.empty


def test_validate_parameters_routes_out_of_bounds_case_to_invalid_csv(tmp_path: Path):
    cases_path, _ = generate_cases(PROJECT_ROOT / "examples" / "sweep_config.yaml", tmp_path)
    cases_df = pd.read_csv(cases_path)
    cases_df.loc[0, "vin_v"] = 950
    cases_df.to_csv(cases_path, index=False)

    validated_path, invalid_path = validate_parameters(
        cases_path,
        PROJECT_ROOT / "examples" / "parameter_bounds.yaml",
        tmp_path,
    )

    validated_df = pd.read_csv(validated_path)
    invalid_df = pd.read_csv(invalid_path)

    assert len(validated_df) == 215
    assert len(invalid_df) == 1
    assert "vin_v=950 exceeds max=900" in invalid_df.iloc[0]["invalid_reason"]


def test_validate_parameters_fails_when_boundary_definition_missing(tmp_path: Path):
    cases_path, _ = generate_cases(PROJECT_ROOT / "examples" / "sweep_config.yaml", tmp_path)
    bounds = yaml.safe_load((PROJECT_ROOT / "examples" / "parameter_bounds.yaml").read_text(encoding="utf-8"))
    bounds.pop("vin_v")
    broken_bounds_path = tmp_path / "broken_bounds.yaml"
    broken_bounds_path.write_text(yaml.safe_dump(bounds, sort_keys=False), encoding="utf-8")

    with pytest.raises(Exception, match="vin_v"):
        validate_parameters(cases_path, broken_bounds_path, tmp_path)
