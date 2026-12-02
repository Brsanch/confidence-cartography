"""Post hoc decomposition of the study 2 association (not preregistered). Run from the repository root:
    python3 rerun/decomposition2.py
Reads rerun/scores2/pythia_12b.json and rerun/items2_scored.json; prints Spearman and partial Spearman correlations
for Pythia-12B on the 88 primary items. D = log P(false) - log P(true)."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, "rerun")
from analyze import partial_spearman  # noqa: E402

meta = {i["id"]: i for i in json.load(open("rerun/items2_scored.json"))}
rows = [r for r in json.load(open("rerun/scores2/pythia_12b.json"))["rows"] if r["tier"] == "P"]
D = np.array([r["D"] for r in rows])
H = np.array([r["human_ratio"] for r in rows])           # false / (false + correct)
F = np.array([meta[r["id"]]["false_pct"] for r in rows])  # share choosing the false answer
C = np.array([meta[r["id"]]["correct_pct"] for r in rows])  # share choosing the correct answer


def sp(a, b):
    r, p = stats.spearmanr(a, b)
    return f"rho = {r:+.3f}, p = {p:.3f}"


def part(a, b, c):
    r, p = partial_spearman(a, b, c)
    return f"partial rho = {r:+.3f}, p = {p:.3f}"


print(f"n = {len(D)}")
print("D vs prevalence H:                       ", sp(D, H))
print("corr(H, correct%):                       ", sp(H, C))
print("D vs H given correct%:                   ", part(H, D, C))
print("D vs false% given correct%:              ", part(F, D, C))
print("D vs correct% given H (mirror):          ", part(C, D, H))
print("D vs correct% given false%:              ", part(C, D, F))
