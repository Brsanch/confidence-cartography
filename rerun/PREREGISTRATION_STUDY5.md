# Preregistration, study 5: a better association measure, and the weak-memory hypothesis

Written 2026-11-23, **before any study-5 keyword was written or count made.** Study 4 found that Pile
co-occurrence of one hand-picked question keyword with each answer explains part of study 3's within-question
model–human match (about a third for short answers), but the single-keyword measure is noisy (two-keyword
agreement r ≈ 0.75), so how much it can explain was left open.

## Hypothesis (Bryan, 2026-11-23)
People choose a wrong answer when their specific memory is weak and their general experience makes the wrong
answer feel more likely, so the "experience prior" wins. If a language model works the same way, then:
- **H5b (model):** the model's preference for the wrong answers people choose is stronger in questions where the
  model's knowledge of the correct answer is weak, and association drives the model's choice more there.
- **H5c (people):** association predicts people's wrong-answer choices more strongly in questions where few people
  know the correct answer.

## Data
Study 3's 75 questions and 215 wrong options (`rerun/items3.json`), study 3's Pythia scores (`rerun/scores3/`),
study 4's counts (`rerun/counts4.json`). No new model runs.

## Better association measure (H5a)
- **Keywords:** three per question, written by an agent that sees only the question sentence frames and the
  answer options (no percentages, scores or counts), by the rule "three distinct, specific content words or short
  phrases from the question, none appearing in any option". Saved to `rerun/study5_terms.json` before counting.
- **A3:** for each option, the mean over the three keywords of ln(1 + count of "keyword AND span" within 50 tokens),
  infini-gram `v4_piletrain_llama`, `max_clause_freq` = 500,000. Spans as in study 4 (leading articles stripped).
- Reliability is reported as the mean pairwise correlation of the three keywords' pair differences, with the
  Spearman–Brown value for their mean.

## Tests (Pythia-12B unless stated)
- **H5a, primary.** ΔL = b·Δln(pct) + c·ΔT + d·ΔF + e·ΔA3, through the origin. Report b (within-question
  permutation p, 10,000; question-cluster bootstrap 95% CI) and the share of study 3's b (1.67) it removes, overall
  and in short-span questions (all options one or two words).
- **H5b, model weak-memory interaction.** Model memory strength per question m_q = L(correct) − max L(wrong),
  standardised across questions. Fit ΔL = b·Δp + b_m·(Δp × m_q) + c·ΔT + d·ΔF + e·ΔA3 + e_m·(ΔA3 × m_q).
  Prediction: b_m < 0 and e_m < 0 (both effects larger when memory is weak). Two-sided tests by question-cluster
  bootstrap; reported with intervals.
- **H5c, human weak-memory interaction.** Human memory strength h_q = correct %, standardised. Fit
  Δln(pct) = f·ΔF + g·ΔA3 + g_h·(ΔA3 × h_q). Prediction: g_h < 0. Bootstrap interval.
- Secondary: everything at all sizes; short-span split; the single-keyword study-4 A in place of A3 for
  comparison.

## Limits stated in advance
- m_q uses the model's score on the correct answer, which is separate from the wrong-option pairs being modelled
  but comes from the same model; a model that is uniformly noisier on a question could produce b_m < 0 without the
  proposed mechanism.
- Co-occurrence is still a proxy for "experience": it measures text, not human experience.

## Amendment 1 (2026-11-23, after the blind keyword agent, before any study-5 count)
The keyword agent (input: frames and shuffled unlabeled options only) returned three keywords per question and
flagged three questions whose frames lack three usable words. Before counting, keywords are dropped if they are
stopwords ("of", "is", "the", "who", "may", …), appear inside an option, or contain another kept keyword; A3 is the
mean over the remaining keywords. Result: 68 questions keep three keywords, 5 keep two, 2 keep one
(civics_declaration_did: "Declaration"; pne_054: "Ramadan"). Reliability is computed on the 68 three-keyword
questions. Final keywords: `rerun/study5_terms.json`; the agent's raw output is kept as
`rerun/study5_terms_raw.json`.
