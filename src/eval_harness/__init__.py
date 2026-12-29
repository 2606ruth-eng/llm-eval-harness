"""Weighted rubric evaluation for AI-generated and human answers."""

from .criteria import WEIGHTS, Criterion, EvalResult
from .scorer import PRODUCT_RUBRIC, evaluate

__all__ = ["PRODUCT_RUBRIC", "WEIGHTS", "Criterion", "EvalResult", "evaluate"]
