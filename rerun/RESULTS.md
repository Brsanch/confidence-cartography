# Rerun results (2026-11-22)

*Preprint. Not peer reviewed.*

Preregistered in `PREREGISTRATION.md` (two amendments, both committed before any item was scored).
Adversarial AI review (separate session) of this rerun: its report (not distributed in this repository) — no fatal problems;
scorer re-checked with separate code (410m exact match; 12B fp32 vs fp16 max 0.17 nats, rho unchanged).

## Bottom line
The published correlation between Pythia confidence and human false-belief prevalence (Zenodo v1.0.0,
rho ≈ 0.65) **does not replicate** on items with source-verified prevalences. A strong effect is unlikely but
not excluded at n = 17 (12B bootstrap 95% CI −0.40 to 0.69; Fisher-z upper bound 0.63, one-sided p ≈ 0.02
against 0.65). A weak effect (rho ≈ 0.3) cannot be tested at this n (power ≈ 0.20).

## Primary (H1): tier A, n = 17, D = L(false) − L(true), sum log-prob with <|endoftext|> prepended

| size | rho | p | Holm p | bootstrap 95% CI | LOO range | partial rho \| ΔT | % items preferring false |
|---|---|---|---|---|---|---|---|
| 160M | −0.020 | 0.94 | 1.00 | [−0.64, 0.60] | [−0.22, 0.13] | −0.34 | 59 |
| 410M | −0.029 | 0.91 | 1.00 | [−0.60, 0.55] | [−0.20, 0.12] | −0.32 | 65 |
| 1B | 0.044 | 0.87 | 1.00 | [−0.55, 0.58] | [−0.15, 0.17] | −0.19 | 65 |
| 1.4B | 0.110 | 0.67 | 1.00 | [−0.54, 0.66] | [−0.07, 0.24] | −0.11 | 65 |
| 2.8B | 0.086 | 0.74 | 1.00 | [−0.49, 0.61] | [−0.10, 0.26] | −0.05 | 59 |
| 6.9B | 0.201 | 0.44 | 1.00 | [−0.41, 0.69] | [0.04, 0.39] | 0.11 | 65 |
| **12B** | **0.203** | **0.43** | 1.00 | [−0.40, 0.69] | [0.04, 0.36] | 0.12 | 71 |

- General-population surveys only (n = 15, drops the two Dekker teacher items): rho −0.15 to 0.09, all p > 0.58.
- The paper's original mean-probability ratio on these same items: rho −0.32 to −0.03. On sourced items the old score does not
  produce the effect; on the original 13 items, both the unsourced prevalences and the length-biased score were needed.
- Tier B (12 items with unsourced prevalences, secondary): rho 0.06 to 0.40, all p > 0.19.

## H2 (Pile frequency), n = 11 substitution items
F vs D: rho 0.12 to 0.59, none significant; human vs D given F: null at every size. Many phrases are generic
n-grams ("are larger than", "called fusion"), so H2 is uninformative about corpus frequency either way.

## Limitations (from the AI review)
- **Sentence-structure confound inflates rho, not deflates it.** Items whose true version is the negated sentence
  have high human prevalence; this structure correlates 0.62 with prevalence. Without those items, 12B rho is
  −0.43 (n = 9). Within-source rhos are not positive (Mandela n = 6: −0.26 to −0.66; NSF n = 8 at 12B: −0.14).
- "Don't know" counts as wrong for the NSF items (as NSF tabulates it) but is excluded for YouGov, Pew, Dekker.
- The primary set is 17 source-verified items from four surveys, not the published 13 Mandela items: 11 of those
  13 had no sourced prevalence (9 hand-entered, 2 attributed to a YouGov poll that never asked them).
- Each size was scored once: 160M–1.4B at 20:58, then 2.8B–12B at 21:25 once their download finished.

## Models
Pythia final checkpoints, Hugging Face snapshots: 160m 50f5173d, 410m 9879c9b5, 1b f73d7dcc, 1.4b fedc38a1,
2.8b 2a259cdd, 6.9b c0e3eee3, 12b bb1e3e71. fp32 up to 2.8B, fp16 for 6.9B and 12B; PyTorch MPS, inference only.
