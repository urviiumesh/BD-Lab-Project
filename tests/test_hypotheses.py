import pandas as pd

from analytics.hypotheses import HypothesisDefinition, run_hypothesis


def test_hypothesis_classification_consistent():
    frame = pd.DataFrame({"inflation": range(1, 31), "asset_return": range(1, 31)})
    definition = HypothesisDefinition("h", "positive relation", "inflation", "asset_return", "positive", minimum_sample=12)
    result = run_hypothesis(definition, frame)
    assert result.classification == "Evidence consistent with the hypothesis"
    assert result.n == 30


def test_hypothesis_rejects_wrong_direction_and_handles_insufficient_data():
    frame = pd.DataFrame({"x": range(1, 31), "y": range(30, 0, -1)})
    wrong = HypothesisDefinition("h", "wrong", "x", "y", "positive", minimum_sample=12)
    assert run_hypothesis(wrong, frame).classification == "Evidence inconsistent with the hypothesis"
    tiny = HypothesisDefinition("tiny", "tiny", "x", "y", "positive", minimum_sample=40)
    assert run_hypothesis(tiny, frame).classification == "Insufficient data"
