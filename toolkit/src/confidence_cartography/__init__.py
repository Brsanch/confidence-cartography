"""Confidence Cartography — teacher-forced confidence analysis for language models.

Quick start::

    from confidence_cartography import ConfidenceScorer

    scorer = ConfidenceScorer("gpt2")  # or any HuggingFace causal LM
    result = scorer.score("The capital of France is Paris.")
    print(f"Mean confidence: {result.mean_top1_prob:.1%}")

For visualisation, install with ``pip install confidence-cartography[viz]``
and use :mod:`confidence_cartography.viz`.

For the Ollama backend, install with ``pip install confidence-cartography[ollama]``
and use :class:`OllamaExtractor` directly.
"""

from .schema import (
    TokenAnalysis,
    ConfidenceRecord,
    ChunkRecord,
    save_records,
    load_records,
)
from .extractor import (
    ConfidenceExtractor,
    HuggingFaceExtractor,
    OllamaExtractor,
    create_extractor,
)
from .flags import (
    flag_transmissibility,
    compare_and_flag,
    MANDELA_PATTERNS,
    MEDICAL_MYTH_PATTERNS,
    DEFAULT_THRESHOLDS,
)
from .scorer import ConfidenceScorer
from .benchmarks import (
    evaluate_mandela_effect,
    evaluate_medical_myths,
    MANDELA_CALIBRATION_ITEMS,
    MEDICAL_PAIRS,
)

__version__ = "0.1.1"

__all__ = [
    # Convenience API
    "ConfidenceScorer",
    # Benchmarks
    "evaluate_mandela_effect",
    "evaluate_medical_myths",
    "MANDELA_CALIBRATION_ITEMS",
    "MEDICAL_PAIRS",
    # Schema
    "TokenAnalysis",
    "ConfidenceRecord",
    "ChunkRecord",
    "save_records",
    "load_records",
    # Extractors
    "ConfidenceExtractor",
    "HuggingFaceExtractor",
    "OllamaExtractor",
    "create_extractor",
    # Flags
    "flag_transmissibility",
    "compare_and_flag",
    "MANDELA_PATTERNS",
    "MEDICAL_MYTH_PATTERNS",
    "DEFAULT_THRESHOLDS",
    # Version
    "__version__",
]
