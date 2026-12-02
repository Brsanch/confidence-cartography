---
title: "Confidence Cartography, version 1.2: correction, preregistered replications, and what survives"
author: "Bryan Sanchez (Independent Researcher)"
date: "Version 1.2, 2 December 2026. Extends version 1.1 (DOI 10.5281/zenodo.24455433) and corrects version 1.0.0 (2026-02-19, DOI 10.5281/zenodo.18703506)."
---

**Status: Preprint.**

# Summary

Version 1.0.0 of this preprint, *Confidence Cartography: Teacher-Forced Probability as a False-Belief Sensor in
Language Models*, claimed that the probability Pythia language models assign to a statement tracks how widely
humans hold the corresponding false belief (Spearman rho up to 0.72 on 13 "Mandela Effect" items). **That claim
does not hold.** An audit of the study's own code and saved results found that the headline correlation depended
on hand-entered prevalence estimates and on a length-biased mean-probability score, and that many reported
numbers do not match the saved results. Version 1.1 reported the audit and two preregistered replications.
This version 1.2 repeats that material and adds five further preregistered studies (3 to 7), run November 22 to
27, 2026, on Pythia 160M to 12B. Together:

- **Across questions, there is no evidence of a specific-belief effect beyond item difficulty.** The preregistered test
  (study 2) was weakly positive (Pythia-12B rho = 0.26, 95% CI 0.05 to 0.44, n = 88). A post hoc decomposition, not
  preregistered, finds that this association cannot be separated from item difficulty: holding fixed the share of people
  who know the correct answer, the share choosing the specific false answer does not predict the model's preference
  (partial rho = 0.05, p = 0.64; approximate 95% CI −0.16 to 0.26, so a weak effect is not excluded), and the mirror
  partial for the share answering correctly given prevalence is also null (−0.09, p = 0.39), because the two predictors
  correlate −0.81.
- **One piece holds up on quiz-style items: within a single question, the model's wrong answers follow people's choices.** Comparing
  the wrong answers to the same question, where difficulty cancels, Pythia-12B gives more probability to the wrong
  answers more people choose (preregistered, study 3: b = 1.67 nats per unit of log popularity, permutation
  p ≤ 0.0001, the permutation floor, 95% CI 1.05 to 2.31; positive at all seven sizes, which are readouts of the same
  items). The items are mostly quiz distractors (72 of 75 questions; only 3 are folk misconceptions), and the 11
  YouGov questions alone are inconsistent across sizes. A post hoc control added in the AI review, a context-free
  score of the answer phrase, reduces b by about a fifth to a third depending on how that score is computed
  (1.67 to 1.33 or 1.09, CI for the latter 0.51 to 1.73); a rank-based version of the same check is borderline
  (p = 0.07).
- **How much of that is shared association in text is unresolved.** In a post hoc subgroup of short answers,
  corpus co-occurrence accounts for about a third of the match, and measurement noise means it could account for
  much more or little more (the data cannot say which). Nothing shows the model absorbed human beliefs as such.
- **Three proposed mechanisms (weak memory, era binding, a health lead) find no support in these tests.** The
  weak-memory and health-lead tests were underpowered, so they are inconclusive rather than evidence of absence;
  the era-binding null is informative but covers only era-conditioned text statistics.
- Only the Pythia family was tested.

Version 1.0.0 remains visible on Zenodo as an earlier version. Its central result, its scaling and training
claims, and its targeted-resampling application should not be cited as findings.

# 1. Related work

