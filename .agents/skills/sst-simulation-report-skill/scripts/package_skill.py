"""Build a runtime-only SST skill package under dist/."""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path


RUNTIME_ROOT_NAME = "sst-simulation-report-skill"
PRODUCTION_RUNTIME_ROOT_ITEMS = [
	"SKILL.md",
	"requirements.txt",
	"references",
	"schemas",
	"scripts",
	"adapters",
	"templates",
]
REQUIRED_EXAMPLE_FILES = [
	"sweep_config.yaml",
	"parameter_bounds.yaml",
	"kpi_rules.yaml",
]


def _ignore_common_temp_files(_: str, names: list[str]) -> set[str]:
	ignored = {"__pycache__", ".pytest_cache"}
	ignored.update({name for name in names if name.endswith(".pyc")})
	return ignored


def _copy_item(project_root: Path, dist_root: Path, item: str) -> None:
	source = project_root / item
	target = dist_root / item
	if not source.exists():
		raise FileNotFoundError(f"Missing runtime item: {source}")
	if source.is_dir():
		shutil.copytree(source, target, ignore=_ignore_common_temp_files)
	else:
		shutil.copy2(source, target)


def _parse_frontmatter(skill_text: str) -> dict[str, str]:
	"""Extract YAML frontmatter fields from SKILL.md text (key: value only)."""
	if not skill_text.startswith("---"):
		return {}
	lines = skill_text.splitlines()
	try:
		end_index = lines.index("---", 1)
	except ValueError:
		return {}
	frontmatter: dict[str, str] = {}
	for line in lines[1:end_index]:
		if ":" in line:
			key, _, value = line.partition(":")
			frontmatter[key.strip()] = value.strip().strip('"')
	return frontmatter


def _validate_runtime_package(dist_root: Path, include_examples: bool = False) -> dict[str, object]:
	skill_path = dist_root / "SKILL.md"
	references_dir = dist_root / "references"
	run_pipeline_path = dist_root / "scripts" / "run_pipeline.py"
	outputs_dir = dist_root / "outputs"
	examples_dir = dist_root / "examples"

	if not skill_path.exists():
		raise FileNotFoundError(f"Missing SKILL.md in runtime package: {skill_path}")
	if not run_pipeline_path.exists():
		raise FileNotFoundError(f"Missing scripts/run_pipeline.py in runtime package: {run_pipeline_path}")

	if not references_dir.exists() or not references_dir.is_dir():
		raise FileNotFoundError(f"Missing references directory in runtime package: {references_dir}")
	if outputs_dir.exists():
		raise RuntimeError(f"Runtime package must not include outputs directory: {outputs_dir}")
	if include_examples and not examples_dir.exists():
		raise RuntimeError("Runtime package requested include_examples=True but examples/ is missing")
	if not include_examples and examples_dir.exists():
		raise RuntimeError("Production runtime package must not include examples/")

	skill_text = skill_path.read_text(encoding="utf-8")
	frontmatter = _parse_frontmatter(skill_text)
	if not frontmatter:
		raise RuntimeError("SKILL.md is missing YAML frontmatter (must start with ---).")
	if "name" not in frontmatter or not frontmatter["name"]:
		raise RuntimeError("SKILL.md frontmatter is missing required field: name")
	if "description" not in frontmatter or not frontmatter["description"]:
		raise RuntimeError("SKILL.md frontmatter is missing required field: description")
	if frontmatter["name"] != dist_root.name:
		raise RuntimeError(
			f"SKILL.md frontmatter name '{frontmatter['name']}' does not match dist directory name '{dist_root.name}'"
		)
	if "](./" not in skill_text:
		raise RuntimeError("SKILL.md does not contain Markdown resource links (expected at least one '](./')")

	reference_files = sorted(path for path in references_dir.iterdir() if path.is_file())
	if not reference_files:
		raise RuntimeError("references directory is empty in runtime package")

	non_empty_references = 0
	for ref_file in reference_files:
		if ref_file.read_text(encoding="utf-8").strip():
			non_empty_references += 1
	if non_empty_references == 0:
		raise RuntimeError("All reference files are empty in runtime package")

	if include_examples:
		missing_examples = [name for name in REQUIRED_EXAMPLE_FILES if not (examples_dir / name).exists()]
		if missing_examples:
			raise FileNotFoundError(f"Missing required example files in runtime package: {', '.join(missing_examples)}")

	return {
		"runtime_root": str(dist_root),
		"frontmatter_name": frontmatter["name"],
		"frontmatter_description_length": len(frontmatter["description"]),
		"reference_files": len(reference_files),
		"non_empty_reference_files": non_empty_references,
		"required_examples": len(REQUIRED_EXAMPLE_FILES) if include_examples else 0,
		"examples_included": examples_dir.exists(),
		"outputs_included": outputs_dir.exists(),
	}


def package_skill(project_root: str | Path | None = None, include_examples: bool = False) -> tuple[Path, dict[str, object]]:
	root = Path(project_root) if project_root else Path(__file__).resolve().parents[1]
	dist_root = root / "dist" / RUNTIME_ROOT_NAME

	if dist_root.exists():
		shutil.rmtree(dist_root)
	dist_root.mkdir(parents=True, exist_ok=True)

	for item in PRODUCTION_RUNTIME_ROOT_ITEMS:
		_copy_item(root, dist_root, item)
	if include_examples:
		_copy_item(root, dist_root, "examples")

	summary = _validate_runtime_package(dist_root, include_examples=include_examples)
	return dist_root, summary


def parse_args() -> argparse.Namespace:
	parser = argparse.ArgumentParser(description="Package SST runtime skill assets under dist/.")
	parser.add_argument(
		"--project-root",
		required=False,
		help="Optional project root path. Defaults to parent of scripts/package_skill.py.",
	)
	parser.add_argument(
		"--include-examples",
		action="store_true",
		help="Include examples/ for dev or smoke-test package only. Do not use for production Copilot registration.",
	)
	return parser.parse_args()


def main() -> None:
	args = parse_args()
	dist_root, summary = package_skill(args.project_root, include_examples=args.include_examples)
	print(f"Runtime package created: {dist_root}")
	print(f"Reference files: {summary['reference_files']}")
	print(f"Non-empty reference files: {summary['non_empty_reference_files']}")
	print(f"Examples included: {summary['examples_included']}")


if __name__ == "__main__":
	main()
