from pathlib import Path
import subprocess
import sys
import shutil

import pytest

from scripts.run_pipeline import EXAMPLES_POLICY_ERROR, MISSING_INPUTS_PREFIX, run_pipeline


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_run_pipeline_examples_require_allow_examples(tmp_path: Path):
	with pytest.raises(ValueError, match="Example inputs require explicit --allow-examples"):
		run_pipeline(
			PROJECT_ROOT / "examples" / "sweep_config.yaml",
			PROJECT_ROOT / "examples" / "parameter_bounds.yaml",
			PROJECT_ROOT / "examples" / "kpi_rules.yaml",
			tmp_path,
			clean=True,
		)


def test_run_pipeline_executes_end_to_end_with_allow_examples(tmp_path: Path):
	summary = run_pipeline(
		PROJECT_ROOT / "examples" / "sweep_config.yaml",
		PROJECT_ROOT / "examples" / "parameter_bounds.yaml",
		PROJECT_ROOT / "examples" / "kpi_rules.yaml",
		tmp_path,
		clean=True,
		allow_examples=True,
	)

	assert summary["total_cases"] == 216
	assert summary["valid_cases"] == 216
	assert summary["invalid_cases"] == 0
	assert Path(summary["report_path"]).exists()
	assert (tmp_path / "report.md").exists()


def test_run_pipeline_non_examples_paths_do_not_require_allow_examples(tmp_path: Path):
	test_inputs_dir = tmp_path / "inputs"
	test_inputs_dir.mkdir(parents=True, exist_ok=True)
	shutil.copy2(PROJECT_ROOT / "examples" / "sweep_config.yaml", test_inputs_dir / "sweep_config.yaml")
	shutil.copy2(PROJECT_ROOT / "examples" / "parameter_bounds.yaml", test_inputs_dir / "parameter_bounds.yaml")
	shutil.copy2(PROJECT_ROOT / "examples" / "kpi_rules.yaml", test_inputs_dir / "kpi_rules.yaml")

	summary = run_pipeline(
		test_inputs_dir / "sweep_config.yaml",
		test_inputs_dir / "parameter_bounds.yaml",
		test_inputs_dir / "kpi_rules.yaml",
		tmp_path / "outputs",
		clean=True,
	)

	assert summary["total_cases"] == 216
	assert Path(summary["report_path"]).exists()


def test_run_pipeline_fails_clearly_when_non_example_input_file_missing(tmp_path: Path):
	with pytest.raises(ValueError, match="Missing required inputs"):
		run_pipeline(
			tmp_path / "missing_config.yaml",
			PROJECT_ROOT / "examples" / "parameter_bounds.yaml",
			PROJECT_ROOT / "examples" / "kpi_rules.yaml",
			tmp_path,
			clean=True,
			allow_examples=True,
		)


def test_run_pipeline_fails_when_required_arg_is_blank(tmp_path: Path):
	with pytest.raises(ValueError, match=MISSING_INPUTS_PREFIX):
		run_pipeline(
			"",
			PROJECT_ROOT / "examples" / "parameter_bounds.yaml",
			PROJECT_ROOT / "examples" / "kpi_rules.yaml",
			tmp_path,
			clean=True,
			allow_examples=True,
		)


def test_run_pipeline_cli_with_examples_without_allow_examples_fails(tmp_path: Path):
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

	assert result.returncode != 0
	assert EXAMPLES_POLICY_ERROR in (result.stderr + result.stdout)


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
		"--allow-examples",
	]
	result = subprocess.run(command, cwd=PROJECT_ROOT, capture_output=True, text=True)

	assert result.returncode == 0, result.stderr
	assert "Total cases:" in result.stdout
	assert (tmp_path / "report.md").exists()
