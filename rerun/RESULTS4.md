# Study 4 results (2026-11-22): does Pile co-occurrence explain the model–human match?

*Preprint. Not peer reviewed.*

Preregistered in `PREREGISTRATION_STUDY4.md` (amendment 1 before analysis). Adversarial AI review (separate session):
its report (not distributed in this repository); it reproduced `results4.json` and found no fatal problems.
Its second-keyword queries and scripts are in `rerun/study4_review/`.

## Bottom line
Study 3's within-question match between Pythia's ranking of wrong answers and people's choices is **only partly
accounted for by Pile co-occurrence.** With answer frequency and single-keyword question–answer co-occurrence
controlled, the preregistered coefficient at 12B is **b = 1.36 (permutation p = 0.0002, 95% CI 0.83 to 1.93)**,
down from 1.67. For short answers (one or two words, 42 questions), where the counts are meaningful, co-occurrence
predicts both people and the model and accounts for about a third of the match (b 1.99 → 1.31); a residual
remains. Whether that residual reflects anything beyond association **cannot be settled** with a single-keyword
count, whose reliability is about 0.74; allowing for that noise, a better association measure could change the picture substantially (the noise correction is unstable). The preregistered reading ("not explained by association") is therefore **not** warranted.

## Preregistered results

| Pythia | 160M | 410M | 1B | 1.4B | 2.8B | 6.9B | 12B |
|---|---|---|---|---|---|---|---|
| b, no corpus controls | 1.02 | 1.36 | 1.62 | 1.78 | 1.66 | 1.73 | 1.67 |
| b, + frequency and co-occurrence | 0.83 | 1.01 | 1.23 | 1.40 | 1.28 | 1.41 | **1.36** |
| b, + those and the answer-word model prior | 0.26 | 0.64 | 0.71 | 0.79 | 0.82 | 0.87 | 0.84 |

12B coefficients: frequency 0.99 (CI 0.29–1.80), co-occurrence 0.16 (CI −0.38–0.64); stated-claim phrase count
adds nothing (0.22, CI −0.50–0.82), but its phrases are frame fragments and 128 of 215 are absent from the Pile,
so that null is uninformative. People's choices are predicted by co-occurrence (0.20, CI 0.10–0.30), not by
frequency.

## What the review changed (the main analysis re-computed the two key numbers)
- **Co-occurrence does predict the model** once it is not competing with frequency or once the spans are short:
  co-occurrence alone takes b from 1.67 to 1.16 (coefficient 0.82, CI 0.42–1.21); in short-span questions,
  co-occurrence 0.73 (CI 0.36–1.15) and frequency 0.05. The full-sample null for co-occurrence came from long
  clause-like answers, where all three counts are mostly zero.
- **The keyword is a weak point.** A second, independently chosen keyword for 44 questions agrees with the first
  at r ≈ 0.74 on pair differences, with large disagreements for generic keywords ("Senator", "planet").
- **Measurement noise.** An errors-in-variables correction is ill-conditioned: short-span b goes from 1.31 to 1.04 at an
  assumed reliability of 0.8, to −0.11 at 0.6 and to 5.1 at 0.4 (`study4_review/meas_out.txt`); the full-sample b barely
  moves (1.39 to 1.40 at assumed association reliabilities of 0.7 to 0.9 with frequency reliability 0.9; 1.27 to 1.34 with frequency reliability 1.0). The true reliability was not measured.
- **The b ≈ 0.84 left after all controls comes from short spans only**; in the 33 questions with a longer answer,
  b = 0.05 (CI about −1 to 1.4).
- Robustness of the residual b after frequency and co-occurrence: leave-one-family-out 1.27–1.35; one-word spans
  1.50; options with nonzero counts 1.13; second keyword 1.50; leave-one-question-out 1.26–1.44.

## What this leaves
Within a question, on mostly quiz-style items, Pythia's wrong answers follow people's, beyond answer frequency (not shown on the 11 YouGov questions alone). Part of that agreement,
about a third for short answers and possibly much more, is shared question–answer association in text, which also
predicts people's choices. Showing a mechanism beyond association would need a much better association measure
(several keywords or embedding-based co-occurrence over the Pile) or materials where association and human
popularity are deliberately pulled apart.
