"""Tests for confidence_cartography.schema — dataclasses and JSONL serialization."""

from pathlib import Path

from confidence_cartography.schema import (
    TokenAnalysis,
    ConfidenceRecord,
    ChunkRecord,
    save_records,
    load_records,
)


def _make_token_analysis(position=0):
    """Helper to create a minimal TokenAnalysis."""
    return TokenAnalysis(
        position=position,
        token_id=42,
        token_str=" is",
        top1_prob=0.6,
        top1_rank=0,
        entropy=3.5,
        top5_tokens=[" is", " was", " are", " has", " will"],
        top5_probs=[0.6, 0.15, 0.1, 0.05, 0.03],
        top5_ids=[42, 100, 200, 300, 400],
    )


def _make_record(text="The capital of France is Paris.", num_tokens=7):
    """Helper to create a minimal ConfidenceRecord."""
    tokens = [_make_token_analysis(i) for i in range(num_tokens - 1)]
    return ConfidenceRecord(
        text=text,
        category="test",
        label="test_label",
        mode="fixed",
        num_tokens=num_tokens,
        tokens=tokens,
        mean_top1_prob=0.55,
        mean_entropy=3.5,
        std_top1_prob=0.15,
        std_entropy=1.2,
        min_confidence_pos=3,
        min_confidence_token=" France",
        min_confidence_value=0.25,
    )


def test_token_analysis_creation():
    ta = _make_token_analysis()
    assert ta.position == 0
    assert ta.token_id == 42
    assert ta.token_str == " is"
    assert len(ta.top5_tokens) == 5
    assert len(ta.top5_probs) == 5


def test_confidence_record_creation():
    record = _make_record()
    assert record.text == "The capital of France is Paris."
    assert record.category == "test"
    assert record.mode == "fixed"
    assert record.num_tokens == 7
    assert len(record.tokens) == 6  # num_tokens - 1
    assert record.backend == "huggingface"
    assert record.approximate is False


def test_confidence_record_defaults():
    record = _make_record()
    assert record.model_name == "EleutherAI/pythia-160m"
    assert record.model_revision == "main"
    assert record.metadata == {}


def test_jsonl_roundtrip(tmp_path):
    """Save records to JSONL and load them back — everything should match."""
    original = _make_record()
    path = tmp_path / "test_records.jsonl"

    save_records([original], path)
    assert path.exists()

    loaded = load_records(path)
    assert len(loaded) == 1

    r = loaded[0]
    assert r.text == original.text
    assert r.category == original.category
    assert r.label == original.label
    assert r.num_tokens == original.num_tokens
    assert r.mean_top1_prob == original.mean_top1_prob
    assert r.mean_entropy == original.mean_entropy
    assert r.backend == original.backend
    assert r.approximate == original.approximate

    # Check nested TokenAnalysis
    assert len(r.tokens) == len(original.tokens)
    for orig_t, loaded_t in zip(original.tokens, r.tokens):
        assert orig_t.position == loaded_t.position
        assert orig_t.token_str == loaded_t.token_str
        assert orig_t.top1_prob == loaded_t.top1_prob


def test_jsonl_multiple_records(tmp_path):
    """Multiple records can be appended and loaded."""
    path = tmp_path / "multi.jsonl"
    r1 = _make_record("First text.", num_tokens=3)
    r2 = _make_record("Second text.", num_tokens=4)

    save_records([r1], path)
    save_records([r2], path)  # append

    loaded = load_records(path)
    assert len(loaded) == 2
    assert loaded[0].text == "First text."
    assert loaded[1].text == "Second text."


def test_chunk_record_to_chroma_metadata():
    chunk = ChunkRecord(
        chunk_id="abc123",
        text="Some chunk text.",
        source_file="doc.pdf",
        page=5,
        chunk_index=2,
        confidence=_make_record(),
        mean_confidence=0.55,
        std_confidence=0.15,
        mean_entropy=3.5,
        transmissibility_flags=["low_model_confidence", "mandela_match:test"],
        ingested_at="2025-01-01T00:00:00",
        metadata={"extra_key": "extra_value"},
    )

    meta = chunk.to_chroma_metadata()

    # Basic fields
    assert meta["source_file"] == "doc.pdf"
    assert meta["page"] == 5
    assert meta["chunk_index"] == 2
    assert meta["mean_confidence"] == 0.55
    assert meta["mean_entropy"] == 3.5

    # Flags
    assert meta["has_flags"] is True
    assert "low_model_confidence" in meta["flags"]
    assert meta["num_flags"] == 2

    # From ConfidenceRecord
    assert meta["backend"] == "huggingface"
    assert meta["approximate"] is False

    # Extra metadata
    assert meta["extra_extra_key"] == "extra_value"

    # All values should be flat (str/int/float/bool)
    for v in meta.values():
        assert isinstance(v, (str, int, float, bool))


def test_chunk_record_no_confidence():
    """ChunkRecord with confidence=None should still produce valid metadata."""
    chunk = ChunkRecord(
        chunk_id="xyz",
        text="No confidence.",
        source_file="test.txt",
        page=None,
        chunk_index=0,
        confidence=None,
        mean_confidence=0.0,
        std_confidence=0.0,
        mean_entropy=0.0,
        transmissibility_flags=[],
        ingested_at="2025-01-01T00:00:00",
    )

    meta = chunk.to_chroma_metadata()
    assert "page" not in meta  # None page should be excluded
    assert "backend" not in meta  # No confidence record
    assert meta["has_flags"] is False
    assert meta["num_flags"] == 0
