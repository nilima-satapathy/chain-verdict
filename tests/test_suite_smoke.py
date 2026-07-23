from src.eval.pipeline import run_suite


def test_quick_suite_fixture_offline():
    report = run_suite(
        quick_only=True,
        mode="fixture",
        suite="test-quick",
        use_deepeval=False,
        write_reports=True,
    )
    assert report["total"] >= 8
    assert report["passed"] >= 1
    assert "taxonomy_counts" in report
    assert report.get("report_json")
