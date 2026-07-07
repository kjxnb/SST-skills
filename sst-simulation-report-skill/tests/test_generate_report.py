from pathlib import Path
import re

import pandas as pd

from scripts.check_rules import check_rules
from scripts.compute_kpis import compute_kpis
from scripts.generate_cases import generate_cases
from scripts.generate_report import generate_report
from scripts.parse_results import parse_results
from scripts.simulate_sst_mock import simulate_sst_mock
from scripts.validate_parameters import validate_parameters


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_generate_report_creates_markdown_with_key_sections_and_evidence(tmp_path: Path):
	cases_path, meta_path = generate_cases(PROJECT_ROOT / "examples" / "sweep_config.yaml", tmp_path)
	validated_path, _ = validate_parameters(cases_path, PROJECT_ROOT / "examples" / "parameter_bounds.yaml", tmp_path)
	results_root = simulate_sst_mock(validated_path, meta_path, tmp_path)
	parse_results(results_root, tmp_path)
	compute_kpis(tmp_path / "result_manifest.csv", meta_path, tmp_path)
	check_rules(tmp_path / "kpi_summary.csv", PROJECT_ROOT / "examples" / "kpi_rules.yaml", tmp_path)

	report_path = generate_report(tmp_path)
	report_text = report_path.read_text(encoding="utf-8")

	assert report_path.exists()
	assert "## 1. 测试概览" in report_text
	assert "## 3. Case-Level 汇总" in report_text
	assert "## 7. 主要风险摘要" in report_text
	assert "## 8. Top 异常工况" in report_text
	assert "## 9. 工程师复核清单" in report_text
	assert "evidence_file" in report_text
	assert "Mock simulation is only for workflow validation." in report_text
	assert not re.search(r"\d+\.\d{4,}", report_text)
	assert "- review_items:" in report_text
	assert "- review_cases:" in report_text


def test_generate_report_top_abnormal_cases_are_deduplicated_and_include_parameters(tmp_path: Path):
	cases_path, meta_path = generate_cases(PROJECT_ROOT / "examples" / "sweep_config.yaml", tmp_path)
	validated_path, _ = validate_parameters(cases_path, PROJECT_ROOT / "examples" / "parameter_bounds.yaml", tmp_path)
	results_root = simulate_sst_mock(validated_path, meta_path, tmp_path)
	parse_results(results_root, tmp_path)
	compute_kpis(tmp_path / "result_manifest.csv", meta_path, tmp_path)
	check_rules(tmp_path / "kpi_summary.csv", PROJECT_ROOT / "examples" / "kpi_rules.yaml", tmp_path)

	report_path = generate_report(tmp_path)
	report_text = report_path.read_text(encoding="utf-8")
	section = report_text.split("## 8. Top 异常工况", 1)[1].split("## 9. 工程师复核清单", 1)[0]
	rows = [line for line in section.splitlines() if line.startswith("| CASE_")]
	case_ids = [row.split("|")[1].strip() for row in rows]

	assert len(case_ids) == len(set(case_ids))
	assert "vin_v" in section
	assert "load_kw" in section
	assert "switching_freq_hz" in section
	assert "phase_shift_deg" in section
	assert "dead_time_ns" in section
	assert "case_status" in section
	assert "needs_review" in section
	assert "| True |" in section


def test_generate_report_review_case_count_matches_review_items(tmp_path: Path):
	cases_path, meta_path = generate_cases(PROJECT_ROOT / "examples" / "sweep_config.yaml", tmp_path)
	validated_path, _ = validate_parameters(cases_path, PROJECT_ROOT / "examples" / "parameter_bounds.yaml", tmp_path)
	results_root = simulate_sst_mock(validated_path, meta_path, tmp_path)
	parse_results(results_root, tmp_path)
	compute_kpis(tmp_path / "result_manifest.csv", meta_path, tmp_path)
	check_rules(tmp_path / "kpi_summary.csv", PROJECT_ROOT / "examples" / "kpi_rules.yaml", tmp_path)

	report_path = generate_report(tmp_path)
	report_text = report_path.read_text(encoding="utf-8")

	review_df = pd.read_csv(tmp_path / "review_items.csv")
	expected_review_cases = review_df["case_id"].astype(str).nunique()

	match_review_cases = re.search(r"- review_cases: (\d+)", report_text)
	match_review_rows = re.search(r"- Review rows: (\d+)", report_text)
	assert match_review_cases is not None
	assert match_review_rows is not None
	assert int(match_review_rows.group(1)) > 0
	assert int(match_review_cases.group(1)) == expected_review_cases
	assert int(match_review_cases.group(1)) > 0
