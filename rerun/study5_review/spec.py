import json, sys
from itertools import combinations
import numpy as np
sys.path.insert(0, "rerun")
import analyze5 as A5
from analyze3 import load
F = {k: v[0] for k, v in json.load(open("kwfreq.json")).items()}
K5 = json.load(open("rerun/study5_terms.json")); K4 = json.load(open("rerun/study4_terms.json"))
f5 = np.array([F[k] for v in K5.values() for k in v]); f4 = np.array([F[v] for v in K4.values()])
print("median unigram count: K5 keywords %.0f, K4 keywords %.0f" % (np.median(f5), np.median(f4)))
print("share > 1M: K5 %.2f K4 %.2f" % ((f5 > 1e6).mean(), (f4 > 1e6).mean()))
thr = np.median(f5)
Q = A5.attach(load("12b"))
for q in Q:
    ks = K5[q["id"]]; fr = [F[k] for k in ks]; j = int(np.argmin(fr))
    spec = [i for i, k in enumerate(ks) if F[k] <= 1e6] or [j]
    for w in q["wrong"]:
        w["Arare"] = w["Ak"][j]; w["Aspec"] = np.mean([w["Ak"][i] for i in spec])
    q["nspec"] = len(spec)
print("questions: mean # keywords <=1M occurrences: %.2f" % np.mean([q["nspec"] for q in Q]))
def fit(S, y, xs, n=1000):
    def R(S):
        X, Y = [], []
        for q in S:
            for a, b in combinations(q["wrong"], 2):
                d = {k: a[k] - b[k] for k in ("L", "T", "F", "A1", "A3", "Arare", "Aspec")}
                d["p"] = np.log(a["pct"]) - np.log(b["pct"]); X.append([d[x] for x in xs]); Y.append(d[y])
        return np.linalg.lstsq(np.array(X), np.array(Y), rcond=None)[0]
    e = R(S); rng = np.random.default_rng(0)
    bs = np.array([R([S[i] for i in rng.integers(0, len(S), len(S))]) for _ in range(n)])
    lo, hi = np.percentile(bs, [2.5, 97.5], axis=0)
    return "  ".join(f"{x}={a:+.2f}[{l:+.2f},{h:+.2f}]" for x, a, l, h in zip(xs, e, lo, hi))
for nm, S in (("all", Q), ("short", [q for q in Q if q["short"]])):
    for xs in (["p", "T", "F", "A1"], ["p", "T", "F", "A3"], ["p", "T", "F", "Arare"], ["p", "T", "F", "Aspec"]):
        print(nm, "model ", fit(S, "L", xs))
    for xs in (["F", "Arare"], ["F", "Aspec"]):
        print(nm, "people", fit(S, "p", xs))
