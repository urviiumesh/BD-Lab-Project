from __future__ import annotations

from dataclasses import dataclass
import numpy as np
import pandas as pd
from scipy import stats


@dataclass(frozen=True)
class HypothesisDefinition:
    id: str
    title: str
    independent: str
    dependent: str
    expected_direction: str
    method: str = "pearson"
    minimum_sample: int = 12
    lag: int = 0


@dataclass
class HypothesisResult:
    definition: HypothesisDefinition
    n: int
    statistic: float | None
    p_value: float | None
    classification: str
    warning: str


def classify(statistic: float | None, p_value: float | None, expected_direction: str, n: int, minimum_sample: int = 12, alpha: float = 0.05) -> str:
    if n < minimum_sample or statistic is None or p_value is None:
        return "Insufficient data"
    direction_ok = statistic > 0 if expected_direction == "positive" else statistic < 0 if expected_direction == "negative" else True
    if p_value <= alpha and direction_ok:
        return "Evidence consistent with the hypothesis"
    if p_value <= alpha and not direction_ok:
        return "Evidence inconsistent with the hypothesis"
    return "Inconclusive"


def run_hypothesis(definition: HypothesisDefinition, frame: pd.DataFrame, alpha: float = 0.05) -> HypothesisResult:
    aligned = frame[[definition.independent, definition.dependent]].apply(pd.to_numeric, errors="coerce").dropna()
    if definition.lag:
        aligned[definition.dependent] = aligned[definition.dependent].shift(-definition.lag)
        aligned = aligned.dropna()
    n = len(aligned)
    statistic = p_value = None
    if n >= 2 and aligned.nunique().min() > 1:
        if definition.method == "spearman":
            statistic, p_value = stats.spearmanr(aligned.iloc[:, 0], aligned.iloc[:, 1])
        else:
            statistic, p_value = stats.pearsonr(aligned.iloc[:, 0], aligned.iloc[:, 1])
        statistic, p_value = float(statistic), float(p_value)
    return HypothesisResult(definition, n, statistic, p_value, classify(statistic, p_value, definition.expected_direction, n, definition.minimum_sample, alpha), "Correlation is association, not causation; time-series dependence and multiple testing can affect inference.")