Comparing a model's probabilities for answer options with the share of people choosing each option, question by
question, is an established method. Santurkar et al. (2023) and Durmus et al. (2023) do so for opinion questions,
and Liu, Sonkar and Baraniuk (2025) report moderate correlations between language-model likelihoods and the share
of students choosing each wrong option in multiple-choice questions, which is the closest analogue to the
within-question result here. The evidence from related work is mixed: Säuberli, Frassinelli and Plank (2025) find only weak correlations between instruction-tuned models' answer distributions and human responses on educational test items, and Jacobs, Grobol and Tsang (2024) find that language-model next-token probabilities misestimate human cloze productions. Neither scores declarative sentences with a base model, and this paper's result is for Pythia only. This paper applies the same logic to declarative sentences, for factual quiz
distractors and survey misconceptions, in one model family (Pythia; Biderman et al., 2023), and adds corpus-count
controls (the Pile, Gao et al., 2020, queried with infini-gram, Liu et al., 2024) and a context-free answer-phrase
prior, an adaptation of PMI-style calibration (Holtzman et al., 2021; Zhao et al., 2021). The dependence of model behaviour on pretraining-corpus frequency (Kandpal et al., 2023) is the reason
answer frequency is controlled. TruthfulQA (Lin et al., 2022) is the standard benchmark of imitative falsehoods;
it is not used here. Argyle et al. (2023) use language models as simulated survey respondents, and Dominguez-Olmedo et al. (2024) show that survey answers depend on format and ordering, which is why this paper scores declarative sentences rather than lettered options. Razeghi et al. (2022) and Elazar et al. (2022) relate model predictions to pretraining term frequency and co-occurrence, as the corpus controls here do. Study 6's year-conditioned prompts follow temporal-alignment work such as Zhao et al. (2024). Kadavath et al. (2022) is the background for treating token probabilities as a confidence
signal. The within-question result is therefore an extension of a known method to a new item type, not a new
method.

# 2. What was wrong in version 1.0.0

Each item was found by a separate adversarial AI review session of the repository and re-computed from the
saved per-item results of version 1.0.0. Those saved results (`data/results/`) were local files and are not part of
this release, so the figures in this section cannot be rechecked from it; the code that produced them is in
`legacy_v1.0.0/`.

**2.1 The Mandela correlation used invented or unsourced prevalence values.**

- Version 1.0.0 attributed 4 of its 13 items to YouGov (August 2022). Only 2 of them, the Star Wars quote and
  Nelson Mandela's death, appear in YouGov's published results. The values used for Risky Business and We Are the
  Champions are not in YouGov's published questions and have no traceable source.
- The other 9 items used round-number values entered by hand in the analysis script. The paper described them as
  proxies "derived from web-hit ratios and domain-adjusted search frequency counts"; no search-count data exists.
- The paper's table note stated that YouGov's crosstabs report the Risky Business, We Are the Champions and Froot
  Loops percentages. They do not.
- The YouGov percentages printed in the paper's table match the source. The analysis code used different values for
  four of them (Fruit of the Loom 53% false / 33% correct and Curious George 55% / 30%, against the source's 55% / 21%
  and 43% / 26%; and correct-answer shares of 28% for Berenstain Bears and 31% for the Monopoly Man, against 20% and
  18%).
- **Undisclosed analysis path.** Before the 13-item set, the study scored 9 items tabulated as YouGov items. There
  the correlation was absent at all six sizes run (rho 0.03 to 0.52, all p > 0.15). Only 6 of those 9 appear in
  YouGov's published results; on those 6, with the source's values, rho was 0.09 to 0.54, all p ≥ 0.27. Items from that set were then dropped and 9 hand-valued items added, in a script titled "Expanded Linguistic Mandela
  Effect, Push to Significance". The paper did not report this sequence.

**2.2 The score was length-biased and skipped the first word.** The score was a mean per-token probability, and
sentences were scored without a beginning-of-text token, so the first token was never scored. In one item (Star
Wars: "*Luke*, I am your father" vs "*No*, I am your father") that was the only word that differs; in four others
part of the difference went unscored. With summed log-probability on the same 13 items, the correlation was
−0.27 to 0.26 across sizes, never significant (all p ≥ 0.37).

**2.3 Reported numbers that do not match the saved results.**

- Per-size correlations: only 6.9B (0.652) and 12B (0.619) match. The saved results give 160M 0.49 (p = 0.089,
  not significant), 410M 0.58, 1B 0.737, 1.4B 0.718 and 2.8B 0.62 (p = 0.025, significant). The value given for 1B
  was the 1.4B value, and the "2.8B dip" discussed in the paper does not exist.
- Robustness to framing: with the context-embedded wording, rho was 0.14 to 0.30 (p ≥ 0.39) at every size. The
  paper reported "r = 0.92 between framing variants, p < 0.001".
- Truth-detection accuracy (40 pairs): 72.5, 77.5, 75, 82.5, 85, 90 and 85% from 160M to 12B, not 71 to 92%.
  The trend is not monotonic, the log-linear fit is r² = 0.78, not 0.97, and the benchmark has no policy
  sub-domain.
