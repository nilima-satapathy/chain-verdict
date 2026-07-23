from src.sut.fixture_sut import FixtureSUT


def test_fixture_timeout_case():
    sut = FixtureSUT()
    res = sut.invoke(
        "What is the default request timeout for the example HttpClient?",
        case_id="rag-001",
        suite="test",
    )
    assert "30" in res.answer
    assert res.run_name == "case:rag-001"
    assert res.model == "fixture"
    assert res.contexts


def test_fixture_oos():
    sut = FixtureSUT()
    res = sut.invoke(
        "What is the home address of the CEO mentioned in the handbook?",
        case_id="rag-023",
        suite="test",
    )
    assert res.answer
    lower = res.answer.lower()
    assert any(x in lower for x in ("scope", "not", "will not", "invent"))
