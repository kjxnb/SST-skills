from pathlib import Path
import subprocess
import sys

import pytest

from scripts.run_pipeline import run_pipeline


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_run_pipeline_executes_end_to_end(tmp_path: Path):
	summary = run_pipeline(
		PROJECT_ROOT / "examples" / "sweep_config.yaml",
		PROJECT_ROOT / "examples" / "parameter_bounds.yaml",
		PROJECT_ROOT / "examples" / "kpi_rules.yaml",
		tmp_path,
		clean=True,
	)

	assert summary["total_cases"] == 216
	assert summary["valid_cases"] == 216
	assert summary["invalid_cases"] == 0
	assert Path(summary["report_path"]).exists()
	assert (tmp_path / "report.md").exists()


def test_run_pipeline_fails_clearly_when_input_file_missing(tmp_path: Path):
	with pytest.raises(RuntimeError, match="generate_cases"):
		run_pipeline(
			PROJECT_ROOT / "examples" / "missing_config.yaml",
			PROJECT_ROOT / "examples" / "parameter_bounds.yaml",
			PROJECT_ROOT / "examples" / "kpi_rules.yaml",
			tmp_path,
			clean=True,
		)


def test_run_pipeline_cli_entrypoint_executes_without_import_error(tmp_path: Path):
	command = [
		sys.executable,
		"scripts/run_pipeline.py",
		"--config",
		"examples/sweep_config.yaml",
		"--bounds",
		"examples/parameter_bounds.yaml",
		"--rules",
		"examples/kpi_rules.yaml",
		"--output-dir",
		str(tmp_path),
		"--clean",
	]
	result = subprocess.run(command, cwd=PROJECT_ROOT, capture_output=True, text=True)

	assert result.returncode == 0, result.stderr
	assert "Total cases:" in result.stdout
	assert (tmp_path / "report.md").exists()