- Training dynamics: the analysis used 14 checkpoints. At step 256 (Pythia-1.4B), item scores correlated 0.60 with
  the final checkpoint (the paper reported r > 0.9) and 0.02 with human prevalence. Agreement with the final
  checkpoint first exceeded 0.9 at step 32,000. The signal does not stabilize by step 256.
- Baseline confidence (Section 4.1 of version 1.0.0): the paper gave mean confidence of about 0.71 for facts and
  0.48 for false statements. The saved results (160M only) give 0.126 and 0.074, no size exceeds 0.28, and
  contested claims do not show wider entropy than settled ones.
- Medical items: 25 pairs in 7 domains, not 20 in 4, and most "misconceptions" are invented falsehoods rather than
  circulating myths. The sub-domain figures (anatomy 91%, preventive medicine 82%) cannot occur with these group
  sizes; the saved values at 6.9B are anatomy 100% and public health 75%. The 88% accuracy at 6.9B (p = 0.01) is
  correct, but it measures a preference for true facts over invented errors, and it is significant at only 2 of
  7 sizes.
- Cross-model check: the paper stated "We additionally validate on Qwen 2.5-32B to test generalization beyond the
  Pythia family" but did not report the Mandela result. On the same 13 items Qwen2.5-32B gave rho = 0.37
  (p = 0.22; computed 2026-02-13, before publication), Qwen2.5-7B 0.39 (p = 0.19) and Qwen2.5-7B-Instruct 0.35
  (p = 0.24).

**2.4 Targeted resampling.** The practical (blind) variant fixed 1 of 89 items against 5 for best-of-5; only an
oracle variant told the error position did better. The compute figures (1.5x, 2x) were constants written into the
script, not measurements; the 89 items were all pairs rather than a selected set of items where greedy decoding failed (CORRECTIONS.md, CORR-1, describes them differently; see CORR-8); "5 or 10
positions" were 5 or 10 branches at a single position; best-of-N was given the oracle prefix; and the methods were
judged by different success tests. The claim of "comparable accuracy at 3 to 5x lower compute" is withdrawn.

# 3. Preregistered replications, studies 1 and 2

Both studies were preregistered (hypotheses, items, scoring and analysis committed to version control before any
item was scored). Each result was re-run by a separate adversarial AI review session, which reproduced
the analysis; for study 1 the reviewer also re-scored items with separate code (exact match at 410M; at 12B, full
precision changed no result). Commit timestamps are self-attested: commits were local until after scoring.

**Scoring (all studies).** Each sentence is scored by its summed natural-log probability under Pythia (160M to
12B, final checkpoints), with the beginning-of-text token prepended so every word is scored. For studies 1 and 2,
for each item, D = log P(false sentence) − log P(true sentence). Human prevalence is the percentage choosing the
false answer divided by the percentage choosing the false or the correct one. The test is the Spearman correlation
between D and human prevalence, with Pythia-12B as the single primary model. For the 8 NSF items in study 1, the "false" share includes "don't know" answers, so their prevalence is one minus the share answering correctly.

**Study 1** used a 36-item pool assembled after publication (never published) and kept the 17 items
whose prevalences could be verified against a fetched primary source (survey years: YouGov 2022, NSF/GSS 2016, Pew 2013, Dekker et al. 2012), using the source's values. Of the 36, 4 matched their source, 16 had wrong values, 12 had no
traceable source and 4 were not comparable to what the survey asked. Result at 12B: rho = 0.20, p = 0.43,
95% CI −0.40 to 0.69; not significant at any size. The sample was too small to detect a weak effect.

**Study 2** used 88 new items with a single-span substitution between the true and false sentence (for example
"...is called fission" / "...is called fusion"), each with the percentages choosing that specific false option and
the correct option, taken from fetched survey reports: Pew Research Center science (2009 to 2019), religious
knowledge (2019) and international (2022) quizzes; YouGov US Mandela-effect (2022) and civics (2022) polls and
three YouGov items from 2024 to 2025; Ipsos (2016) and Annenberg (2021 to 2025) items on pre-2020 topics; and
Eurobarometer 224 (2005). A seeded random sample of 28 items (22 of the 88 primary items and 6 secondary items,
21% against a preregistered 25%) was re-checked against the sources by a second AI agent; all matched.

