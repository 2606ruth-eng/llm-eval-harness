"""Deterministic answer scorer with evidence for every point.

Design choice: no LLM judge by default. A rubric scorer that shows
exactly which concepts matched is reproducible, free to run, and easy
to argue with. An LLM judge can be plugged in behind the same
interface later; the weighted aggregation stays identical.
"""

from __future__ import annotations

import re

from .criteria import Criterion, CriterionResult, EvalResult

_NUMBER = re.compile(r"\d+(?:\.\d+)?\s*(?:%|percent|users|customers|days|weeks|months)?")


def _score_criterion(answer: str, criterion: Criterion) -> CriterionResult:
    text = answer.lower()
    matched, missed = [], []
    for group in criterion.concept_groups:
        hit = next((term for term in group if term.lower() in text), None)
        if hit:
            matched.append(hit)
        else:
            missed.append(group[0])
    coverage = len(matched) / len(criterion.concept_groups) if criterion.concept_groups else 0
    score = coverage * 10
    # A concrete number is evidence, not decoration: small bonus,
    # capped so numbers alone cannot carry a weak answer.
    if matched and _NUMBER.search(answer):
        score = min(10.0, score + 0.5)
    return CriterionResult(criterion, round(score, 2), matched, missed)


def evaluate(answer: str, criteria: list[Criterion]) -> EvalResult:
    """Score ``answer`` against weighted ``criteria``."""
    if not criteria:
        raise ValueError("at least one criterion is required")
    results = [_score_criterion(answer, c) for c in criteria]
    total_weight = sum(r.criterion.weight for r in results)
    overall = sum(r.score * r.criterion.weight for r in results) / total_weight
    return EvalResult(overall=round(overall, 2), results=results)


# A ready-made rubric for product-interview answers, used by the
# bundled dataset. Criteria mirror what hiring rubrics usually ask:
# a concrete example, the candidate's own actions, a measurable
# result, and structured thinking.
PRODUCT_RUBRIC = [
    Criterion(
        name="concrete example",
        importance="must_have",
        concept_groups=(
            ("for example", "in one project", "when i", "at my", "we built", "i built", "i led"),
            ("users", "customers", "students", "clients", "team"),
        ),
        description="A real situation, not a generic claim",
    ),
    Criterion(
        name="own actions",
        importance="must_have",
        concept_groups=(
            ("i ", "my role", "i was responsible"),
            ("analyzed", "analysed", "interviewed", "surveyed", "tested", "measured", "designed", "decided", "prioritized", "prioritised"),
        ),
        description="What the candidate personally did",
    ),
    Criterion(
        name="measurable result",
        importance="very_important",
        concept_groups=(
            ("increased", "decreased", "improved", "reduced", "grew", "raised", "converted"),
            ("%", "percent", "from", "to"),
        ),
        description="An outcome with a number attached",
    ),
    Criterion(
        name="structured thinking",
        importance="important",
        concept_groups=(
            ("first", "then", "because", "hypothesis", "trade-off", "tradeoff"),
            ("metric", "funnel", "segment", "experiment", "guardrail", "retention", "conversion"),
        ),
        description="Reasoning a product team can follow",
    ),
    Criterion(
        name="learning",
        importance="good_to_have",
        concept_groups=(
            ("learned", "lesson", "next time", "would do differently"),
        ),
        description="Reflection on what changed",
    ),
]
