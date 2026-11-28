# Release notes: version 1.2

**Preprint. Not peer reviewed.**

- **Manuscript:** `paper/confidence_cartography_v1.2.pdf` (10 pages). It repeats the version 1.1 audit and studies 1 and 2,
  and adds preregistered studies 3 to 7. Rebuild with `paper/build.sh` (pandoc and xelatex; the script fails on any
  LaTeX warning).
- **Main result:** across questions, a post hoc decomposition finds no evidence beyond item difficulty that model confidence tracks how widely a specific false belief is held.
  Within a question, on mostly quiz-style items, Pythia's wrong answers follow people's choices (not shown on the 11 YouGov questions alone; a post hoc answer-phrase score reduces the coefficient by about a fifth to a third); part of this is shared word association in text.
  Proposed mechanisms find no support in these tests (weak memory and health lead: underpowered, so inconclusive). Only Pythia was tested.
- **Data and code:** `rerun/` has preregistrations, item sets, source records, per-item scores, results and analysis
  scripts. All `rerun/analyze*.py` scripts reproduce the committed `results*.json` byte for byte from the files in
  this release. Post hoc numbers (answer-word prior) come from `rerun/study3_prior/review.py`.
- **Toolkit:** `toolkit/` (version 0.1.1) with withdrawal notices on the Mandela benchmark; 46 tests pass.
- **Legacy:** version 1.0.0 scripts and data moved to `legacy_v1.0.0/` with a notice.
- **Integrity:** `SHA256SUMS` lists every file in this release.
- **Versions:** concept DOI 10.5281/zenodo.18703505; version 1.0.0 (uncorrected) 10.5281/zenodo.18703506; version 1.1
  10.5281/zenodo.24455433.
