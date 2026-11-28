# Study 3 results (2026-11-22): wrong answers compared within the same question

*Preprint. Not peer reviewed.*

Preregistered in `PREREGISTRATION_STUDY3.md` (two amendments, both before scoring). Adversarial AI review (separate session):
its report (not distributed in this repository); it reproduced `results3.json` byte for byte and found no
deviation from the preregistration. The reviewer's context-free answer scores and scripts are in
`rerun/study3_prior/`.

## Bottom line
Within a question, where difficulty is identical, **Pythia tends to give more probability to the wrong answers that
more people choose** (a weak-to-moderate tendency: mean within-question rank correlation +0.275), on mostly quiz-style items (72 of 75 questions; 3 are folk misconceptions). The 11 YouGov questions alone do not show it (b = 0.90, permutation p = 0.52). At Pythia-12B (75 questions, 208 wrong-option pairs) the preregistered length-controlled
coefficient is **b = 1.67 nats per unit ln(popularity), permutation p ≤ 0.0001 (the permutation floor), 95% CI 1.05 to 2.31.**

Controlling for a context-free score of the answer phrase reduces it by a fifth to a third depending on the score (1.33, 1.32 or 1.09). For long, clause-like answers that score contains the whole claim, so this may over-control.
Controlling for each answer's score in a neutral frame ("The answer is …"), **b = 1.09, p = 0.0001 (95% CI 0.51
to 1.73; 10,000-permutation run saved in `study3_prior/review_12b_out.txt`).** That remainder holds from 410M up and survives the leave-one-out cuts (the prior-controlled estimates are weaker in the smaller subsets: Pew religion only p = 0.097, health family only p = 0.052, YouGov only p = 0.61). It supports "the model's wrong answers resemble people's wrong answers, beyond word frequency";
it does **not** show that the model absorbed human false beliefs, because both could follow the same associations
between question words and answers.

## Preregistered results

| Pythia | 160M | 410M | 1B | 1.4B | 2.8B | 6.9B | 12B |
|---|---|---|---|---|---|---|---|
| b | 1.02 | 1.36 | 1.62 | 1.78 | 1.66 | 1.73 | **1.67** |
| permutation p | 0.0009 | 0.0002 | 0.0001 | 0.0001 | 0.0001 | 0.0001 | **0.0001** |
| correct option scores highest | 51% | 63% | 73% | 75% | 75% | 79% | 77% |

Secondary: per-question concordance (no length control) +0.28 at 12B (Wilcoxon p = 0.002); on equal-length pairs
only (53 questions) +0.22, p = 0.077 at 12B (significant only at 160M–1B). The seven sizes are readouts of the
same 75 questions, not replications. The quiz-vs-folk comparison could not be run: only 3 folk questions qualify.

## Answer-word prior (review; 12B)

| model | b | p | 95% CI |
|---|---|---|---|
| preregistered | 1.67 | 0.0001 | [1.05, 2.31] |
| + prior, answer span alone | 1.33 | 0.0001 | [0.79, 1.90] |
| + prior, "The answer is …" | **1.09** | 0.0001 | [0.51, 1.73] |
| outcome = in-context minus prior | 0.97 | 0.0009 | [0.38, 1.60] |

- Popularity predicts the context-free prior (b = 0.70, p = 0.008): people tend to pick answers the model already
  finds likely out of context.
- At 160M the effect is mostly prior (1.02 → 0.39, p = 0.052); from 410M to 12B the remainder is about 0.9–1.1,
  all p ≤ 0.001, flat with size.
- Rank-based version: mean within-question Spearman +0.275 (p = 0.002) in context, +0.16 (p = 0.07) after the prior
  correction, so the remainder is solid in the preregistered regression and borderline in the rank test.

## Near-miss plausibility (review)
People favour wrong answers that are semantically close to the correct one (sentence-encoder similarity, b = +0.035,
p = 0.0004), but adding that similarity does not reduce the model coefficient (1.77; 1.00 with both prior and
similarity). Hypothesis, untested: people and the model both follow question–answer associations
(pilgrimage → Jerusalem, Sabbath → Saturday). Separating that from absorbed belief needs corpus counts that
distinguish statements of the false claim from co-occurrence (a corpus-count follow-up, studies 4 and 5).

## Robustness (review; the YouGov-only subset does not reproduce the effect)
Leave-one-question-out b 1.57–1.84 (0.97–1.26 with prior); leave-one-source-PDF-out 1.57–1.78; without the 21 Pew
religion questions 1.71 (1.45 with prior); without pairs involving an option ≤ 2% 1.88 (0.99, p = 0.0075, with
prior). YouGov alone (11 questions): b = 0.90 at 12B, permutation p = 0.52 (output of `study3_prior/robust.py`). Length coefficient −0.91 per token, uncorrelated with Δpopularity.

## Item-rule notes
pne_050 ("Both Protestantism and Catholicism", 23%) excluded by the preregistered "both …" rule, and "1 term" and
the MMR "dose every year" option excluded as not fittable; all decided before scoring. Commits were local until
pushed after scoring, so the timestamps are self-attested.
