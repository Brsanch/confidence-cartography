# Preregistration, study 3: within-question test of wrong-answer popularity

Written 2026-11-22, **before any study-3 sentence was written or scored.** Studies 1 and 2 compared different
questions, so item difficulty confounded them: study 2's positive result (rho = 0.26) disappeared once the share
answering correctly was held fixed (partial rho 0.05). Study 3 compares the wrong answers *within the same
question*, where difficulty is identical, and asks: **does the model give more probability to the wrong answers
that more people choose?**

## Items (fixed by rule)
- Questions: the 88 study-2 primary items (`rerun/items2.json`, decision = primary), with their source
  percentages from `rerun/candidates/*.json`.
- Wrong options: every substantive wrong option the source lists with a numeric percentage of at least 1%.
  Excluded: "not sure", "don't know", "no answer", "refused", "something else", "neither", "both …", "none",
  and values reported only as "<0.5" or "<1".
- A question enters if it has at least two wrong options with *different* percentages.
- Each option is written into the question's study-2 sentence frame (`build_items2.py`, `PAIRS`), changing only
  the answer span, in `rerun/build_items3.py`, before any model sees it. The study-2 false and true spans are
  reused unchanged. Grammar fixes inside the span (article, capitalisation) are allowed; nothing else.
- The correct option is scored too, for a descriptive sanity check only.

## Score
`rerun/score.py`, unchanged in method: each sentence's summed natural-log probability with `<|endoftext|>`
prepended (L), token count T. Pythia 160M–12B, same snapshots.

## Primary test (Pythia-12B)
For every unordered pair of wrong options (i, j) within a question, taken once in listing order:
ΔL = L_i − L_j, Δp = ln(pct_i) − ln(pct_j), ΔT = T_i − T_j. Fit, by least squares through the origin,
**ΔL = b·Δp + c·ΔT** (antisymmetric, so no intercept). The length term absorbs the fact that longer sentences get
lower summed probability.
- **Primary statistic:** b. b > 0 means more popular wrong answers get more model probability, at equal length.
- **Primary p-value:** within-question permutation test. Within each question, permute the percentages among that
  question's wrong options (lengths and sentences fixed), refit b, 10,000 permutations, two-sided
  p = share of |b_perm| ≥ |b_obs|. α = 0.05.
- **Interval:** 95% question-cluster bootstrap of b (10,000 resamples of questions).

## Secondary
- Per-question concordance c_q = (concordant − discordant) / pairs, using L with no length control, and a
  Wilcoxon signed-rank test of c_q against 0.
- The same concordance on equal-length pairs only (ΔT = 0).
- b at every size, with Holm correction.
- b by source family, and quiz-distractor vs folk items as labelled in study 2.
- Sanity check: share of questions in which the correct option has the highest L among all options.

## What a result would mean
- b > 0 and significant: the model prefers the wrong answers people prefer, which item difficulty cannot explain.
  It still would not show *why*: popular wrong answers are often the more plausible ones (near-misses), so a
  positive b supports "the model's errors resemble people's errors", not specifically "absorbed from people".
  Path 2 (corpus frequency) is the follow-up that could separate those.
- b ≈ 0 with a tight interval: no evidence the model tracks which wrong answers people choose.
- Power, stated before results: with about 70 questions and 2–4 wrong options each, the test should detect a
  modest within-question association, but no formal power analysis was run. The interval is reported either way.

## Amendment 1 (2026-11-22, after writing the sentences, before any study-3 scoring)
- Spans may be minimally reworded to fit the frame while keeping the option's claim (e.g. "The recovery period
  after being sick" → "…during which someone is recovering after being sick"). Options that cannot fit the frame
  without changing their claim, or only ungrammatically, are excluded and listed in `items3.json`
  (`not_fittable`): 7 options, including "1 term" ("at most one four-year terms").
- Result: 76 questions, 217 wrong options. Sentences: `rerun/items3.json`; scored file `rerun/items3_scored.json`.

## Amendment 2 (2026-11-22, after the independent sentence check, before any study-3 scoring)
The check (`rerun/verify3_results.json`) found all percentages correct and 2 blocking problems:
- polls_health_036: "Children need a dose every year of the MMR vaccine…" is awkward only for that option, which
  would bias against it. The option is excluded as not fittable (re-framing one question is not allowed by the
  rules); the question drops.
- pne_050: its most popular wrong answer, "Both Protestantism and Catholicism" (23%), is excluded by the
  preregistered "both …" rule. The rule is kept as written; the question stays dropped.
Four minor wording issues (term-limit "four four-year terms", "Last Supper of Jesus", short "Day of Atonement",
pne_047 plural frame) are recorded and left unchanged. Final: 75 questions.
