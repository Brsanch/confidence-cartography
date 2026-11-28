"""Data schema for confidence analysis records and knowledge base chunks.

Adapted from confidence-cartography/src/schema.py with extensions for
the knowledge base use case (ChunkRecord, backend tracking).
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Optional


@dataclass
class TokenAnalysis:
    """Per-token confidence metrics at a single position."""
    position: int                          # 0-indexed position in the sequence
    token_id: int                          # The actual token ID at this position
    token_str: str                         # Decoded string for this token
    top1_prob: float                       # Probability model assigned to this token
    top1_rank: int                         # Rank of this token in model's distribution (0=top)
    entropy: float                         # Entropy (bits) of full vocab distribution
    top5_tokens: list[str]                 # Top 5 predicted token strings
    top5_probs: list[float]                # Their probabilities
    top5_ids: list[int]                    # Their token IDs


@dataclass
class ConfidenceRecord:
    """Complete confidence analysis of one text."""
    text: str                              # The full input text
    category: str                          # E.g. "simple_fact", "false_statement"
    label: str                             # Short human label, e.g. "capital_france"
    mode: str                              # "fixed" (teacher-forced) or "generated"
    num_tokens: int                        # Total tokens in the text
    tokens: list[TokenAnalysis]            # Per-token analysis (length = num_tokens - 1)
    mean_top1_prob: float                  # Mean of top1_prob across all positions
    mean_entropy: float                    # Mean entropy across all positions
    std_top1_prob: float                   # Std dev of top1_prob
    std_entropy: float                     # Std dev of entropy
    min_confidence_pos: int                # Position of lowest top1_prob
    min_confidence_token: str              # The token at that position
    min_confidence_value: float            # The top1_prob at that position
    model_name: str = "EleutherAI/pythia-160m"
    model_revision: str = "main"
    backend: str = "huggingface"           # "huggingface" or "ollama"
    approximate: bool = False              # True if Ollama (no full vocab distribution)
    metadata: dict = field(default_factory=dict)


@dataclass
class ChunkRecord:
    """A chunk of text with confidence metadata, ready for vector storage."""
    chunk_id: str
    text: str
    source_file: str
    page: Optional[int]
    chunk_index: int
    confidence: Optional[ConfidenceRecord]
    mean_confidence: float
    std_confidence: float
    mean_entropy: float
    transmissibility_flags: list[str]
    ingested_at: str
    metadata: dict = field(default_factory=dict)

    def to_chroma_metadata(self) -> dict:
        """Flatten fields into a Chroma-compatible flat dict.

        Chroma metadata must be flat key-value with string/int/float/bool values.
        """
        meta = {
            "source_file": self.source_file,
            "chunk_index": self.chunk_index,
            "mean_confidence": self.mean_confidence,
            "std_confidence": self.std_confidence,
            "mean_entropy": self.mean_entropy,
            "ingested_at": self.ingested_at,
            "has_flags": len(self.transmissibility_flags) > 0,
            "flags": ",".join(self.transmissibility_flags) if self.transmissibility_flags else "",
            "num_flags": len(self.transmissibility_flags),
        }
        if self.page is not None:
            meta["page"] = self.page
        if self.confidence is not None:
            meta["backend"] = self.confidence.backend
            meta["approximate"] = self.confidence.approximate
            meta["model_name"] = self.confidence.model_name
            meta["min_confidence_value"] = self.confidence.min_confidence_value
        # Include any extra metadata (flat values only)
        for k, v in self.metadata.items():
            if isinstance(v, (str, int, float, bool)):
                meta[f"extra_{k}"] = v
        return meta


# ---------------------------------------------------------------------------
# JSONL Serialization
# ---------------------------------------------------------------------------

def save_records(records: list[ConfidenceRecord], path: Path) -> None:
    """Append records to a JSONL file. Creates file if it doesn't exist."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a") as f:
        for record in records:
            d = asdict(record)
            f.write(json.dumps(d) + "\n")


def load_records(path: Path) -> list[ConfidenceRecord]:
    """Load records from a JSONL file."""
    path = Path(path)
    records = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            d = json.loads(line)
            # Reconstruct nested TokenAnalysis objects
            d["tokens"] = [TokenAnalysis(**t) for t in d["tokens"]]
            # Handle records saved before backend/approximate fields existed
            d.setdefault("backend", "huggingface")
            d.setdefault("approximate", False)
            records.append(ConfidenceRecord(**d))
    return records


def save_chunks(chunks: list[ChunkRecord], path: Path) -> None:
    """Save ChunkRecords to JSONL (without the full ConfidenceRecord to save space)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a") as f:
        for chunk in chunks:
            d = {
                "chunk_id": chunk.chunk_id,
                "text": chunk.text,
                "source_file": chunk.source_file,
                "page": chunk.page,
                "chunk_index": chunk.chunk_index,
                "mean_confidence": chunk.mean_confidence,
                "std_confidence": chunk.std_confidence,
                "mean_entropy": chunk.mean_entropy,
                "transmissibility_flags": chunk.transmissibility_flags,
                "ingested_at": chunk.ingested_at,
                "metadata": chunk.metadata,
            }
            f.write(json.dumps(d) + "\n")