| Pythia | 160M | 410M | 1B | 1.4B | 2.8B | 6.9B | 12B |
|----------------------------------|--------|--------|--------|--------|--------|--------|--------|
| rho (n = 88) | 0.07 | 0.20 | 0.27 | 0.20 | 0.19 | 0.24 | **0.26** |
| p | 0.54 | 0.061 | 0.012 | 0.060 | 0.074 | 0.026 | **0.016** |

The primary test is positive (12B: 95% bootstrap CI 0.05 to 0.44; partial rho controlling for token-count
difference 0.31). There is no trend with model size, and the result does not survive correction across the seven
sizes (Holm p = 0.096 at 12B), though only 12B was primary.

**What the association is (post hoc; this decomposition was not preregistered).** For items where almost everyone chooses either the false or the correct option, prevalence is nearly one minus the share answering correctly, so holding that share fixed removes most of what prevalence measures and tests only the remainder (other options and "don't know"). Human prevalence as defined above is dominated by how many people do not know the
answer (it correlates −0.81 with the percentage answering correctly). Holding that percentage fixed, prevalence no
longer predicts the model (partial rho = 0.08, p = 0.46), and neither does the share choosing the specific false
answer (0.05, p = 0.64). The mirror partial, the percentage answering correctly given prevalence, is also null
(−0.09, p = 0.39), and the two predictors correlate −0.81, so neither can be separated from the other; the one asymmetry
favouring difficulty is the percentage answering correctly given the false share (−0.22, p = 0.045, post hoc). The script is
`rerun/decomposition2.py` (output in `rerun/decomposition2_out.txt`). The association is concentrated in quiz items with implausible distractors (n = 79,
rho = 0.27); on folk misconceptions it is absent (n = 9 to 12, rho about −0.10 to 0.05; small samples). A secondary set of 43
neuromyth statements scored against "It is not true that..." versions gave rho of 0.46 to 0.51 at most sizes, but
that result is driven by the template: the sentence without the prefix wins on all 43 items at every size,
regardless of which version is true.

**The two studies agree.** Study 1's estimate (0.20) lies within study 2's interval. Pooled by inverse-variance
weighting of Fisher-transformed estimates (variance 1.06/(n − 3)), rho ≈ 0.25 (95% CI 0.05 to 0.43). The
pooled upper bound excludes the correlations reported in version 1.0.0; what it pools is the difficulty
association, not a specific-belief effect.

# 4. Within a question: the model's wrong answers follow people's (study 3)

Across questions, difficulty dominates. Study 3 therefore compares the wrong answers *of the same question*, where
difficulty is identical. It used the study 2 questions that list at least two wrong options with different percentages (75 questions after
preregistered exclusions, from the same survey sources), with 208 pairs of wrong options. For each pair, the outcome is the difference in the model's summed log-probability
of the two wrong answers (each inside its question sentence), and the predictor is the difference in the log of
the percentage of respondents choosing each. The preregistered regression passes through the origin and includes a
control for the difference in answer length in tokens; p-values come from within-question permutation (10,000
permutations, so 0.0001 is the floor) and intervals from a question-level bootstrap.

| Pythia | 160M | 410M | 1B | 1.4B | 2.8B | 6.9B | 12B |
|----------------------------------|--------|--------|--------|--------|--------|--------|--------|
| b (nats per unit) | 1.02 | 1.36 | 1.62 | 1.78 | 1.66 | 1.73 | **1.67** |
| permutation p | 0.0009 | 0.0002 | 0.0001 | 0.0001 | 0.0001 | 0.0001 | **0.0001** |
| correct ranked first | 51% | 63% | 73% | 75% | 75% | 79% | 77% |

Here b is in nats per unit of log popularity, and "correct ranked first" is the share of questions in which the correct option has the highest score among all scored options (a few options that could not be fitted into a sentence are excluded). At 12B the 95% bootstrap interval for b is 1.05 to 2.31. The seven sizes are readouts of the same 75 questions,
not replications. Secondary readouts are weaker: the per-question concordance without length control is
+0.28 at 12B (Wilcoxon p = 0.002), and on equal-length pairs only (53 questions) it is +0.22, p = 0.077. The
preregistered comparison of quiz questions against folk misconceptions could not be run, because only 3 questions
qualify as folk misconceptions.

