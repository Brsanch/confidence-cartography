# Study 2 results (2026-11-22)

*Preprint.*

Preregistered in `PREREGISTRATION_STUDY2.md` (two amendments, committed before scoring). Adversarial AI review (separate session):
its report (not distributed in this repository) — no fatal problems; the analysis reproduces exactly.

## Bottom line
On 88 new, source-verified items, Pythia-12B prefers the true sentence less strongly on questions the public
finds hard: **rho = 0.256, p = 0.016, 95% CI 0.05 to 0.44** (the preregistered primary test is positive).
In a post hoc decomposition (not preregistered), that association **cannot be separated from item difficulty**. Holding fixed the share of people who know the answer,
the share choosing the specific false answer no longer predicts the model (partial rho 0.08, p = 0.46;
false% alone given correct%: 0.05, p = 0.64; mirror, correct% given prevalence: −0.09, p = 0.39; the two predictors correlate −0.81; see `decomposition2.py`). There is **no evidence, beyond item difficulty, that the model tracks how many people hold
a specific false belief**, which is the published paper's claim (a weak effect is not excluded: approximate 95% CI for the partial rho −0.16 to 0.26).

## Primary and secondary (Pythia, n = 88 primary)

| size | rho | p | Holm p | 95% CI | partial rho \| ΔT |
|---|---|---|---|---|---|
| 160M | 0.067 | 0.54 | 0.54 | [−0.16, 0.30] | 0.14 |
| 410M | 0.200 | 0.061 | 0.24 | [−0.01, 0.40] | 0.26 |
| 1B | 0.265 | 0.012 | 0.087 | [0.05, 0.46] | 0.33 |
| 1.4B | 0.202 | 0.060 | 0.24 | [−0.01, 0.40] | 0.24 |
| 2.8B | 0.191 | 0.074 | 0.24 | [−0.03, 0.39] | 0.23 |
| 6.9B | 0.237 | 0.026 | 0.13 | [0.03, 0.43] | 0.29 |
| **12B** | **0.256** | **0.016** | 0.096 | **[0.05, 0.44]** | 0.31 |

No growth with model size beyond 410M.

## The difficulty confound (12B; re-computed in the main analysis)
- human_ratio correlates −0.81 with correct% and +0.86 with false%: it mostly measures how few people know
  the answer.
- D vs correct%: −0.26 (p = 0.014). D vs false%: +0.16 (p = 0.14).
- Partial rho of D and human_ratio holding correct% fixed: 0.08 (p = 0.46). D and correct% holding false% fixed:
  −0.22 (p = 0.045).
- The effect is a step: easy items with absurd wrong answers (e.g. "Ramadan is a Jewish prayer for the dead")
  get a strong preference for the truth; among items with human_ratio ≥ 0.15 (n = 55), rho = 0.04.
- It sits in quiz distractors (n = 79, rho 0.27); folk misconceptions show nothing (n = 9–12, rho about −0.10 to 0.05).

## Robustness (from the review)
Length controls: rho 0.315. Leave-one-family/source-out: 0.21 to 0.33. Within-family ranks pooled: 0.26.
Pew religion items alone (n = 25): 0.13, p = 0.55; the rest: 0.27, p = 0.035.

## Secondary negation set (n = 43): uninformative
rho ≈ 0.5 at most sizes, but the sentence without "It is not true that" wins on 43 of 43 items at every size, and which
side carries that prefix follows the myth's direction (correlation 0.47 with human_ratio). Holding the side fixed
leaves 0.25 (p = 0.10). The template, not belief, drives it.

## Study 1 + study 2
Consistent (0.20, CI −0.40 to 0.69 vs 0.256, CI 0.05 to 0.44); pooled rho ≈ 0.25 (95% 0.05 to 0.43). Study 1's
null was a power problem. Study 1 shows the same difficulty pattern (D vs correct% −0.24, vs false% −0.01).

## Deviations noted by the review (minor)
Per-source breakdown done by search family (Pew religion 2019, n = 25, rho 0.13 reported above); three quiz/folk
labels wrong (two Eurobarometer items, polls_health_040); `kitkat_hyphen` excluded with a mismatched reason;
verification covered 28 of 131 items (21%, preregistered 25%), all OK; amendment 1 was written with survey
percentages visible but no model scores.
