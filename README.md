# Confidence Cartography

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.18703505.svg)](https://doi.org/10.5281/zenodo.18703505)

**Preprint. Not peer reviewed.**

This repository holds a correction of my earlier preprint *Confidence Cartography* and the preregistered
replications that followed it.

## What happened

Version 1.0.0 (Zenodo, 2026-02-19) claimed that the probability Pythia language models assign to a statement
tracks how widely people hold the matching false belief. That claim does not hold. It depended on hand-entered
prevalence values and on a length-biased score. Version 1.1 (2026-11-22,
[doi:10.5281/zenodo.24455433](https://doi.org/10.5281/zenodo.24455433)) reported the audit and two preregistered
replications. Version 1.2, in this repository, adds five more preregistered studies.

## Findings in short

- **Across questions: not beyond item difficulty.** The preregistered test was weakly positive (rho = 0.26, 95% CI 0.05 to
  0.44, n = 88). In a post hoc decomposition, holding fixed how many people know the right answer, the share choosing a
  specific false answer does not predict the model (partial rho = 0.05, p = 0.64).
- **Within a question: partly, on mostly quiz-style questions.** Among the wrong answers to the same question, Pythia gives
  more probability to the ones more people choose (12B: b = 1.67, p ≤ 0.0001, the permutation floor). The 11 YouGov questions
  alone do not show it (p = 0.52). A post hoc context-free score of the answer phrase reduces b by about a fifth to a third
  (to 1.33 or 1.09). Part of the agreement is shared word association in text, and how much is unresolved.
- **Proposed mechanisms: no support in these tests** (weak memory, era binding, a health lead). The weak-memory and
  health-lead tests were underpowered, so those are inconclusive, not evidence of absence.
- Only Pythia (160M to 12B) was tested. Nothing here shows the model absorbed human misconceptions as such.

Full write-up: [`paper/confidence_cartography_v1.2.pdf`](paper/confidence_cartography_v1.2.pdf). A plain
summary of all seven studies is in [`rerun/SUMMARY.md`](rerun/SUMMARY.md). Every correction to earlier claims is
logged in [`CORRECTIONS.md`](CORRECTIONS.md).

## Layout

| path | what it is |
|---|---|
| `paper/` | the version 1.2 manuscript (markdown source, LaTeX, PDF) and the published version 1.1 PDF |
| `rerun/` | preregistrations, item sets with source records, per-item scores, analysis scripts and results for studies 1 to 7 |
| `toolkit/` | a small tested Python package for teacher-forced token confidence (see `toolkit/README.md`) |
| `legacy_v1.0.0/` | the version 1.0.0 scripts and data, kept only so the withdrawn claims can be audited |
| `CORRECTIONS.md` | dated corrections |
| `SHA256SUMS` | checksums of the files in this release |

## Reproducing the replications

The per-item scores (`rerun/scores*/`) and results (`rerun/results*.json`) are included, so the analyses run
without a GPU:

```bash
pip install numpy scipy pandas
python rerun/analyze3.py        # study 3; analyze2.py, analyze4.py, ... for the others
```

Re-scoring needs `torch`, `transformers` (4.x) and the Pythia checkpoints from Hugging Face:
`python rerun/score.py` (see the header of each script and the matching `PREREGISTRATION*.md`). The preregistrations
are reproduced as committed, including any amendments, and some refer to review reports and scratch folders that are
not part of this release. The scripts in the `*_review/` folders are the AI reviewers' reproduction code; some were
written for scratch directories and may need path edits. The post hoc prior-controlled numbers of study 3 come from
`rerun/study3_prior/review.py` (outputs in `review_*_out.txt`).

## How this was made

Analysis code, survey-source searches and adversarial reviews were produced with AI assistants working under my
direction. The reviews were separate AI review sessions, not peer review, and their reports are not part of this
release. Preregistration
timestamps are self-attested (version-control commits, not an external registry). I am responsible for the content.

## Citing and licence

Cite as in [`CITATION.cff`](CITATION.cff). Code is MIT-licensed ([`LICENSE`](LICENSE)); the manuscript and documentation are
CC BY 4.0 ([`LICENSE-TEXT.md`](LICENSE-TEXT.md)). Third-party survey PDFs are not redistributed; source URLs and a fetch script are in
`rerun/study6_sources/` (see `NOTICE.md`). Survey questions quoted in `rerun/candidates/` belong to their publishers. The concept DOI
10.5281/zenodo.18703505 resolves to the latest Zenodo version; the uncorrected version 1.0.0 is
[10.5281/zenodo.18703506](https://doi.org/10.5281/zenodo.18703506) and should not be cited as a finding.