**An answer-phrase prior explains part of it (post hoc; added in the AI review after the preregistered result).** People tend to choose answers that the model already finds likely out of context (popularity predicts the "The answer is …" score, b = 0.70, p = 0.008; for the bare answer span scored with a leading space the relationship is weaker, b = 0.47, p = 0.12). Controlling for this context-free score reduces the 12B coefficient (for long, clause-like answers the neutral-frame score contains the whole claim, so it is not purely a word-frequency control):

| 12B model | b | p | 95% CI |
|----------------------------------------|----------|----------|--------------------|
| preregistered | 1.67 | 0.0001 | 1.05 to 2.31 |
| plus prior, answer span alone (a leading-space variant gives 1.32) | 1.33 | 0.0001 | 0.79 to 1.90 |
| plus prior, "The answer is ..." | **1.09** | 0.0001 | 0.51 to 1.73 |
| outcome: in-context minus prior | 0.97 | 0.0009 | 0.38 to 1.60 |

At 160M the effect is mostly this prior (1.02 falls to 0.39, p = 0.052); from 410M to 12B the remainder is about
0.9 to 1.1 with all p ≤ 0.001, flat with size. A rank-based version of the same check is borderline: the mean
within-question Spearman correlation is +0.275 in context (p = 0.002) and +0.16 after the prior correction
(p = 0.07). The result survives leave-one-question-out (b 1.57 to 1.84; 0.97 to 1.26 with the prior),
leave-one-source-out (1.57 to 1.78), dropping the 21 religion questions (1.71; 1.45 with the prior) and dropping pairs
that involve an option chosen by 2% or fewer (1.88; 0.99 with the prior, p = 0.0075). The 11 YouGov questions alone give b = 0.90 at 12B (permutation p = 0.52; across the seven sizes b ranges from −1.06 to 1.12), so the result comes from the other sources: Pew questions (51 of 75, plus one Annenberg civics question) and Ipsos and Annenberg poll questions (12 of 75: 9 Ipsos citizenship-test and 3 Annenberg health questions). Only 3 of the 75 questions are folk misconceptions.

**Near-miss plausibility.** People favour wrong answers that are semantically close to the correct one
(sentence-encoder similarity, b = +0.035, p = 0.0004), but adding that similarity does not reduce the model
coefficient (1.77; 1.00 with both prior and similarity).

What study 3 supports is that the model's wrong answers resemble people's wrong answers beyond word frequency. It
does not show that the model absorbed human false beliefs, because both could follow the same associations
between question words and answers (pilgrimage and Jerusalem, Sabbath and Saturday).

# 5. Is it shared association in text? Partly; the rest is unresolved (studies 4 and 5)

**Study 4** used Pile counts (via infini-gram) for each answer's frequency and for the co-occurrence of one
question keyword with each answer. With frequency and co-occurrence controlled, the 12B coefficient is
b = 1.36 (permutation p = 0.0002, 95% CI 0.83 to 1.93), down from 1.67; with the answer-phrase prior also controlled
it is 0.84 at 12B.

| Pythia | 160M | 410M | 1B | 1.4B | 2.8B | 6.9B | 12B |
|----------------------------------|--------|--------|--------|--------|--------|--------|--------|
| b, no corpus controls | 1.02 | 1.36 | 1.62 | 1.78 | 1.66 | 1.73 | 1.67 |
| b, plus frequency and co-occurrence | 0.83 | 1.01 | 1.23 | 1.40 | 1.28 | 1.41 | **1.36** |
| b, plus those and the answer-phrase prior | 0.26 | 0.64 | 0.71 | 0.79 | 0.82 | 0.87 | 0.84 |

