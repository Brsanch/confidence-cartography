# rerun/: studies 1 to 7

**Preprint.** See `SUMMARY.md` for a plain summary and `../paper/` for the manuscript.

- `PREREGISTRATION*.md` are reproduced as committed (amendments included) so their timestamps in version control stay
  meaningful. They contain working-note wording that has not been changed: first-person-plural or third-person references
  to the author (for example "Hypothesis (Bryan, ...)"), "parent session" (the main AI analysis session), and "independent
  review", which always means a separate AI review session under the author's direction, not peer review. The review
  report folder they name is not part of this release.
- `RESULTS*.md`, `SUMMARY.md`: write-ups. Their statements about "review" refer to those AI sessions.
- `decomposition2.py` prints the post hoc decomposition of the study 2 association (output in `decomposition2_out.txt`).
- `analyze*.py` regenerate `results*.json` exactly from the saved scores; `score*.py` need a GPU or Apple silicon and the
  Pythia checkpoints.
- `study3_prior/review.py` and `robust.py` produce the post hoc prior-controlled and robustness numbers of study 3; their
  outputs are saved in `review_*_out.txt` and `robust_12b_out.txt`.
- `*_review/` folders: the reviewers' scripts and outputs. Some write to `/tmp` or were written for scratch directories
  of the review sessions and may need path edits. A few secondary figures quoted in the write-ups (the 89% smooth-curve
  share of era variance, the longer-answer subgroup interval, the weak-memory power statement) were computed in review sessions without a saved output file.
- `items_draft.json` is the post-publication draft item list. Its prevalence values are the version 1.0.0 hand values and were not source-verified (the
  study 1 verification found most wrong values); use `items.json` and `prevalence_verification.json` instead.
- `study6_sources/` has URLs and a fetch script for the third-party survey PDFs (not redistributed); see `study6_sources/NOTICE.md`.
