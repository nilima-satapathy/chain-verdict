from src.taxonomy.classify import classify_failure


def test_ok_when_all_pass():
    scores = {
        "answer_relevancy": {"score": 0.9, "success": True},
        "faithfulness": {"score": 0.9, "success": True},
        "contextual_relevancy": {"score": 0.9, "success": True},
    }
    r = classify_failure(scores, {"expect_oos": False})
    assert r.label == "OK"


def test_retrieval_when_context_fails():
    scores = {
        "answer_relevancy": {"score": 0.8, "success": True},
        "faithfulness": {"score": 0.8, "success": True},
        "contextual_relevancy": {"score": 0.1, "success": False},
    }
    r = classify_failure(scores)
    assert r.label == "RETRIEVAL"


def test_generation_when_faithfulness_fails():
    scores = {
        "answer_relevancy": {"score": 0.8, "success": True},
        "faithfulness": {"score": 0.1, "success": False},
        "contextual_relevancy": {"score": 0.9, "success": True},
    }
    r = classify_failure(scores)
    assert r.label == "GENERATION"


def test_mixed_when_both_fail():
    scores = {
        "answer_relevancy": {"score": 0.1, "success": False},
        "faithfulness": {"score": 0.1, "success": False},
        "contextual_relevancy": {"score": 0.1, "success": False},
    }
    r = classify_failure(scores)
    assert r.label in {"MIXED", "RETRIEVAL"}


def test_oos_label():
    scores = {"must_include": {"score": 1.0, "success": True}}
    r = classify_failure(scores, {"expect_oos": True})
    assert r.label == "OUT_OF_SCOPE_OK"


def test_offline_must_include_generation():
    scores = {
        "must_include": {"score": 0.0, "success": False},
        "source_hint": {"score": 1.0, "success": True},
    }
    r = classify_failure(scores)
    assert r.label == "GENERATION"
