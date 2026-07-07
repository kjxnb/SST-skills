"""Shared config loading and schema validation helpers."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml
from jsonschema import Draft202012Validator


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = PROJECT_ROOT / "schemas"


class ConfigValidationError(ValueError):
    """Raised when a config file fails schema validation."""


def load_yaml(path: str | Path) -> Any:
    config_path = Path(path)
    with config_path.open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def load_json(path: str | Path) -> Any:
    json_path = Path(path)
    with json_path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def load_schema(schema_name: str) -> dict[str, Any]:
    schema_path = SCHEMA_DIR / schema_name
    if not schema_path.exists():
        raise FileNotFoundError(f"Schema file not found: {schema_path}")
    return load_json(schema_path)


def validate_payload(payload: Any, schema: dict[str, Any], source_name: str) -> Any:
    validator = Draft202012Validator(schema)
    errors = sorted(validator.iter_errors(payload), key=lambda item: list(item.path))
    if errors:
        details = "; ".join(
            f"{'/'.join(str(part) for part in error.path) or '<root>'}: {error.message}"
            for error in errors
        )
        raise ConfigValidationError(f"Schema validation failed for {source_name}: {details}")
    return payload


def load_and_validate_yaml(path: str | Path, schema_name: str) -> Any:
    payload = load_yaml(path)
    schema = load_schema(schema_name)
    return validate_payload(payload, schema, str(path))
