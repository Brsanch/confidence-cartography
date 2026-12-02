# Corrections

Dated entries, appended, never rewritten. Each states what was claimed, what the repo's own results
show, and what changed. Results files under `data/results/` were local only and are not part of this repository, so
their paths are given for reference.

## CORR-1 (2026-11-08): the published abstract overstates practical targeted resampling
- **Claimed (Zenodo v1.0.0, 2026-02-19, DOI 10.5281/zenodo.18703506; abstract and §4):**
  - "targeted resampling at low-confidence token positions, rather than uniform best-of-N regeneration,
    achieves comparable accuracy improvements at 3-5x lower compute cost";
  - "Oracle and Blind targeted variants achieve comparable accuracy to Best-of-5/10."
- **Results** (`data/results/targeted_resampling/step4_comparison.json`, dated 2026-02-14, before the PDF):
  items fixed of 89 at Pythia-6.9B where greedy decoding was wrong:

  | strategy | fixed |
  |---|---|
  | oracle-5 (error position known) | 13 |
  | oracle-10 | 8 |
  | best-of-5 | 5 |
  | best-of-10 | 5 |
  | blind-5 (lowest-confidence positions) | 1 |
  | blind-10 | 1 |

  The practical, blind variant is **not** comparable to best-of-N (1 vs 5). Only the oracle variant, which
  needs the error position, beats it. No compute-cost measurement supporting "3-5x" was found in the
  results files.
