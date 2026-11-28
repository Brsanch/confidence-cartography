"""Tests for confidence_cartography.scorer — the ConfidenceScorer convenience wrapper."""

import pytest

from confidence_cartography import ConfidenceScorer, ConfidenceRecord


@pytest.fixture(scope="module")
def scorer():
    """Load gpt2 once for the whole test module."""
    s = ConfidenceScorer("gpt2")
    yield s
    s.unload()


def test_three_line_usage(scorer):
    """The advertised 3-line usage pattern must work."""
    result = scorer.score("The capital of France is Paris.")
    assert isinstance(result, ConfidenceRecord)
    assert result.mean_top1_prob > 0
    assert result.num_tokens >= 5


def test_score_with_category(scorer):
    result = scorer.score(
        "Water freezes at zero degrees Celsius.",
        category="science",
        label="freezing_point",
    )
    assert result.category == "science"
    assert result.label == "freezing_point"


def test_score_and_flag(scorer):
    record, flags = scorer.score_and_flag("The capital of France is Paris.")
    assert isinstance(record, ConfidenceRecord)
    assert isinstance(flags, list)
    # flags should be list of strings (possibly empty)
    for f in flags:
        assert isinstance(f, str)


def test_score_and_flag_with_custom_thresholds(scorer):
    """Custom thresholds should be accepted."""
    record, flags = scorer.score_and_flag(
        "A normal sentence about weather.",
        thresholds={"low_confidence": 0.99},  # very strict
    )
    # With such a strict threshold, most text will be flagged
    assert isinstance(flags, list)


def test_compare(scorer):
    result = scorer.compare(
        "The Berenstain Bears",
        "The Berenstein Bears",
    )
    assert "record_a" in result
    assert "record_b" in result
    assert "confidence_ratio" in result
    assert isinstance(result["confidence_ratio"], float)


def test_model_name(scorer):
    assert scorer.model_name == "gpt2"


def test_device(scorer):
    assert scorer.device is not None


def test_repr(scorer):
    r = repr(scorer)
    assert "ConfidenceScorer" in r
    assert "gpt2" in r