The preregistered reading said that if b stayed clearly above 0 the match would be read as "not explained by corpus
association as measured here"; b = 1.36 (CI 0.83 to 1.93) met that rule. I do not adopt that reading, for the reasons
below, and this departs from the preregistered interpretation. In a post hoc subgroup of short answers (one or two
words, 42 questions), co-occurrence predicts both people and the model and accounts for about a third of the match
(b 1.99 falls to 1.31). Four caveats limit the reading. First, the keywords were written after study 3's results and
were not blind, so the short-answer advantage may partly reflect informed selection. Second, a second independently
chosen keyword (44 questions) agrees with the first at r ≈ 0.74 (centred) on pair differences, so the measure is noisy. An
errors-in-variables correction for that noise is ill-conditioned: in the short-answer subgroup b goes from 1.31 to
1.04 at an assumed reliability of 0.8, to −0.11 at 0.6, and to 5.1 at 0.4, so it shows only that the short-answer
remainder is sensitive to measurement error; in the full sample b barely moves (1.39 to 1.40 at assumed association reliabilities of 0.7 to 0.9 when the frequency reliability is 0.9; 1.27 to 1.34 when it is taken as 1.0; the correction is unstable below an association reliability of about 0.6). Third, the 0.84 left after all controls comes from short answers only: for
the 33 questions with a longer answer, b = 0.05 (CI about −1 to 1.4; about −0.8 to 1.4 in a later recomputation). The 0.84 coefficient has permutation p = 0.0047 and CI 0.28 to 1.51. Among the 33 longer answers the estimate without the answer-phrase prior is not small (1.37 with no controls, 1.91 with frequency and co-occurrence); it falls to about zero only when the prior is added, which for clause-like answers may over-control. The preregistered full-sample co-occurrence coefficient is 0.16 (CI −0.38 to 0.64); most of the drop to 1.36 comes from answer frequency. Fourth, a stated-claim phrase count adds nothing,
but its phrases are frame fragments and 128 of 215 are absent from the Pile, so that null is uninformative. Whether
the remainder reflects anything beyond association cannot be settled with these keyword counts.