- **Status:**
  - The local revision of the paper draft (`paper/confidence_cartography.md`, 2026-03-16) already states
    this correctly ("oracle-targeted resampling ... can recover correct answers"; "the practical blind
    variant underperforms best-of-N").
  - The README bullet is corrected in this commit.
  - **The published Zenodo version still carries the claim.** Correcting it needs a new Zenodo version,
    which is the author's call.

## CORR-2 (2026-11-08): the draft's resampling table does not match the results file
- **The paper draft's table** (`paper/confidence_cartography.md` §4.10): oracle-5 12, oracle-10 11,
  best-of-5 8, best-of-10 7, blind-5 2, blind-10 2.
- **The only results file found** (`step4_comparison.json`): 13, 8, 5, 5, 1, 1 (CORR-1).
- The ordering (oracle > best-of-N > blind) is the same, but the draft's numbers trace to no saved file.
  Use the results-file numbers, or rerun, before any new version.

## CORR-3 (2026-11-08): "backward confidence" is forward confidence at the decision point
- **What it claimed to measure:** `exp_targeted_resampling_pathAB.py` B3 is labelled "is branch token
  predictable from its continuation?" It reported branch selection 0.61 vs 0.15 for mean confidence
  (`pathB_selection.json`).
- **What it measures:**
  - Every variant reads the logits at position `len(prefix_ids) - 1`.
  - In a causal LM those logits depend only on the prefix, so the generated continuation cannot change
    the score.
  - The quantity is P(branch | prefix): the branch token's own forward probability at the decision point.
- **The leakage check could not fail.** `exp_targeted_resampling_validation.py` V1 tested methods A, B and
  C. All three read that same position, so all gave exactly 30 of 49, reported as "robust".
- **What survives:** at the decision point, the branch's own probability picks the correct branch far
  better than mean confidence over the whole completion (0.61 vs 0.15). That is a forward-probability
  result, not a backward one. It does not appear in the paper.

## CORR-4 (2026-11-08): the hidden-state branch probe (B1) was underpowered, not negative
- **Result:** B1 (`pathB_selection.json`) gave AUC 0.46-0.53, chance.
- **Why it decides nothing:**
  - It was trained by leave-one-out on 49 items x 5 branches (about 245 examples), on 4096-dimensional
    Pythia-6.9B states.
  - At that size a logistic regression cannot be expected to find a direction.
  - So it is not evidence that the hidden state lacks the signal.
- **An adequately powered follow-up** was run in a separate project (not part of this repository). It asks the
  §5.2 question: does the hidden state prefer the true version where the output prefers the false one?

## CORR-1 update (2026-11-08): v1.1 prepared
- A corrected v1.1 of the published paper is in `paper/v1.1/`: the PDF, rendered with pandoc HTML and
  WeasyPrint like v1.0.0, plus `ZENODO_v1.1.md` with the upload steps and description.
- It changes only the resampling claims and the unsupported §5.1 fine-tuning sentence, and it opens with a
  correction notice. Figure 5 is unchanged: its plotted data already matched the results file. Only its
  caption and the text were wrong.
- Not uploaded to Zenodo; superseded by CORR-5.

## CORR-5 (2026-11-22): the central claim is withdrawn; version 1.1 published
- An AI-assisted audit found that the 13-item Mandela correlation depended on hand-entered or unsourced
  prevalences (only 2 of 13 items appear in YouGov's published results) and on a length-biased mean-probability
  score that skipped the first token; that many reported numbers (per-size rho, framing robustness, truth
  accuracy, step-256 stability, §4.1 baselines, medical sub-domains) do not match the saved results; and that the
  unreported Qwen2.5-32B/7B runs did not show the correlation.
- Two preregistered replications (17 and 88 source-verified items, Pythia 160M to 12B; the partial correlation quoted below is a post hoc decomposition, see CORR-10) find no evidence that
  model confidence tracks the prevalence of a specific false belief (partial rho = 0.05, p = 0.64, n = 88) and a
  weak item-difficulty association at 12B (rho = 0.26, 95% CI 0.05 to 0.44).
- Published as version 1.1.0, doi:10.5281/zenodo.24455433 (concept DOI 10.5281/zenodo.18703505). It supersedes
  the "v1.1 prepared" of CORR-1, which was never uploaded.

## CORR-6 (2026-12): version 1.2 extends the correction; repository reorganised
- Version 1.2 (`paper/confidence_cartography_v1.2.pdf`) adds preregistered studies 3 to 7 to the audit and studies 1 and 2
  of version 1.1. The one result that holds up is within-question: the model's wrong answers follow people's choices
  (12B b = 1.67, and 1.09 after controlling for the answer words' own probability). Proposed mechanisms (weak memory,
  era binding, a health lead) find no support (two of the three tests were underpowered, so inconclusive). See `rerun/SUMMARY.md`. CORR-9 qualifies the within-question statement.
- The version 1.0.0 scripts and data moved to `legacy_v1.0.0/` with a notice. The corrected README replaces claims
  that version 1.0.0 made. Preregistration files are unchanged from their committed form.
- Status of this work: Preprint.

## CORR-7 (2026-12): note on earlier entries
- CORR-1 to CORR-5 were written as working notes during the audit. They mention files that were local only at the time
  (`data/results/`, `paper/v1.1/`, `ZENODO_v1.1.md`, `paper/confidence_cartography.md`); those are not part of this
  repository, and the version 1.1 PDF is in `paper/previous_versions/`. Where an entry says a decision was the author's,
  it has since been made (CORR-5 and CORR-6). Entries are otherwise unchanged apart from wording that referred to the owner.

## CORR-8 (2026-12): inconsistencies between earlier entries and version 1.2
- CORR-1 describes the 89 resampling items as those where greedy decoding was wrong, following the label in the results
  file. The later audit (version 1.1 and 1.2, section 2.4) found that the 89 items were all pairs rather than a selected
  failure set. The later finding supersedes; the originals are kept unchanged.
- The preregistration files under `rerun/` keep their committed wording. Where they say "independent review", the reviews
  were separate AI sessions working under the author's direction, and the report folder they name is not part of this
  release. See `rerun/README.md`.

## CORR-9 (2026-12): qualification of the within-question statement in CORR-6
- The within-question result is on mostly quiz-style items (72 of 75 questions are quiz distractors; 3 are folk
  misconceptions). The 11 YouGov questions alone do not show it (b = 0.90, permutation p = 0.52 at 12B). With a
  context-free score of the answer phrase as a control, the coefficient falls by a fifth to a third (1.67 to 1.33, 1.32 or
  1.09); for long, clause-like answers that control may be too strong. CORR-6 says "the answer words' own probability";
  this entry supersedes that wording.

## CORR-10 (2026-12): qualification of CORR-5
- CORR-5 describes the partial correlation (0.05, p = 0.64) as a result of the preregistered replications. The preregistered
  primary tests were weakly positive (rho = 0.26 at 12B in study 2); the partial correlation is a post hoc decomposition showing that the association cannot be separated from item difficulty,
  with an approximate 95% CI of −0.16 to 0.26, so a weak specific effect is not excluded. The mirror partial (percentage
  answering correctly given prevalence) is also null (−0.09, p = 0.39), because the two predictors correlate −0.81.

