from pathlib import Path

from evals.run_evals import run_evals


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_run_evals_generates_report_and_passes_all_scenarios(tmp_path: Path):
	report_path, results = run_evals(
		PROJECT_ROOT / "evals" / "cases.jsonl",
		tmp_path / "eval_outputs",
		tmp_path / "eval_report.md",
	)

	assert report_path.exists()
	report_text = report_path.read_text(encoding="utf-8")
	assert "# SST Eval Harness Report" in report_text
	assert "Total scenarios: 8" in report_text
	assert all(result.status == "PASS" for result in results)