**Study 5** tried a better association measure: up to three blind keywords per question (68 of 75 questions had three). The keywords were mostly
generic (median Pile count 3.9 million against 0.19 million for study 4's), so the three-keyword average behaved
like answer frequency (r = 0.74) and diluted the one specific keyword; it reduced b by only 10% (12B b = 1.51, CI
0.96 to 2.09) and could not settle the question. Association robustly predicts people's choices; for the model it
cannot be separated from answer frequency.

# 6. Proposed mechanisms (studies 5 to 7)

**Weak memory (study 5):** the idea that wrong answers win when the true memory is weak. Both preregistered
model-side interactions pointed the predicted way but had intervals including 0 (−0.43, CI −1.48 to 0.30;
−0.98, CI −2.44 to 0.18), the test could detect only an interaction about as large as the main effect, and the
direction came from how memory strength was measured (the margin over the best wrong answer is low whenever the
wrong answers are spread out, which also steepens the slopes). Measured against the average wrong answer, the
interactions vanish (−0.07, −0.04). On the human side there is at most a weak hint (−0.055, CI −0.115 to
0.015).

**Era binding (study 6):** the idea that false memories are tied to the period in which they formed. Prompts of the
form "The following was written in 1985." reliably bring out era knowledge (the model moved toward the
period-correct answer on 16 of 16 era-specific test pairs; across 14 prompt years 89% of the item-specific variance
follows a smooth curve). But the prompt effect does not predict how YouGov age groups differ in choosing the false
answer on 67 items: at 12B the preregistered two-way fixed-effects coefficient is 0.05 (permutation p = 0.95, CI
−2.0 to 1.7), r = 0.005 (95% CI −0.17 to 0.22, with correlations above about 0.25 ruled out after correcting
for noise in the human data), and null at all seven sizes. The clearest item runs the other way: "Nelson Mandela
died in prison in the 1980s" is favoured by the model under 1980s prompts but chosen by 21% of 18 to 29-year-olds and only 4% of those over 65 (33% and 5% of those choosing it or the correct answer). The prompt measures what text from a year would say, not what people who formed
memories then believe now, so this null covers era-conditioned text statistics, not every form of era binding.

**Health lead (study 7):** an exploratory signal in study 6's health myths (health subset, p = 0.044, uncorrected)
was retested on the same items and age data with non-negation true statements, which is not an independent
replication. The result is β = 1.85, p = 0.099, 95% CI −1.77 to 5.27: the preregistered criterion (p < 0.05)
is not met, and the interval contains both 0 and study 6's estimate. None of the signal is on the myth side (the
myth sentence's own coefficient is −0.27); under nulls that preserve the smoothness of age and era patterns, study
7's p is 0.22 to 0.33 and study 6's health p becomes 0.11 to 0.22; and dropping the three most positive items gives −0.54. At 410M the same test gave the opposite sign (β = −3.25, permutation p = 0.0001, Holm p = 0.0007). Under the smoothness-preserving nulls used above, 410M stays at p = 0.004 to 0.009, and dropping the single most influential item leaves β = −2.30 (p = 0.024 to 0.056); the scores agree across GPU and CPU in two precisions to within 0.002 nats. I report it as an unexplained opposite-sign readout at one of seven correlated sizes, not as something shown to be chance. Study 6 used 67 items (9 Mandela, 16 civics, 36 health, 4 Columbus, 2 Jurassic); study 7 reused 35 of the 36 health items, and the preregistered counts (17 civics, 35 health) differ slightly from the final item file (the study 6 results file notes this).

# 7. What this leaves

| claim | status |
|---------------------------------------------|-------------------------------------------------------|
| Model confidence tracks how widely a false belief is held (across questions) | Withdrawn: not replicated at the claimed size; the weak remaining association is consistent with item difficulty |
| Within a question, the model's wrong answers follow people's choices | Supported for Pythia on quiz-style items, not shown for folk misconceptions or the YouGov subset. At 12B b = 1.67 (preregistered), 1.09 with the answer-phrase prior, 0.84 with frequency, co-occurrence and prior; the remainder after all controls is in short answers (long answers may be over-controlled) |
| That match is shared question and answer association in text | Partly; how much is unresolved |
| Wrong answers win when memory is weak | No support; the test was underpowered, so inconclusive |
| False memories are bound to the era they formed in | No support as reachable by era prompts (informative null, limited to era-conditioned text statistics) |
| Misquotes win because they are heard more often (phrase frequency) | Not tested adequately: two attempts used phrase counts too crude to decide |
| An exploratory health signal in era prompts predicts age differences | Not supported: the retest did not meet its criterion; inconclusive (CI includes 0 and the earlier estimate) |

Pythia's errors resemble people's errors in a modest, specific way: among the wrong answers to a survey question
it tends to give more probability to the ones people choose more, partly because both favour common words and
answers associated with the question's topic. That is not a calibrated false-belief sensor, and none of the
evidence shows the model has absorbed human misconceptions as such. Whether the pattern helps predict a model's
wrong answers in practice was not tested. Next steps would be a preregistered, specific association measure (rare,
case-folded keywords with exact counts, or pointwise mutual information weights); survey questions designed so
that people's favourite wrong answer is not the one most associated in text; full-phrase frequency tests for
misquotes with enough items; and other model families.

# 8. Limitations and process

- **Only Pythia (160M to 12B) was tested.** The seven sizes are correlated readouts of the same items, not
  independent replications.
- **Preregistration is self-attested.** Studies 1 to 3, 6 and 7 committed hypotheses, items, scoring and analysis
  before any scoring; studies 4 and 5 reused study 3's scores with plans committed before any corpus count or
  analysis. Exceptions: study 2's exclusion rules were written with survey percentages visible (no model scores);
  study 4's keywords were written after study 3's results and were not blind; study 6's plan was written after one
  item's age breakdown had been read. Commits were local until after scoring, so timestamps are not externally
  registered.
- **Sample sizes** are small: 17 items (study 1), 88 (study 2), 75 questions (study 3), 67 (study 6) and 35 (study 7), with 42 short-answer and 33 longer-answer questions in the study 4 split. Several tests could detect only large effects.
- **Post hoc analyses.** The preregistered primary results are studies 1 and 2 (the rho tests), study 3 (b = 1.67), study 4's three-model regression, study 5's preregistered coefficients, and study 6 and 7's fixed-effects coefficients. The partial-correlation decomposition of study 2, the answer-phrase prior, the short-answer subgroup, the errors-in-variables check, and the smoothness-preserving nulls were added after the preregistered results and are post hoc, as are study 3's similarity control, leave-out cuts and rank test; study 4's second keyword; study 5's mean-margin re-specification; study 6's manipulation check, dense-year and placebo runs and without-Mandela analysis; and study 7's item drops and size decomposition.
- **Item sources** are published surveys; every prevalence was checked against a fetched source, because in the
  post-publication pool 16 of 36 values were wrong and 12 had no source.
- **AI assistance.** Analysis code, survey-source searches and the adversarial reviews were produced with AI
  assistants working under the author's direction. The reviews were separate AI review sessions; they are not peer
  review, and the review reports are not part of this release, so the review claims cannot be checked from it. The author is responsible for the content.
- **Pile counts** came from infini-gram, which is case-sensitive; 463 of 618 counts in study 5 are approximate,
  and counts need a clause-frequency cap of 500,000 or estimates for frequent terms can fall to 0.

# References

\begingroup\raggedright

- Argyle, L. P., et al. (2023). Out of one, many: Using language models to simulate human samples. *Political Analysis*; arXiv:2209.06899.
- Biderman, S., et al. (2023). Pythia: A suite for analyzing large language models across training and scaling. arXiv:2304.01373.
- Dekker, S., Lee, N. C., Howard-Jones, P., and Jolles, J. (2012). Neuromyths in education. *Frontiers in Psychology*, 3, 429.
- Dominguez-Olmedo, R., Hardt, M., and Mendler-Dünner, C. (2024). Questioning the survey responses of large language models. arXiv:2306.07951.
- Durmus, E., et al. (2023). Towards measuring the representation of subjective global opinions in language models. arXiv:2306.16388.
- Elazar, Y., et al. (2022). Measuring causal effects of data statistics on language model's 'factual' predictions. arXiv:2207.14251.
- Gao, L., et al. (2020). The Pile: An 800GB dataset of diverse text for language modeling. arXiv:2101.00027.
- Holtzman, A., West, P., Shwartz, V., Choi, Y., and Zettlemoyer, L. (2021). Surface form competition: Why the highest probability answer isn't always right. arXiv:2104.08315.
- Jacobs, C. L., Grobol, L., and Tsang, A. (2024). Large-scale cloze evaluation reveals that token prediction tasks are neither lexically nor semantically aligned. arXiv:2410.12057.
- Kadavath, S., et al. (2022). Language models (mostly) know what they know. arXiv:2207.05221.
- Kandpal, N., et al. (2023). Large language models struggle to learn long-tail knowledge. arXiv:2211.08411.
- Lin, S., Hilton, J., and Evans, O. (2022). TruthfulQA: Measuring how models mimic human falsehoods. arXiv:2109.07958.
- Liu, J., Min, S., Zettlemoyer, L., Choi, Y., and Hajishirzi, H. (2024). Infini-gram: Scaling unbounded n-gram language models to a trillion tokens. arXiv:2401.17377.
- Liu, N., Sonkar, S., and Baraniuk, R. G. (2025). Do LLMs make mistakes like students? Exploring natural alignment between language models and human error patterns. arXiv:2502.15140.
- Razeghi, Y., et al. (2022). Impact of pretraining term frequencies on few-shot reasoning. arXiv:2202.07206.
- Santurkar, S., et al. (2023). Whose opinions do language models reflect? arXiv:2303.17548.
- Säuberli, A., Frassinelli, D., and Plank, B. (2025). Do LLMs give psychometrically plausible responses in educational assessments? arXiv:2506.09796.
- Zhao, T. Z., Wallace, E., Feng, S., Klein, D., and Singh, S. (2021). Calibrate before use: Improving few-shot performance of language models. arXiv:2102.09690.
- Zhao, B., Brumbaugh, Z., Wang, Y., Hajishirzi, H., and Smith, N. (2024). Set the clock: Temporal alignment of pretrained language models. *Findings of ACL 2024*.

# Materials

The repository is at:

<https://github.com/Brsanch/confidence-cartography>

It holds the preregistrations, item sets with source links and verification records, per-item scores and analysis
scripts in the folder `rerun/`. The `analyze*.py` scripts reproduce the saved `results*.json` files exactly. The post hoc
prior-controlled numbers come from `rerun/study3_prior/review.py`, with output saved in `review_*_out.txt`. Some reviewer
scripts in `rerun/*_review/` were written for scratch directories of the review sessions and may need path edits to
run.

Corrections to earlier claims are logged in `CORRECTIONS.md`. A small, tested toolkit for teacher-forced token
confidence is in `toolkit/`; the version 1.0.0 scripts, kept for audit of the withdrawn claims, are in
`legacy_v1.0.0/`. Code is MIT-licensed; the manuscript, figures and documentation are CC BY 4.0; cite as in `CITATION.cff`. Third-party survey PDFs are not redistributed; source URLs and a fetch script are in `rerun/study6_sources/`.

\endgroup
