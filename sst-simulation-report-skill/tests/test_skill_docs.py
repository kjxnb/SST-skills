import json
import re
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _parse_frontmatter(text: str) -> dict[str, str]:
	if not text.startswith("---"):
		return {}
	lines = text.splitlines()
	try:
		end = lines.index("---", 1)
	except ValueError:
		return {}
	result: dict[str, str] = {}
	for line in lines[1:end]:
		if ":" in line:
			k, _, v = line.partition(":")
			result[k.strip()] = v.strip().strip('"')
	return result


def test_skill_md_has_yaml_frontmatter():
	text = (PROJECT_ROOT / "SKILL.md").read_text(encoding="utf-8")
	fm = _parse_frontmatter(text)
	assert fm, "SKILL.md is missing YAML frontmatter"


def test_skill_md_frontmatter_name_is_correct():
	text = (PROJECT_ROOT / "SKILL.md").read_text(encoding="utf-8")
	fm = _parse_frontmatter(text)
	assert fm.get("name") == "sst-simulation-report-skill"


def test_skill_md_frontmatter_description_is_non_empty():
	text = (PROJECT_ROOT / "SKILL.md").read_text(encoding="utf-8")
	fm = _parse_frontmatter(text)
	assert "description" in fm and len(fm["description"]) >= 50


def test_skill_md_contains_markdown_resource_links():
	text = (PROJECT_ROOT / "SKILL.md").read_text(encoding="utf-8")
	assert "](./references/" in text, "Expected Markdown links to references/"
	assert "](./scripts/" in text, "Expected Markdown links to scripts/"


def test_skill_md_contains_required_sections():
	skill_text = (PROJECT_ROOT / "SKILL.md").read_text(encoding="utf-8")
	required_sections = [
		"## Purpose",
		"## Description / Routing Description",
		"## When to Use",
		"## When Not to Use",
		"## Inputs / Preconditions",
		"## Workflow",
		"## Tools / Scripts",
		"## Output Format",
		"## Acceptance Criteria",
		"## Failure Handling",
		"## Safety Rules",
		"## Evaluation Notes",
		"## Known Limitations",
		"## References and When to Consult Them",
	]
	for section in required_sections:
		assert section in skill_text


def test_skill_md_contains_examples_gate_policy_terms():
	skill_text = (PROJECT_ROOT / "SKILL.md").read_text(encoding="utf-8")
	assert "Do not use ./examples" in skill_text
	assert "--allow-examples" in skill_text
	assert "Strict Input Policy (Production Runtime)" in skill_text
	assert "Do not infer missing input paths from workspace files." in skill_text
	assert "Production runtime package does not include examples." in skill_text


def test_reference_files_are_non_empty_and_have_purpose_and_when_to_read():
	reference_files = [
		"references/sst_kpi_definitions.md",
		"references/parameter_boundaries.md",
		"references/safety_rules.md",
		"references/safety_boundaries.md",
		"references/engineer_questions.md",
	]
	for rel_path in reference_files:
		text = (PROJECT_ROOT / rel_path).read_text(encoding="utf-8").strip()
		assert text
		assert "## Purpose" in text
		assert "## When to read" in text


def test_safety_boundaries_contains_required_terms():
	text = (PROJECT_ROOT / "references" / "safety_boundaries.md").read_text(encoding="utf-8").lower()
	assert "golden model" in text
	assert "protection logic" in text
	assert "engineer review" in text


def test_sst_kpi_definitions_contains_required_kpi_terms():
	text = (PROJECT_ROOT / "references" / "sst_kpi_definitions.md").read_text(encoding="utf-8").lower()
	assert "efficiency" in text
	assert "vout_ripple_pct" in text
	assert "protection_triggered" in text


def test_engineer_questions_contains_required_categories():
	text = (PROJECT_ROOT / "references" / "engineer_questions.md").read_text(encoding="utf-8").lower()
	assert "model questions" in text
	assert "parameter questions" in text
	assert "kpi questions" in text
	assert "result format questions" in text
	assert "manual review questions" in text


def test_agent_integration_md_exists():
	assert (PROJECT_ROOT / "AGENT_INTEGRATION.md").exists()


def test_agent_usage_md_contains_dialogue_categories():
	text = (PROJECT_ROOT / "AGENT_USAGE.md").read_text(encoding="utf-8")
	assert "Category 1" in text
	assert "Category 2" in text
	assert "Category 3" in text


def test_trigger_cases_jsonl_is_valid_and_has_required_keys():
	path = PROJECT_ROOT / "evals" / "trigger_cases.jsonl"
	lines = [line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
	assert lines

	rows = [json.loads(line) for line in lines]
	required_keys = {"user_request", "expected_trigger", "category", "expected_behavior", "reason"}
	for row in rows:
		assert required_keys.issubset(row.keys()), f"Missing keys in: {row}"
		assert isinstance(row["user_request"], str) and row["user_request"].strip()
		assert isinstance(row["expected_trigger"], bool)
		assert row["category"] in {"trigger", "not_trigger", "safety_boundary"}
		assert isinstance(row["expected_behavior"], str) and row["expected_behavior"].strip()
		assert isinstance(row["reason"], str) and row["reason"].strip()


def test_trigger_cases_category_counts_meet_requirements():
	path = PROJECT_ROOT / "evals" / "trigger_cases.jsonl"
	rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
	trigger_count = sum(1 for r in rows if r["category"] == "trigger")
	not_trigger_count = sum(1 for r in rows if r["category"] == "not_trigger")
	safety_count = sum(1 for r in rows if r["category"] == "safety_boundary")

	assert trigger_count >= 10, f"Expected >= 10 trigger cases, got {trigger_count}"
	assert not_trigger_count >= 10, f"Expected >= 10 not_trigger cases, got {not_trigger_count}"
	assert safety_count >= 5, f"Expected >= 5 safety_boundary cases, got {safety_count}"


def test_trigger_cases_have_minimum_positive_and_negative_counts():
	path = PROJECT_ROOT / "evals" / "trigger_cases.jsonl"
	rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
	positive = sum(1 for row in rows if row["expected_trigger"] is True)
	negative = sum(1 for row in rows if row["expected_trigger"] is False)

	assert positive >= 10
	assert negative >= 10
