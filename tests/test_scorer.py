import pytest

from eval_harness import PRODUCT_RUBRIC, Criterion, evaluate

STRONG = (
    "First I segmented the funnel. In one project I surveyed users and "
    "tested a shorter form. Completion increased from 40% to 57%, and I "
    "learned friction is often a value problem."
)
WEAK = "I would make it nicer. Users like good design and would probably finish."


def test_strong_beats_weak():
    assert evaluate(STRONG, PRODUCT_RUBRIC).overall > evaluate(WEAK, PRODUCT_RUBRIC).overall


def test_score_bounds():
    result = evaluate(STRONG, PRODUCT_RUBRIC)
    assert 0 <= result.overall <= 10
    assert all(0 <= r.score <= 10 for r in result.results)


def test_must_have_weighs_more():
    criteria = [
        Criterion("a", "must_have", (("alpha",),)),
        Criterion("b", "good_to_have", (("beta",),)),
    ]
    only_a = evaluate("alpha", criteria).overall
    only_b = evaluate("beta", criteria).overall
    assert only_a > only_b


def test_evidence_reported():
    result = evaluate(STRONG, PRODUCT_RUBRIC)
    assert "Overall" in result.report()
    assert any(r.matched for r in result.results)


def test_empty_criteria_rejected():
    with pytest.raises(ValueError):
        evaluate("anything", [])
