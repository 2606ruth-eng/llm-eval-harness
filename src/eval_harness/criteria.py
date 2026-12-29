"""Weighted evaluation criteria.

Importance weights follow the pattern used by AI interview scoring:
a must-have counts four times as much as a good-to-have. The overall
score is the weighted average of per-criterion scores (0-10).
"""

from __future__ import annotations

from dataclasses import dataclass, field

WEIGHTS = {
    "must_have": 4,
    "very_important": 3,
    "important": 2,
    "good_to_have": 1,
}


@dataclass(frozen=True)
class Criterion:
    """One thing an answer is judged on.

    ``concept_groups`` is a list of synonym groups; an answer earns
    credit for a group when any synonym in it appears. This keeps the
    scorer deterministic and inspectable: every point has evidence.
    """

    name: str
    importance: str
    concept_groups: tuple[tuple[str, ...], ...]
    description: str = ""

    @property
    def weight(self) -> int:
        return WEIGHTS[self.importance]


@dataclass
class CriterionResult:
    criterion: Criterion
    score: float  # 0-10
    matched: list[str] = field(default_factory=list)
    missed: list[str] = field(default_factory=list)


@dataclass
class EvalResult:
    overall: float  # weighted, 0-10
    results: list[CriterionResult]

    def report(self) -> str:
        lines = [f"Overall: {self.overall:.1f}/10"]
        for r in self.results:
            lines.append(
                f"- {r.criterion.name} ({r.criterion.importance}, "
                f"weight {r.criterion.weight}): {r.score:.1f}/10"
            )
            if r.matched:
                lines.append(f"    evidence: {', '.join(r.matched)}")
            if r.missed:
                lines.append(f"    missing: {', '.join(r.missed)}")
        return "\n".join(lines)
