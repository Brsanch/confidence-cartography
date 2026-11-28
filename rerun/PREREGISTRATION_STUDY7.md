# Preregistration, study 7: retest of the study-6 health lead with non-negation pairs

Written 2026-11-27, **before any study-7 sentence was written or scored.** Study 6's exploratory health subset
(36 YouGov 2024 health myths) gave a two-way β = 1.65 (p = 0.044, uncorrected), the only lead toward the
era-binding idea. 35 of its 36 pairs compared a myth with "It is not true that <myth>.", and the review found the
era prompt interacts with that negation format. Study 7 asks whether the lead survives when the comparison
sentence is a positive statement of the correct fact.

**This is not an independent replication.** It uses the same items and the same human age data as study 6; it
tests only whether the health signal was a wording artifact.

## Items
- The study-6 health items (`rerun/items6.json`, poll Common_Health_Beliefs) whose myth statement is false
  (35 items; 3X, whose statement is true, is dropped).
- Human measure h per age group: unchanged from study 6.
- **False sentence:** the myth as in study 6 (e.g. "Sugar makes children hyperactive.").
- **True sentence:** a positive statement of the correct fact, written by an agent that sees only the myth
  statements (no ages, percentages or scores), by these rules: same subject as the myth; states what is actually
  true; contains no negation word ("not", "no", "never", "n't", "neither", "nor", "without", "cannot", "fails",
  "myth", "false", "untrue"); one sentence of similar length to the myth. Saved to `rerun/study7_true.json` and
  committed before scoring.

## Scoring and test
Identical to study 6: `rerun/score6.py` (era prompts "The following was written in {year}.\n" at 2014/2002/1985/
1967 for this 2024 poll, plus the secondary template and no prompt), Pythia 160M–12B, sentence tokens only.
- **Primary (Pythia-12B):** two-way fixed-effects β of D̃ on h̃, within-item permutation of age labels (10,000),
  two-sided, item bootstrap 95% CI, plus the correlation r(h̃, D̃).
- **Success criterion:** β > 0 with p < 0.05. Study 6's health β (1.65) is the benchmark for size.
- Secondary: second template; all sizes with Holm; the study-6 negation-pair result on the same 35 items for
  direct comparison.
