from pathlib import Path
import subprocess
import sys

from scripts.package_skill import RUNTIME_ROOT_NAME, package_skill


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_package_skill_creates_runtime_dist_bundle():
	dist_root, summary = package_skill(PROJECT_ROOT)

	assert dist_root.exists()
	assert dist_root.name == RUNTIME_ROOT_NAME
	assert summary["reference_files"] > 0
	assert summary["non_empty_reference_files"] > 0
	assert summary["frontmatter_name"] == RUNTIME_ROOT_NAME
	assert summary["frontmatter_description_length"] >= 50
	assert summary["outputs_included"] is False
	assert summary["examples_included"] is False

	required_paths = [
		dist_root / "SKILL.md",
		dist_root / "requirements.txt",
		dist_root / "references",
		dist_root / "schemas",
		dist_root / "scripts",
		dist_root / "adapters",
		dist_root / "templates",
		dist_root / "scripts" / "run_pipeline.py",
	]
	for path in required_paths:
		assert path.exists(), f"Missing runtime path: {path}"
	assert not (dist_root / "examples").exists()


def test_package_skill_include_examples_only_when_explicitly_requested():
	dist_root, summary = package_skill(PROJECT_ROOT, include_examples=True)
	assert summary["examples_included"] is True
	assert summary["required_examples"] == 3
	assert (dist_root / "examples").exists()
	assert (dist_root / "examples" / "sweep_config.yaml").exists()
	assert (dist_root / "examples" / "parameter_bounds.yaml").exists()
	assert (dist_root / "examples" / "kpi_rules.yaml").exists()


def test_package_skill_dist_skill_md_has_valid_frontmatter():
	dist_root, _ = package_skill(PROJECT_ROOT)
	text = (dist_root / "SKILL.md").read_text(encoding="utf-8")
	assert text.startswith("---"), "dist SKILL.md missing YAML frontmatter"
	lines = text.splitlines()
	end = lines.index("---", 1)
	fields: dict[str, str] = {}
	for line in lines[1:end]:
		if ":" in line:
			k, _, v = line.partition(":")
			fields[k.strip()] = v.strip().strip('"')
	assert fields.get("name") == RUNTIME_ROOT_NAME
	assert fields.get("name") == dist_root.name
	assert "description" in fields and len(fields["description"]) >= 50
	assert "](./" in text, "dist SKILL.md missing Markdown resource links"


def test_package_skill_excludes_dev_assets_from_dist():
	dist_root, _ = package_skill(PROJECT_ROOT)
	excluded_paths = [
		dist_root / "tests",
		dist_root / "evals",
		dist_root / "outputs",
		dist_root / ".pytest_cache",
		dist_root / "INTERVIEW_NOTES.md",
		dist_root / "AGENT_INTEGRATION.md",
		dist_root / "AGENT_USAGE.md",
		dist_root / "README.md",
		dist_root / "pyproject.toml",
		dist_root / "SST_Simulation_Report_Skill_Project_Plan.md",
	]
	for path in excluded_paths:
		assert not path.exists(), f"Unexpected dev asset copied: {path}"



def test_runtime_dist_pipeline_runs_independently_and_generates_report():
	dist_root, _ = package_skill(PROJECT_ROOT)
	inputs_root = PROJECT_ROOT / "examples"
	command = [
		sys.executable,
		"scripts/run_pipeline.py",
		"--config",
		str(inputs_root / "sweep_config.yaml"),
		"--bounds",
		str(inputs_root / "parameter_bounds.yaml"),
		"--rules",
		str(inputs_root / "kpi_rules.yaml"),
		"--output-dir",
		"outputs",
		"--clean",
	]
	result = subprocess.run(command, cwd=dist_root, capture_output=True, text=True)

	assert result.returncode == 0, result.stderr
	report_path = dist_root / "outputs" / "report.md"
	assert report_path.exists()
	report_text = report_path.read_text(encoding="utf-8")
	assert "Mock simulation is only for workflow validation." in report_text
	assert not (dist_root / "tests").exists()
	assert not (dist_root / "evals").exists()


def test_runtime_dist_skill_md_contains_examples_input_policy():
	dist_root, _ = package_skill(PROJECT_ROOT)
	skill_text = (dist_root / "SKILL.md").read_text(encoding="utf-8")
	assert "Do not use ./examples" in skill_text
	assert "--allow-examples" in skill_text
	assert "Strict Input Policy (Production Runtime)" in skill_text
