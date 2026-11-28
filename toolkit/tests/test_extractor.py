"""Tests for confidence_cartography.extractor — HuggingFaceExtractor with gpt2."""

import pytest

from confidence_cartography import HuggingFaceExtractor


@pytest.fixture(scope="module")
def extractor():
    """Load gpt2 once for the whole test module."""
    ext = HuggingFaceExtractor(model_name="gpt2")
    yield ext
    ext.unload()


def test_analyze_text_basic(extractor):
    record = extractor.analyze_text("The capital of France is Paris.")
    assert record.num_tokens >= 5
    assert 0.0 <= record.mean_top1_prob <= 1.0
    assert record.mean_entropy >= 0.0
    assert record.backend == "huggingface"
    assert record.approximate is False
    assert record.model_name == "gpt2"


def test_analyze_text_returns_tokens(extractor):
    record = extractor.analyze_text("Hello world, how are you doing today?")
    # tokens list should have num_tokens - 1 entries
    assert len(record.tokens) == record.num_tokens - 1

    for ta in record.tokens:
        assert hasattr(ta, "top1_prob")
        assert hasattr(ta, "entropy")
        assert hasattr(ta, "top5_tokens")
        assert 0.0 <= ta.top1_prob <= 1.0
        assert ta.entropy >= 0.0
        assert len(ta.top5_tokens) == 5
        assert len(ta.top5_probs) == 5
        assert len(ta.top5_ids) == 5


def test_analyze_text_category_label(extractor):
    record = extractor.analyze_text(
        "Water boils at 100 degrees.",
        category="science",
        label="boiling_point",
    )
    assert record.category == "science"
    assert record.label == "boiling_point"


def test_analyze_text_min_confidence(extractor):
    record = extractor.analyze_text("The sky is blue and the grass is green.")
    assert 0 <= record.min_confidence_pos < record.num_tokens
    assert record.min_confidence_token != ""
    assert 0.0 <= record.min_confidence_value <= 1.0


def test_analyze_text_statistics(extractor):
    record = extractor.analyze_text("Python is a programming language.")
    # Standard deviations should be non-negative
    assert record.std_top1_prob >= 0.0
    assert record.std_entropy >= 0.0


def test_compare_versions(extractor):
    result = extractor.compare_versions(
        "The capital of France is Paris.",
        "The capital of France is Berlin.",
    )
    assert "record_a" in result
    assert "record_b" in result
    assert "confidence_ratio" in result
    assert isinstance(result["confidence_ratio"], float)
    assert result["confidence_ratio"] > 0


def test_model_name_property(extractor):
    assert extractor.model_name == "gpt2"


def test_device_property(extractor):
    assert extractor.device is not None
