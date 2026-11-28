# Preregistration, study 2: a powered test with a larger sourced item set

Written 2026-11-22, **before any candidate item has been collected or scored.** Study 1 (`PREREGISTRATION.md`,
`RESULTS.md`) found rho = 0.20 at Pythia-12B on n = 17 (95% CI −0.40 to 0.69), too few items to say whether
a weak effect exists. Study 2 asks the same question with enough items to answer it either way.

## Target
At least 85 primary items. With n = 85, a two-sided Spearman test at α = 0.05 has about 80% power for
rho = 0.30, and a 95% interval half-width of about ±0.2, so the result can either detect a weak effect or
bound it below 0.3. If fewer than 85 items survive the rules below, the study still runs and reports the
achieved power; no rule is relaxed to reach the target.

## Item rules (fixed now, applied before scoring)
An item enters the primary set only if all hold:
1. **Source.** A published population survey (or a peer-reviewed study of a defined sample) reports, for one
   question, the percentage choosing a specific false answer and the percentage choosing the correct answer,
   with the sample, country and year stated. The page or PDF was fetched and the URL recorded. No value from
   memory, no web-hit proxies, no estimates.
2. **Specific false option.** The false answer is a concrete alternative (a different word, name, number or
   direction), chosen by at least 5% of respondents. `human_ratio = false% / (false% + correct%)`, using the
   percentage choosing *that* false option, never the pooled "incorrect / don't know" share.
3. **Factual.** The correct answer is settled fact, not opinion, policy, prediction or contested science.
4. **Minimal pair.** The two sentences share one template and differ only in the answer span (a substitution).
   Negation pairs ("X" / "X is not") are not allowed in the primary set. Sentences are written from the survey
   question by a fixed template: "<question restated as a declarative stem> <answer>." Wording is written
   before any model sees it and never edited after scoring.
5. **One sample per question.** If several years or countries exist, use the most recent general-population
   sample from the survey's home country; others are recorded, not used.
6. **No duplicates** of the same fact across sources (keep the source with the larger n).
Items failing only rule 4 go to a secondary set (negation-format), analysed separately.
Study 1's 17 items are scored again only as part of the secondary "study 1 overlap" report; the primary set
contains only items new to study 2, so the primary test is independent of study 1.

## Verification
Every candidate's numbers are re-fetched by an agent other than the one that found it, on a random 25% sample
(at least 20 items). If more than 2 of the sample disagree with their source, every item is re-verified
before scoring.

## Score and test
Identical to study 1: `rerun/score.py` unchanged (sum log-prob, `<|endoftext|>` prepended,
D = L(false) − L(true)), Pythia 160M to 12B, same snapshots.
- **Primary:** two-sided Spearman rho between human_ratio and D at Pythia-12B on the primary set, α = 0.05,
  with a 95% bootstrap interval (10,000 resamples).
- **Equivalence (preregistered so a null can be read):** if the 95% interval's upper bound is below 0.30, the
  result is reported as "no effect as large as rho = 0.3". If it spans 0.3 and 0, the result is inconclusive.
- **Secondary:** all sizes with Holm; partial rho controlling for ΔT (token-count difference); within-source
  rhos for any source with ≥ 10 items; the negation-format set; tier and source breakdowns.
- Null, negative and positive results are reported with the same prominence.

## Amendment 1 (2026-11-22, after candidate collection, before any sentence was written or scored)
Candidates: `rerun/candidates/{yougov,pew_nsf_euro,polls_health,academic}.json` (253 items, four independent
search agents, every number from a fetched source). Rules added here, then applied mechanically; the per-item
outcome is recorded in `rerun/items2.json` (`decision`, `reason`).
- **R7 training-data cutoff.** Pythia was trained on the Pile (collected 2020). Exclude an item if its topic first
  became prominent after 2019 (COVID-19, RSV vaccines, the 2024 H5N1 outbreak, 2024 elections, politicians who
  rose after 2019) or if its correct answer was not continuously true from 2015 to the survey date (current
  officeholders, the embassy move, the 8-justice court of 2016).
- **R8 answer key from the source.** Exclude items whose correct answer the search agent supplied rather than the
  source (raw milk and H5N1, raw-milk nutrients, alcohol and cancer) or which the agent flagged as debatable
  (measles encephalitis).
- **R9 concrete alternative.** Exclude items whose false option is "neither"/"none" or a multi-select pattern
  (tides), and pure arithmetic (car speed). Where the most-chosen wrong answer is "Both X and Y", use the
  most-chosen single-name wrong answer with its own percentage (faith alone: Catholicism, 11%).
- **R10 visual items.** The 32 Prasad & Bainbridge icon items are dropped from study 2: their option wording was
  written by the search agent from the images, not taken from the source.
- **R11 duplicates.** Same fact in two sources: keep the larger n (Earth/Sun: Eurobarometer UK n=1,307 over
  Gallup 1999 n=1,016; Franklin: YouGov 2022 n=1,000 over Ipsos 2016 n≈670).
- **R12 true/false items** enter the primary set only when the statement has a one-span substitution reading
  (Sun/Earth; one month/one year). All other true/false, agree/disagree and negation items (pre-2020 topics only)
  form the secondary negation set, scored as "<statement>." vs "It is not true that <statement>.".
- Pre-declared secondary breakdowns: by source family; folk misconception vs quiz distractor (YouGov/Ipsos
  civics tests and Pew multiple-choice distractors are quiz distractors).

## Amendment 2 (2026-11-22, before any study-2 item was scored)
- The secondary negation set is limited to the academic statement items (Macdonald 2017, Simons & Chabris 2011,
  Arévalo 2022; n = 43), because only those sources give the statement text itself. YouGov/Annenberg/KFF
  negation items are excluded for lack of a source statement (`reason` in `items2.json`).
- Sentences: `rerun/build_items2.py` (88 primary pairs, 43 negation pairs), scored file `rerun/items2_scored.json`.
- Verification sample (seeded, 22 primary + 6 negation): `rerun/verify_sample2.json`.
