# LLM Eval Harness

Score answers against weighted criteria, with evidence for every
point. Built for the question every AI product eventually faces: how
do you know the output is good, and can you show your work?

```python
from eval_harness import PRODUCT_RUBRIC, evaluate

result = evaluate(answer_text, PRODUCT_RUBRIC)
print(result.report())
# Overall: 8.3/10
# - concrete example (must_have, weight 4): 10.0/10
#     evidence: in one project, students
# - measurable result (very_important, weight 3): 5.5/10
#     evidence: increased
#     missing: %
# ...
```

## How scoring works

- Each **criterion** has an importance level. Weights: must-have x4,
  very important x3, important x2, good-to-have x1. The overall score
  is the weighted average of per-criterion scores (0-10), the same
  scheme AI interview platforms use.
- Each criterion defines **concept groups** (synonym sets). An answer
  earns credit for a group when any synonym appears; matched and
  missed concepts are reported, so every point is inspectable.
- A concrete number adds a small capped bonus: evidence, not
  decoration.
- No LLM judge by default. A deterministic rubric is reproducible,
  free, and easy to argue with. An LLM judge can plug in behind the
  same interface; the weighted aggregation stays identical.

The bundled `PRODUCT_RUBRIC` scores product-interview answers on
concrete example, own actions, measurable result, structured
thinking, and learning.

## Evaluation

12 product-interview answers (6 strong/weak pairs) with human scores
in `data/answers.json`:

```
$ python eval/run_eval.py
Answers: 12
Mean absolute error: 0.76 points (0-10 scale)
Pearson correlation with human scores: 0.968
Within 1.5 points of human: 92%
Strong answer beats weak pair every time: True
```

Small dataset, honest numbers. The harness is the deliverable; the
dataset is there so changes to the rubric show up as metric movement,
not vibes.

## Tests

```
$ pip install pytest
$ pytest -q        # 5 passed
```

## Run it

Python 3.10+, standard library only.

```bash
PYTHONPATH=src python -c "
from eval_harness import PRODUCT_RUBRIC, evaluate
print(evaluate('First I segmented the funnel and tested a shorter form. Completion increased from 40% to 57%.', PRODUCT_RUBRIC).report())
"
```

## Limitations

- Lexical matching can be gamed by keyword stuffing; it measures
  presence of evidence, not truth. Pair with human review or an LLM
  judge for high-stakes decisions.
- Human scores in the dataset are one rater's; inter-rater agreement
  is the next thing to measure.
- Rubrics are domain-specific by design. Writing a good one is the
  actual product work.

## License

MIT
