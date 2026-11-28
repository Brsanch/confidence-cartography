# confidence-cartography toolkit

Teacher-forced token confidence for causal language models: the probability a model assigns to each token of a text,
in one forward pass.

**Preprint. Not peer reviewed.** This package accompanies the corrected preprint in the parent repository
(`../paper/`).

> **Read this first.** The research result this package was first built to reproduce, a correlation between model
> confidence on Mandela Effect items and human false-belief prevalence, was **withdrawn** (see `../CORRECTIONS.md` and
> the paper). `evaluate_mandela_effect` implements the withdrawn version 1.0.0 method and is kept for reference only.
> `evaluate_medical_myths` measures a preference for true facts over invented falsehoods, not myth detection. The
> "transmissibility" flags in `flags.py` are heuristics, not a false-belief detector. The per-token extraction engine
> (`ConfidenceScorer`, `HuggingFaceExtractor`) is unaffected. The targeted-resampling module (`resampler.py`) implements a
> strategy whose claimed advantage over best-of-N (3-5x lower compute) was also withdrawn (`../CORRECTIONS.md`, CORR-1);
> it is kept for reference only.

## Install and use

```bash
cd toolkit
pip install -e ".[dev]"     # not published on PyPI
pytest
```

```python
from confidence_cartography import ConfidenceScorer

scorer = ConfidenceScorer("gpt2")  # any Hugging Face causal LM
result = scorer.score("The capital of France is Paris.")
print(f"Mean confidence: {result.mean_top1_prob:.1%}")
```

Optional extras: `viz` (matplotlib), `ollama` (Ollama backend), `cli` (the `cartography` command).
