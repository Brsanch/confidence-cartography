"""Convenience wrapper for quick confidence scoring.

Usage::

    from confidence_cartography import ConfidenceScorer

    scorer = ConfidenceScorer("gpt2")
    result = scorer.score("The capital of France is Paris.")
    print(f"Mean confidence: {result.mean_top1_prob:.1%}")
"""

from __future__ import annotations

from typing import Optional

from .extractor import HuggingFaceExtractor
from .flags import flag_transmissibility
from .schema import ConfidenceRecord


class ConfidenceScorer:
    """High-level interface for teacher-forced confidence analysis.

    Wraps :class:`HuggingFaceExtractor` with a simpler API and sensible
    defaults.  Loads a HuggingFace causal language model and measures
    P(actual_token | context) at every position in a single forward pass.

    Args:
        model: Any HuggingFace causal LM identifier.  Defaults to ``"gpt2"``.
        revision: Model revision / branch.  Defaults to ``"main"``.
        dtype: ``"float16"`` or ``"float32"``.  ``None`` lets the extractor
            choose automatically.

    Example::

        >>> scorer = ConfidenceScorer("gpt2")
        >>> result = scorer.score("The capital of France is Paris.")
        >>> print(f"Confidence: {result.mean_top1_prob:.1%}")
        Confidence: 42.3%
    """

    def __init__(
        self,
        model: str = "gpt2",
        revision: str = "main",
        dtype: Optional[str] = None,
    ):
        self._extractor = HuggingFaceExtractor(
            model_name=model,
            revision=revision,
            dtype=dtype,
        )

    # -----------------------------------------------------------------
    # Core API
    # -----------------------------------------------------------------

    def score(
        self,
        text: str,
        category: str = "",
        label: str = "",
    ) -> ConfidenceRecord:
        """Score a text and return a :class:`ConfidenceRecord`.

        Runs teacher-forced analysis: feeds *text* through the model in one
        forward pass and measures ``P(actual_token)`` at each position.

        Args:
            text: The text to analyse.  Must be at least 2 tokens long.
            category: Optional category label (e.g. ``"fact"``, ``"claim"``).
            label: Optional human-readable label.

        Returns:
            A :class:`ConfidenceRecord` with per-token analysis, summary
            statistics, and model metadata.
        """
        return self._extractor.analyze_text(
            text=text,
            category=category,
            label=label,
        )

    def score_and_flag(
        self,
        text: str,
        category: str = "",
        label: str = "",
        thresholds: Optional[dict] = None,
    ) -> tuple[ConfidenceRecord, list[str]]:
        """Score a text and return both the record and transmissibility flags.

        Convenience method combining :meth:`score` with
        :func:`~confidence_cartography.flag_transmissibility`.

        Args:
            text: The text to analyse.
            category: Optional category label.
            label: Optional human-readable label.
            thresholds: Override default flag thresholds.  Keys:
                ``confidence_ratio_threshold``, ``low_confidence_threshold``,
                ``high_entropy_threshold``.

        Returns:
            Tuple of ``(ConfidenceRecord, list_of_flag_strings)``.
        """
        record = self.score(text, category=category, label=label)
        flags = flag_transmissibility(record, thresholds=thresholds)
        return record, flags

    def compare(
        self,
        text_a: str,
        text_b: str,
    ) -> dict:
        """Compare confidence between two text versions.

        Useful for checking which of two phrasings the model finds more
        natural (e.g. *"Berenstain Bears"* vs *"Berenstein Bears"*).

        Returns:
            Dict with keys ``record_a``, ``record_b``,
            ``confidence_ratio``, and ``flags``.
        """
        return self._extractor.compare_versions(text_a, text_b)

    # -----------------------------------------------------------------
    # Properties & lifecycle
    # -----------------------------------------------------------------

    @property
    def model_name(self) -> str:
        """The loaded model's HuggingFace identifier."""
        return self._extractor.model_name

    @property
    def device(self):
        """The device the model is loaded on (cpu / cuda / mps)."""
        return self._extractor.device

    def unload(self) -> None:
        """Free GPU / system memory held by the model."""
        self._extractor.unload()

    def __repr__(self) -> str:
        return f"ConfidenceScorer(model={self.model_name!r}, device={self.device})"
