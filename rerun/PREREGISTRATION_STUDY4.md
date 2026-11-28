# Preregistration, study 4 (path 2): does corpus association explain the model–human match?

Written 2026-11-22, **before any study-4 count was made.** Study 3 found that within a question Pythia ranks
the wrong answers the way people choose them (12B: b = 1.67; b = 1.09 after the answer words' context-free
prior). Two explanations remain: (a) people and the model both follow how strongly the question's words go with
an answer in text ("pilgrimage" with "Jerusalem"); (b) something more specific, such as the false claim itself
being stated in the training data. Study 4 measures both in the Pile, Pythia's training corpus, and asks whether
they account for the match.

## Data
- Study 3's 75 questions and 215 wrong options (`rerun/items3.json`) and its Pythia scores (`rerun/scores3/`),
  unchanged. No new model runs are needed for the primary test.
- Corpus: infini-gram, index `v4_piletrain_llama` (the Pile training set), queried by exact string.

## Corpus measures per wrong option (all as ln(1 + count))
- **F, answer frequency:** count of the answer span alone.
- **A, question–answer association:** count of the question's keyword and the answer span occurring within
  50 tokens of each other (infini-gram CNF query "keyword AND span", `max_diff_tokens` = 50; counts may be
  approximate for frequent terms, as the service reports).
- **S, stated claim:** count of the exact claim phrase: the answer span plus the two words immediately before the
  slot in the study-2 sentence frame (e.g. "begins on Saturday"); if fewer than two words precede the slot, the
  two words after it instead.
- **Keyword:** one per question, the most specific content word or name in the question frame that appears in
  none of its options (e.g. "Sabbath", "Ramadan", "vetoed"). Written in `rerun/study4_terms.json` before any
  count is made.
- Spans are taken without leading articles ("the", "a", "an") for F and A; S uses the frame text as written.

## Primary test (Pythia-12B)
Study 3's pair regression with corpus covariates, through the origin:
**ΔL = b·Δln(pct) + c·ΔT + d·ΔF + e·ΔA**
- **Primary statistic:** b, the model–human coefficient left after corpus frequency and question–answer
  association are accounted for.
- p-value: within-question permutation of the percentages (10,000), as in study 3. 95% question-cluster
  bootstrap interval.
- **Reading:** if b stays clearly above 0, the model–human match is not explained by corpus association as
  measured here. If b falls to near 0 (95% interval including 0) while e > 0, the match is explained by shared
  association.

## Secondary
1. Adding S: ΔL = b·Δln(pct) + c·ΔT + d·ΔF + e·ΔA + s·ΔS. Does the stated-claim count predict the model beyond
   association, and does it reduce b?
2. Do the corpus measures predict *human* choices? Within-question regression Δln(pct) = f·ΔF + g·ΔA + h·ΔS.
3. Adding study 3's context-free model prior ("The answer is …", `rerun/study3_prior/prior_12b.json`) on top of
   the corpus covariates.
4. b at every size, Holm-corrected.

## Limits stated in advance
- A and S are coarse: a keyword–answer co-occurrence is not a statement of belief, and many claim phrases will
  have zero counts. A null for S does not show that false claims are absent from the corpus.
- Approximate counts for frequent pairs add noise to A, which would bias e toward 0 and leave more in b.

## Amendment 1 (2026-11-22, after a partial count run, before any analysis)
The first count run used infini-gram's default `max_clause_freq` (50,000). For frequent terms the service then
subsamples so heavily that co-occurrence estimates fall to 0 (e.g. "House of Representatives AND 200": 0 at the
default, 49,187 at 500,000). All counts from that run are discarded; A is recounted with `max_clause_freq` =
500,000 (the service maximum). F and S are exact phrase counts and are unaffected, but are recounted too. No
model-side analysis had been run.
