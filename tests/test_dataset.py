from src.dataset import get_case, load_cases, load_dataset


def test_dataset_loads_and_has_min_cases():
    data = load_dataset()
    assert data["version"]
    cases = data["cases"]
    assert len(cases) >= 25


def test_quick_seed_count():
    quick = load_cases(quick_only=True)
    assert len(quick) >= 8
    assert all(c.get("quick") for c in quick)


def test_get_case():
    c = get_case("rag-001")
    assert "timeout" in c["question"].lower() or "30" in (c.get("reference_answer") or "")
