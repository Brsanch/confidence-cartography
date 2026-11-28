# Study 7 results (2026-11-27): health lead retested with non-negation true statements

*Preprint. Not peer reviewed.*

Preregistered in `PREREGISTRATION_STUDY7.md`. Adversarial AI review (separate session): its report (not distributed in this repository)
reproduced `results7.json`; its rescoring of the 410M readout agreed to within 0.002 nats and found no fatal problems. Its scripts are in
`rerun/study7_review/`. Not an independent replication: same 35 items and age data as study 6.

## Bottom line
**The health lead does not survive.** Pythia-12B: β = 1.85, permutation p = 0.099, 95% CI −1.77 to 5.27,
r = 0.14; the preregistered criterion (p < 0.05) is not met. The interval contains both 0 and study 6's estimate,
so these items cannot settle the question either way, and three further findings weaken the lead:
- **None of the signal is on the myth side** (re-computed in the main analysis). Era binding predicts the myth
  itself becomes more probable under the era prompt of the age group that holds it more. The myth sentence's own
  coefficient is −0.27; all of the positive β comes from the true sentence (+2.12 in study 7, +1.45 in study 6).
- **The permutation null was too lenient.** Shuffling four age labels ignores that both the human age pattern and
  the era pattern are smooth. Under nulls that keep that smoothness, study 7's p is 0.22–0.33, and study 6's health
  p of 0.044 becomes 0.11–0.22.
- **It rests on a few items.** Dropping the three most positive items gives β = −0.54; dropping the three awkward
  true statements gives 1.20 (p = 0.32). "Feed a cold, starve a fever" is the largest single contributor at 12B
  and at 410M.

## Numbers
| Pythia | 160M | 410M | 1B | 1.4B | 2.8B | 6.9B | 12B |
|---|---|---|---|---|---|---|---|
| β, positive true statements | 0.70 | −3.25 | 0.18 | 0.82 | 0.35 | 0.94 | 1.85 |
| β, study-6 negation pairs, same items | 0.21 | 0.50 | 0.11 | 1.43 | 0.07 | 0.73 | 1.19 |

The 410M value is not a numerical problem (re-scored on GPU and CPU in fp32 and fp64; scores agree within 0.002 nats and β within 0.001); under smoothness-preserving nulls it stays at p = 0.004 to 0.009 (`study7_review/check3.out`), and dropping its most influential item leaves β = −2.30 (p = 0.024 to 0.056; `check5.out`). It is an unexplained opposite-sign readout at one size, partly driven by one item. The seven sizes are correlated readouts, not independent tests.

## Note on the true statements
16 of 35 are negations in substance ("unchanged", "unrelated", "ineffective"), and they average 15 tokens against
8.7 for the myths; removing them leaves β = 1.50 (p = 0.35). The wording neither creates nor removes the signal.

## What a further test would need
Preregister the myth-side coefficient (not the difference) as the estimand, use a smoothness-preserving null, and
use new items with their own age data.
