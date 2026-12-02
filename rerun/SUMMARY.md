# Confidence cartography reruns, studies 1–7: summary (2026-11-28)

*Preprint.*

Seven preregistered studies, run November 22–27, 2026, after an AI-assisted audit found that the published
correlation (Zenodo v1.0.0) did not hold. The corrected paper, version 1.1 (doi:10.5281/zenodo.24455433,
published 2026-11-22), reports the audit and studies 1–2; studies 3–7 are reported
  in the version 1.2 manuscript (`paper/`) and in `RESULTS3.md` … `RESULTS7.md`. Preregistrations: `PREREGISTRATION*.md`; adversarial
reviews (by separate AI review sessions; reports not distributed in this repository, reproduction scripts in `*_review/` folders).
Each result was re-run by such a reviewer, who reproduced the analysis.

**How preregistered.** Studies 1–3, 6 and 7 committed hypotheses, items, scoring and analysis before any model
scoring. Studies 4 and 5 reused study 3's scores; their plans were committed before any corpus count or analysis.
Exceptions noted in the RESULTS files: study 2's exclusion rules were written with survey percentages visible (no
scores); study 4's keywords were written after study 3's results and were not blind; study 6's plan was written
after one item's age breakdown had been read; commits were local until after scoring, so timestamps are
self-attested.

All scores are summed natural-log probabilities under Pythia (160M to 12B), with the beginning-of-text token
prepended so every word is scored; Pythia-12B is the primary model. Only Pythia was tested.

## The question
Does a language model's preference for a false statement track how widely people hold the corresponding false
belief? Version 1.0.0 said yes (rho up to 0.72 on 13 Mandela Effect items). Of those 13, 11 had no sourced
prevalence (9 hand-entered values and 2 attributed to a YouGov poll that never asked them), and the score was a
length-biased mean probability that skipped the first word.

## What was found

### Across questions: no evidence beyond item difficulty (studies 1–2)
Human prevalence here is the share choosing the false answer out of those choosing it or the correct one.
- **Study 1** (17 items with prevalences checked against their sources): rho = 0.20, p = 0.43, 95% CI −0.40 to
  0.69. Null, and too small to detect a weak effect.
- **Study 2** (88 new source-verified items): rho = 0.26, p = 0.016, 95% CI 0.05 to 0.44. In a post hoc
  decomposition (not preregistered) the association cannot be separated from item difficulty: holding fixed how many people know the right answer, the share
  choosing the specific false answer no longer predicts the model (partial rho = 0.05, p = 0.64; approximate 95% CI
  −0.16 to 0.26, so a weak effect is not excluded). The mirror partial (percentage answering correctly given prevalence)
  is also null (−0.09, p = 0.39); the two predictors correlate −0.81 (`rerun/decomposition2.py`). The effect is a step carried by easy quiz items with
  implausible wrong options; among items with prevalence ≥ 0.15 (n = 55) rho = 0.04, and folk misconceptions show
  nothing (rho about −0.10 to 0.05).

### Within a question: the model's wrong answers follow people's (study 3)
Comparing the wrong answers of the same question, where difficulty cancels: Pythia gives more probability to the
wrong answers more people choose. 12B: b = 1.67 nats per unit of ln(popularity), permutation p ≤ 0.0001, 95% CI
1.05 to 2.31; positive at all sizes (readouts of the same items). This is on mostly quiz-style items (72 of 75 questions; the 11 YouGov questions alone give p = 0.52). A context-free score of the answer phrase accounts for about a fifth to a third of it, in a post hoc control (1.33, 1.32 or 1.09 depending on the score; for long clause-like answers this may over-control): with the 1.09 version, b = 1.09 (p = 0.0001 at 10,000 permutations, CI 0.51 to 1.73), though a
rank-based version of the same check is borderline (p = 0.07). At 160M the effect is mostly that prior.

### Is it shared association in text? Partly; the rest is unresolved (studies 4–5)
- **Study 4**, Pile counts: with answer frequency and the co-occurrence of one question keyword with each answer
  controlled, b = 1.36 (p = 0.0002, CI 0.83 to 1.93). For short answers, co-occurrence predicts both people and the
  model and accounts for about a third of the match (possibly inflated: the keywords were not blind). The keyword
  measure is noisy (two keywords agree at r ≈ 0.74), so better measurement could change the picture substantially (the correction for noise is unstable, so the direction is not settled). With
  frequency, co-occurrence and the answer-phrase prior all controlled, b = 0.84 (CI 0.28 to 1.51), and that remainder
  comes entirely from short answers (longer answers: b = 0.05, CI about −1 to 1.4).
