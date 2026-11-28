import json, sys
from itertools import combinations
import numpy as np
sys.path.insert(0, "rerun")
import analyze5 as A5
from analyze3 import load
K5 = json.load(open("rerun/study5_terms.json")); K4 = json.load(open("rerun/study4_terms.json"))
Q = A5.attach(load("12b"))
S = []
for q in Q:
    ks = [k.lower() for k in K5[q["id"]]]
    if K4[q["id"]].lower() in ks and len(ks) >= 2:
        j = ks.index(K4[q["id"]].lower())
        for w in q["wrong"]:
            w["Aown"] = w["Ak"][j]; w["Aother"] = np.mean([a for i, a in enumerate(w["Ak"]) if i != j])
        S.append(q)
def fit(S, y, xs, n=1000, seed=0):
    def R(S):
        X, Y = [], []
        for q in S:
            for a, b in combinations(q["wrong"], 2):
                d = {k: a[k] - b[k] for k in ("L", "T", "F", "A1", "A3", "Aown", "Aother")}
                d["p"] = np.log(a["pct"]) - np.log(b["pct"])
                X.append([d[x] for x in xs]); Y.append(d[y])
        return np.linalg.lstsq(np.array(X), np.array(Y), rcond=None)[0]
    e = R(S); rng = np.random.default_rng(seed)
    bs = np.array([R([S[i] for i in rng.integers(0, len(S), len(S))]) for _ in range(n)])
    lo, hi = np.percentile(bs, [2.5, 97.5], axis=0)
    return "  ".join(f"{x}={a:+.2f}[{l:+.2f},{h:+.2f}]" for x, a, l, h in zip(xs, e, lo, hi))
for nm, sub in (("overlap all", S), ("overlap short", [q for q in S if q["short"]])):
    print(nm, "n", len(sub))
    for xs in (["p", "T"], ["p", "T", "F"], ["p", "T", "F", "A1"], ["p", "T", "F", "Aown"], ["p", "T", "F", "Aother"], ["p", "T", "F", "A3"], ["p", "T", "F", "Aown", "Aother"]):
        print("  model ", fit(sub, "L", xs))
    for xs in (["F", "Aown"], ["F", "Aother"], ["F", "A3"], ["F", "Aown", "Aother"]):
        print("  people", fit(sub, "p", xs))
