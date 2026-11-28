"""Tests for confidence_cartography.flags — no model needed, uses synthetic records."""

from confidence_cartography.schema import TokenAnalysis, ConfidenceRecord
from confidence_cartography.flags import (
    flag_transmissibility,
    compare_and_flag,
    MANDELA_PATTERNS,
    MEDICAL_MYTH_PATTERNS,
    DEFAULT_THRESHOLDS,
)


def _make_record(
    text="A normal sentence.",
    mean_top1_prob=0.6,
    mean_entropy=4.0,
    min_confidence_value=0.4,
):
    """Create a synthetic ConfidenceRecord for flag testing."""
    return ConfidenceRecord(
        text=text,
        category="test",
        label="test",
        mode="fixed",
        num_tokens=5,
        tokens=[
            TokenAnalysis(
                position=i,
                token_id=i + 100,
                token_str=f"tok_{i}",
                top1_prob=mean_top1_prob,
                top1_rank=0,
                entropy=mean_entropy,
                top5_tokens=[f"tok_{i}"] * 5,
                top5_probs=[mean_top1_prob] + [0.1] * 4,
                top5_ids=list(range(100, 105)),
            )
            for i in range(4)
        ],
        mean_top1_prob=mean_top1_prob,
        mean_entropy=mean_entropy,
        std_top1_prob=0.1,
        std_entropy=0.5,
        min_confidence_pos=2,
        min_confidence_token="tok_2",
        min_confidence_value=min_confidence_value,
    )


def test_constants_exist():
    """Verify the pattern lists and thresholds are exported."""
    assert len(MANDELA_PATTERNS) > 0
    assert len(MEDICAL_MYTH_PATTERNS) > 0
    assert "low_confidence" in DEFAULT_THRESHOLDS
    assert "high_entropy" in DEFAULT_THRESHOLDS


def test_no_flags_on_normal_text():
    """A normal, confident record should produce no flags."""
    record = _make_record(
        text="A perfectly normal sentence about weather.",
        mean_top1_prob=0.7,
        mean_entropy=3.0,
    )
    flags = flag_transmissibility(record)
    assert not any("mandela" in f for f in flags)
    assert not any("medical" in f for f in flags)


def test_low_confidence_flag():
    """Low mean confidence should trigger the low_model_confidence flag."""
    record = _make_record(mean_top1_prob=0.1)
    flags = flag_transmissibility(record)
    assert "low_model_confidence" in flags


def test_high_entropy_flag():
    """High mean entropy should trigger the high_entropy flag."""
    record = _make_record(mean_entropy=12.0)
    flags = flag_transmissibility(record)
    assert "high_entropy" in flags


def test_mandela_match_vader():
    """Darth Vader misquote should trigger a Mandela match."""
    record = _make_record(text="Luke, I am your father")
    flags = flag_transmissibility(record)
    mandela_flags = [f for f in flags if "mandela_match" in f]
    assert len(mandela_flags) > 0


def test_mandela_match_berenstain():
    """'Berenstein Bears' (incorrect spelling) should trigger a Mandela match."""
    record = _make_record(text="I loved reading the Berenstein Bears as a kid")
    flags = flag_transmissibility(record)
    mandela_flags = [f for f in flags if "mandela_match" in f]
    assert len(mandela_flags) > 0


def test_medical_myth_match():
    """A known medical myth should trigger a medical_myth_match flag."""
    record = _make_record(text="Vaccines cause autism in children")
    flags = flag_transmissibility(record)
    medical_flags = [f for f in flags if "medical_myth_match" in f]
    assert len(medical_flags) > 0


def test_custom_thresholds():
    """Custom thresholds should override defaults."""
    record = _make_record(mean_top1_prob=0.5, mean_entropy=5.0)

    # With default thresholds, 0.5 is above low_confidence (0.3) — no flag
    flags_default = flag_transmissibility(record)
    assert "low_model_confidence" not in flags_default

    # With strict threshold, 0.5 is below 0.8 — flag raised
    flags_strict = flag_transmissibility(record, thresholds={"low_confidence": 0.8})
    assert "low_model_confidence" in flags_strict


def test_compare_and_flag():
    """compare_and_flag should return comparison data for two records."""
    record_a = _make_record(text="Text A", mean_top1_prob=0.8)
    record_b = _make_record(text="Text B", mean_top1_prob=0.3)

    result = compare_and_flag(record_a, record_b)
    assert "confidence_ratio" in result
    assert result["confidence_ratio"] > 0
    assert "flags_a" in result
    assert "flags_b" in result
    assert "combined_flags" in result
