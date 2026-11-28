# Study 5 results (2026-11-23): three-keyword association and the weak-memory hypothesis

*Preprint. Not peer reviewed.*

Preregistered in `PREREGISTRATION_STUDY5.md` (amendment 1 before counting). Adversarial AI review (separate session):
its report (not distributed in this repository); it reproduced `results5.json` byte for byte and found the
pipeline correct as preregistered. Its scripts, and the blind keyword agent's input, are in `rerun/study5_review/`.

## Bottom line
- **Weak-memory hypothesis, model side (H5b): no support.** The preregistered interactions pointed the predicted
  way (b_m −0.43, CI −1.48 to 0.30; e_m −0.98, CI −2.44 to 0.18) but included 0, the test could detect only an
  interaction about as large as the main effect, and the direction is an artifact: the preregistered memory measure
  (correct score minus the *best* wrong score) is low whenever the wrong answers are spread out, which also steepens
  the slopes. With the margin over the *mean* wrong score (uncorrelated with spread), b_m = −0.07 and e_m = −0.04
  (re-computed in the main analysis).
- **Human side (H5c): at most a weak hint.** Preregistered g_h = −0.055 (CI −0.115 to 0.015); one reasonable
  re-specification (adding frequency × human memory) excludes 0, another (single keyword) is null.
- **Better association measure (H5a): failed as a measure.** The blind keywords were mostly generic (median Pile
  count 3.9M vs 0.19M for study 4's), so the three-keyword average behaves like answer frequency (r = 0.74 with
  frequency) and dilutes the one specific keyword. Its 10% reduction of b (12B b = 1.51, CI 0.96 to 2.09) does not
  answer whether association explains the model–human match.

## Preregistered numbers (12B)
| test | estimate | 95% CI |
|---|---|---|
| H5a b with A3 | 1.51 (p = 0.0001) | 0.96 to 2.09 |
| H5a b, short spans (42 questions) | 1.50 | 0.86 to 2.14 |
| A3 coefficient (model) | −0.16 | −0.90 to 0.52 |
| H5b b_m | −0.43 | −1.48 to 0.30 |
| H5b e_m | −0.98 | −2.44 to 0.18 |
| H5c g_A (people) | 0.29 | 0.16 to 0.43 |
| H5c g_h | −0.055 | −0.115 to 0.015 |
| A3 reliability | mean pairwise r 0.55 (0.23 with frequency partialled out) | |

## What the review established
- Association predicts people's choices robustly (alone or with frequency, overall and in short spans). The
  negative frequency coefficient for people is suppression from collinearity; in short spans frequency alone
  predicts people as well as association does.
- Association alone does predict the model (b 1.67 → 1.16); it cannot be separated from frequency. "Association
  doesn't drive the model" is an overstatement.
- Study 4's keywords were not blind (written after study 3's results; one was the correct answer itself, one
  contained a wrong option), so its short-span advantage may partly reflect informed selection (untested).
- 463 of 618 counts are approximate; infini-gram is case-sensitive.

## What would settle the association question
A newly preregistered specific association measure: blind keywords restricted to rare terms (under about 1M Pile
occurrences) or weighted by pointwise mutual information, case-folded, with exact counts. For the weak-memory and
competition hypotheses, a memory measure independent of the wrong-answer spread, and many more items with
measured competitor strength (e.g. full-phrase counts of misquotes) or new survey data.