- **Study 5**, up to three blind keywords per question (68 of 75 had three): the keywords were mostly generic and the measure behaved like
  answer frequency, so it could not settle the question (b = 1.51). Co-occurrence robustly predicts people's
  choices; for the model it cannot be separated from frequency.

### Proposed mechanisms: no support so far (studies 5–7)
- **Weak memory** (wrong answers win when the true memory is weak), study 5: both preregistered model-side
  interactions had intervals including 0 (−0.43, CI −1.48 to 0.30; −0.98, CI −2.44 to 0.18); the test could detect
  only an interaction about as large as the main effect; and the direction they pointed came from how memory
  strength was measured (margin over the best wrong answer). Measured against the average wrong answer, they vanish
  (−0.07, −0.04). Human side: at most a weak hint (−0.055, CI −0.115 to 0.015).
- **Era binding** (false memories are tied to the period they formed in), study 6: era prompts ("The following was
  written in 1985.") reliably bring out era knowledge (16 of 16 era-specific test pairs moved toward the
  period-correct answer), but they do not predict how YouGov age groups differ on 67 items: r = 0.005, with
  r above about 0.25 ruled out. The clearest item runs the other way: "Mandela died in prison in the 1980s" is
  favoured by the model under 1980s prompts (period-correct text of that time) but chosen by 21% of 18–29-year-olds
  and only 4% of over-65s (33% and 5% of those choosing it or the correct answer). The prompt measures what text from a year would say, not what people who formed
  memories then believe now.
- **Health lead**, study 7: an exploratory signal in study 6's health myths was retested on the same items and age
  data with different comparison sentences (not an independent replication). β = 1.85, p = 0.099, CI −1.77 to
  5.27: the criterion was not met, and the interval cannot separate no effect from study 6's size. None of the
  signal was on the myth side, and study 6's original p-value was too optimistic once the smoothness of age and era
  patterns is respected (0.044 becomes 0.11–0.22).

## Where things stand

| claim | status |
|---|---|
| Model confidence tracks how widely a false belief is held (across questions) | Withdrawn: not replicated at the claimed size; the weak remaining association is consistent with item difficulty |
| Within a question, the model's wrong answers follow people's choices | Supported for Pythia on quiz-style items (not shown for the YouGov subset or folk misconceptions): b ≈ 0.8–1.7 at 12B depending on controls; the remainder after all controls is in short answers (long answers may be over-controlled) |
| That match is shared question–answer association in text | Partly; how much is unresolved |
| Wrong answers win when memory is weak | No support (underpowered test, so inconclusive) |
| False memories are bound to the era they formed in | No support as reachable by era prompts |
| An exploratory health signal in era prompts predicts age differences | Not supported: the retest missed its criterion; inconclusive (CI includes 0 and the earlier estimate) |
| Misquotes win because they are heard more often (phrase frequency) | Not tested adequately: two attempts used phrase counts too crude to decide |

## Practical meaning
Pythia's errors resemble people's errors in a modest, specific way: among the wrong answers to a survey question,
it tends to give more probability to the ones people choose more, partly because both favour common words and
answers associated with the question's topic. That is not a calibrated false-belief sensor, and none of the
evidence shows the model has absorbed human misconceptions as such. Whether the pattern can be used to predict a
model's wrong answers in practice was not tested.

## What would move it forward
- **Phrase-frequency test:** misremembered quotes, titles and names with survey splits for a specific false
  wording, compared with full-phrase counts of the false and true versions in the training corpus. Needs more items
  than existing polls provide.
- **Association:** a preregistered specific measure (rare, case-folded keywords with exact counts, or weighted by
  pointwise mutual information).
- **New survey data:** questions designed so that people's favourite wrong answer is not the one most associated in
  text, which would separate shared association from anything else.
- **Other model families,** if any of the above turns up something.

## Method lessons from the reruns
- Check every prevalence against a fetched primary source: in the post-publication item pool, 16 of 36 values were
  wrong and 12 had no source. The original result needed unsourced prevalences and its item selection; the old
  scoring contributed on those items but does not produce the result on sourced items.
- Score with a beginning-of-text token and summed log-probability, so every word counts and length does not
  favour short sentences.
- Compare within a question where possible; across questions, difficulty dominates.
- Define memory strength independently of the spread of the wrong answers.
- For four-level age and era patterns, use a null that keeps their smoothness, and preregister the coefficient on
  the sentence the hypothesis is about.
- infini-gram co-occurrence counts need `max_clause_freq` = 500,000; at the default, estimates for frequent terms
  can fall to 0.
