# Version 1.0.0 scripts and data (withdrawn results)

**Preprint. Not peer reviewed.** These files are kept so the audit in `../CORRECTIONS.md` and the paper can be checked.
They produced the claims withdrawn in version 1.1: the Mandela Effect correlation, the false-belief "sensor" framing,
and the scaling, training and targeted-resampling results. **Do not cite numbers from these scripts as findings.**

- `src/`: the original engine and experiment scripts (`src/experiments/exp_*.py`). Paths now resolve relative to this
  folder; saved result files from the original runs are not included.
- `data/mandela_effect.json`: the 13 Mandela item texts (popular and correct versions) only. The version 1.0.0
  prevalence values are hard-coded in `src/experiments/exp_mandela_calibration.py` and `src/experiments/exp_mandela_expanded.py`
  (the latter, titled "Push to Significance", labels them "web hit proxy + domain estimate"). **Most were hand-entered or
  untraceable** (see paper, section 2.1). The `citation` field in that JSON file cites version 1.0.0, whose central
  result is withdrawn.
- `data/medical_claims.json`, `data/fact_pairs/`: the medical and truth-benchmark pairs; most "misconceptions" are
  invented falsehoods, not circulating myths.
- The Medicaid and state-validation experiments of the original repository are not included.
