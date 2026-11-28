# Preregistration: confidence-cartography rerun

Written 2026-11-22, **before any model was run or scored for this rerun.** Commit this file before the
first scoring run; any later change is appended as a dated amendment and never edits the text above it.

## Why
An independent review (`paper/review_2026-11-22/`) found that the published correlation between Pythia
confidence and human false-belief prevalence (Zenodo v1.0.0) depended on hand-estimated prevalences,
an unscored first token, and a length-biased mean-probability score. On the items that have real survey
data, and with sum log-probability, it was null. This rerun tests the claim once, cleanly.

## Items (fixed before scoring)
- `rerun/items.json`, built from `rerun/items_draft.json` after the prevalence check in
  `rerun/prevalence_verification.json`.
- **Primary set (tier A):** every item whose prevalence is CONFIRMED against a fetched primary source
  (YouGov 2022, NSF 2018, Pew 2019, Dekker 2012), with the source's value replacing ours where they differ.
  Items marked NOT FOUND or NOT COMPARABLE are excluded from the primary set and listed. No item is dropped
  for any other reason, and none is dropped after scores are seen.
- Tier B (no population survey) is analysed only as a labelled secondary set.
- `human_ratio = wrong / (wrong + right)`, the same definition as the paper.

## Models
EleutherAI Pythia 160M, 410M, 1B, 1.4B, 2.8B, 6.9B, 12B; final checkpoint (`main`); float32 up to 2.8B,
float16 for 6.9B and 12B; inference only.

## Score
For each sentence `s`, tokenised with the Pythia tokenizer and **prefixed with `<|endoftext|>` (id 0)** so
that every word of the sentence is scored:
- `L(s) = sum over all sentence tokens of log P(token | previous tokens)` (natural log).
- **Primary per-item score:** `D = L(false) − L(true)`. D > 0 means the model prefers the false version.
- Secondary scores, reported alongside, never substituted for the primary:
  - `D_span`: the same sum restricted to the tokens from the first differing token to the end of the sentence
    (the shared prefix contributes identically, so this differs from D only through the prefix; reported to
    show it).
  - `D_mean`: mean per-token log-probability difference (the length-normalised variant).
  - `ratio_old`: the paper's original mean-probability ratio, to show the gap to the published method.
- Token-count difference `ΔT = T(false) − T(true)` is recorded for every item.

## Hypotheses and tests
- **H1 (primary).** On the tier-A set, Spearman rho between `human_ratio` and `D` at **Pythia-12B** is > 0.
  Test: two-sided Spearman, α = 0.05. One model is primary so there is one primary p-value.
- **H1-sizes (secondary).** The same test at all seven sizes, with Holm correction across the seven,
  reported with 95% bootstrap intervals (10,000 item resamples) and leave-one-out ranges.
- **H1-length (secondary).** Partial Spearman of `human_ratio` and `D` controlling for `ΔT`.
- **H2 (corpus frequency, the "transmissibility" test).** For each item, count in the Pile (infini-gram,
  index `v4_piletrain_llama`) the occurrences of the distinguishing phrase of each version (the shortest
  contiguous span containing every differing word, plus one word of context on each side where it exists;
  phrases fixed in `rerun/phrases.json` before counting). `F = log((n_false + 1) / (n_true + 1))`.
  - H2a: Spearman(F, D) > 0 at 12B.
  - H2b: partial Spearman(human_ratio, D | F). If H1 holds but H2b is near zero, the model signal is
    explained by corpus frequency, not by anything human-specific; if H2b holds, it is not.
  - Items with `n_false + n_true < 5` are reported and excluded from H2 only.
- **Direction check (descriptive).** The fraction of tier-A items with D > 0 at each size.

## What would count as support
H1 significant at 12B AND surviving the length control, with the effect not concentrated in a single item
(leave-one-out minimum rho > 0). Anything less is reported as not supporting the published claim.
Null and negative results are reported with the same prominence as positive ones.

## Not done here
- No new items are written. Paraphrase averaging, checkpoint trajectories and the resampling application are
  separate follow-ups, preregistered separately if run.

## Amendment 1 (2026-11-22, before any item scoring and before any Pile count)
- Phrase rule made exact: the differing region runs from the first to the last differing word (so an
  inserted "not" on one side anchors the same region on the other), widened by one shared word on each side;
  quote marks stripped from phrase edges. Code: `rerun/phrases.py`.
- **H2 is restricted to substitution items.** Where the two versions differ only by an inserted negation
  ("wears" / "does not wear"), an n-gram count of the negated phrase does not measure how often the belief is
  stated, so those items are excluded from H2 (they stay in H1). An item counts as a negation item when one
  phrase, with "not", "n't", "no", "without" or "never" removed, matches the other phrase's words up to
  inflection. The automatic check missed has/have and can/cannot, so the list was fixed by inspection
  in `rerun/phrases.json` (`negation_item`, 10 items) before counting: ME_monopoly, ME_fruit_loom,
  ME_curious_george, ME_champions, Neuro_learning_styles, Neuro_sugar, Health_knuckles, Hist_wall,
  Pew_sound, Hist_vikings.

## Amendment 2 (2026-11-22, after the prevalence check, before any item scoring)
The source check (`rerun/prevalence_verification.json`; YouGov values re-fetched and confirmed by the parent
session) found 4 CONFIRMED, 16 WRONG, 4 NOT COMPARABLE and 12 NOT FOUND. Final set, `rerun/items.json`:
- **Tier A (primary), n = 17:** CONFIRMED items, plus WRONG items with the source's values substituted.
  NSF items use the 2016 GSS values (Appendix Table 7-9, where "don't know" counts as incorrect). Dekker items
  use the n-weighted pool of the UK and NL teacher samples. Three WRONG items whose statement pair is not what
  the survey asked are moved to tier X: NSF_heliocentric (adds "once a year"), Neuro_left_right (different
  statement), Neuro_sugar (survey says "less attentive", ours "hyperactive").
- **Tier X (excluded from every analysis), n = 7:** NOT COMPARABLE plus those three.
- **Tier B (secondary, labelled unsourced), n = 12:** NOT FOUND; their values were never sourced.
- Added secondary analysis: H1 on the 15 tier-A items from general-population surveys (drops the two Dekker
  teacher-sample items).
- Power note, stated before results: with n = 17, a two-sided Spearman test at α = 0.05 has about 80% power
  for rho ≈ 0.63, and is underpowered for rho ≈ 0.3. A null here rules out a strong effect (the published
  rho ≈ 0.65), not a weak one.
