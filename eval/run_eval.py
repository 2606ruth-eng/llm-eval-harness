"""Agreement evaluation against human scores.

Reports mean absolute error, Pearson correlation, and how often the
harness lands within 1.5 points of the human score. Also checks the
basic sanity property: every strong answer outscores its weak pair.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from eval_harness import PRODUCT_RUBRIC, evaluate  # noqa: E402


def pearson(xs: list[float], ys: list[float]) -> float:
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return num / den if den else 0.0


def main() -> int:
    data = json.loads(
        (Path(__file__).resolve().parents[1] / "data" / "answers.json").read_text()
    )
    human, machine = [], []
    for item in data:
        score = evaluate(item["answer"], PRODUCT_RUBRIC).overall
        human.append(item["human_score"])
        machine.append(score)
        print(f"human {item['human_score']:.1f}  harness {score:.1f}  {item['question'][:60]}")
    mae = sum(abs(h - m) for h, m in zip(human, machine)) / len(human)
    within = sum(1 for h, m in zip(human, machine) if abs(h - m) <= 1.5) / len(human)
    pairs_ok = all(
        machine[i] > machine[i + 1] for i in range(0, len(machine), 2)
    )
    print(f"\nAnswers: {len(data)}")
    print(f"Mean absolute error: {mae:.2f} points (0-10 scale)")
    print(f"Pearson correlation with human scores: {pearson(human, machine):.3f}")
    print(f"Within 1.5 points of human: {within:.0%}")
    print(f"Strong answer beats weak pair every time: {pairs_ok}")
    return 0 if pairs_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
