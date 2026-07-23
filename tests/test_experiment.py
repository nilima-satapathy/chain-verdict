from src.config.settings import get_settings
from src.eval.experiment import compare_experiments


def test_compare_topk_profiles_fixture():
    settings = get_settings()
    out = compare_experiments(
        settings.experiments_dir / "topk_3.yaml",
        settings.experiments_dir / "topk_6.yaml",
        quick_only=True,
        mode="fixture",
    )
    assert "deltas_b_minus_a" in out
    assert out.get("report_json")
    assert len(out.get("per_case") or []) >= 1
