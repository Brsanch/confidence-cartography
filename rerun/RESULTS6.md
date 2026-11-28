# Study 6 results (2026-11-27): era prompts vs age-group differences

*Preprint. Not peer reviewed.*

Preregistered in `PREREGISTRATION_STUDY6.md` (amendments 1–2, before scoring). Adversarial AI review (separate session):
its report (not distributed in this repository); it reproduced `results6.json`, re-scored 12B exactly, and
found the null informative. Its scripts and extra 12B scores (dense years, placebo prompts, era sanity pairs) are
in `rerun/study6_review/`.

## Bottom line
Pythia holds era knowledge and an era prompt reliably brings it out, but that knowledge does **not** predict how
YouGov age groups differ in choosing the false answer. At Pythia-12B the preregistered two-way fixed-effects
coefficient is **β = 0.05 (permutation p = 0.95, 95% CI −2.0 to 1.7)**; as a correlation, **r = 0.005
(95% CI −0.17 to 0.22; above about 0.25 ruled out after correcting for noise in the human data)**, verified by the
main analysis. Null at all seven sizes. Study 6 gives no support to the era-binding idea as operationalised.

## The test was sensitive (review)
- **Human age gradients are mostly signal:** median binomial SE per cell 0.030 against an SD of 0.066 for the
  item-specific age pattern; 71–85% signal (Mandela 0.91, health 0.79, civics 0.44–0.62).
- **Era prompts produce structured item-specific shifts:** across 14 prompt years (1955–2020) 89% of the
  item-specific variance follows a smooth curve (15% with shuffled years); odd vs even years agree at r = 0.96.
- **The manipulation works:** on 16 pairs with era-specific answers written for the check, the model moved toward
  the period-correct answer in 16 of 16 (mean +2.9 nats, 1985 vs 2010).

## The clearest item runs the other way
"Nelson Mandela died in prison in the 1980s": the model's preference for it falls from about +5 nats under
1955–1985 prompts to −1.3 under 2020, while among people it is chosen by 21% of 18–29s and 4% of over-65s (33% and 5% of those choosing it or the correct answer). Having
lived through the era goes with fewer of that era's false answers, not more. Without this item, β = 0.74 (p = 0.13,
r = 0.095, CI −0.07 to 0.25).

## Subsets (12B, exploratory, uncorrected)
| subset | n | β | p |
|---|---|---|---|
| Mandela | 9 | −4.3 | 0.005 (driven by the Mandela death item) |
| civics | 16 | 1.25 | 0.14 |
| health | 36 | 1.65 | 0.044 |

**Correction (study 7 review, 2026-11-27):** the health p-value is too optimistic; under nulls that keep the
smoothness of age and era patterns it is 0.11–0.22, and study 7 found the lead does not survive (see
`RESULTS7.md`). Original text: the health signal is the only lead toward the hypothesis (also 2.1, p = 0.028, with the second template; positive
at 6 of 7 sizes), but it does not survive correction and needs a preregistered retest with non-negation pairs.

## Limits (review)
- **The prompt measures anachronism, not memory.** "The following was written in {year}" asks what text from that
  year would say; the hypothesis concerns what someone who formed memories then believes now. The null covers
  era-conditioned text statistics, not every form of era binding.
- 35 of 36 health items are negation pairs, and the era prompt interacts with that format, adding noise.
- Item counts are 16 civics and 36 health (amendment 2 says 17 and 35). A saved 403 page was removed from
  `study6_sources/`. Civics age gradients may partly reflect careless answering by young panelists (untested).
