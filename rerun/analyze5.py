"""Study 5 analysis exactly as preregistered (PREREGISTRATION_STUDY5.md).

Reads rerun/scores3/, rerun/items3.json, rerun/counts4.json, rerun/counts5.json, rerun/study5_terms.json.
  python3 rerun/analyze5.py  -> prints the report and writes rerun/results5.json
"""
import json
from itertools import combinations

import numpy as np

from analyze import SIZES
from analyze3 import load

PRIMARY = "12b"
N = 10_000
B0 = 1.673  # study 3 preregistered b at 12B


def attach(Q):
    c4 = json.load(open("rerun/counts4.json"))
    c5 = json.load(open("rerun/counts5.json"))
    K = json.load(open("rerun/study5_terms.json"))
    items = {q["id"]: q for q in json.load(open("rerun/items3.json"))["questions"]}
    for q in Q:
        it = items[q["id"]]
        q["short"] = all(len(w["span"].split()) <= 2 for w in it["wrong"])
        q["correct_pct"] = it["correct"]["pct"]
        q["m_raw"] = q["correct_L"] - max(w["L"] for w in q["wrong"])
        for k, w in enumerate(q["wrong"]):
            key = f"{q['id']}::W{k}"
            w["F"] = np.log1p(c4[key]["F"])
            w["A1"] = np.log1p(c4[key]["A"])
            w["Ak"] = [np.log1p(c5[f"{key}::{kw}"]["A"]) for kw in K[q["id"]]]
            w["A3"] = float(np.mean(w["Ak"]))
    ms = np.array([q["m_raw"] for q in Q])
    hs = np.array([q["correct_pct"] for q in Q], float)
    for q in Q:
        q["m"] = (q["m_raw"] - ms.mean()) / ms.std()
        q["h"] = (q["correct_pct"] - hs.mean()) / hs.std()
    return Q


def pair_rows(Q, A="A3", perm_rng=None):
    R = []
    for q in Q:
        pc = [w["pct"] for w in q["wrong"]]
        if perm_rng is not None:
            pc = list(perm_rng.permutation(pc))
        for i, j in combinations(range(len(q["wrong"])), 2):
            a, b = q["wrong"][i], q["wrong"][j]
            dp = np.log(pc[i]) - np.log(pc[j])
            dA = a[A] - b[A]
            R.append({"dL": a["L"] - b["L"], "dp": dp, "dT": a["T"] - b["T"], "dF": a["F"] - b["F"], "dA": dA,
                      "dp_m": dp * q["m"], "dA_m": dA * q["m"], "dA_h": dA * q["h"],
                      "dlnpct": np.log(a["pct"]) - np.log(b["pct"])})
    return R


def ols(R, y, xs):
    X = np.array([[r[x] for x in xs] for r in R])
    Y = np.array([r[y] for r in R])
    return np.linalg.lstsq(X, Y, rcond=None)[0]


def boot(Q, fn, k, seed):
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(N):
        idx = rng.integers(0, len(Q), len(Q))
        out.append(fn([Q[i] for i in idx]))
    out = np.array(out)
    return [[float(np.percentile(out[:, j], 2.5)), float(np.percentile(out[:, j], 97.5))] for j in range(k)]


def h5a(Q, A="A3", full=True, seed=1):
    xs = ["dp", "dT", "dF", "dA"]
    coef = ols(pair_rows(Q, A), "dL", xs)
    res = dict(zip(["b", "c_T", "d_F", "e_A"], map(float, coef)), share_removed=float(1 - coef[0] / B0))
    if full:
        rng = np.random.default_rng(seed)
        perm = np.array([ols(pair_rows(Q, A, rng), "dL", xs)[0] for _ in range(N)])
        res["p_perm"] = float((np.sum(np.abs(perm) >= abs(coef[0])) + 1) / (N + 1))
        res["ci95"] = dict(zip(["b", "c_T", "d_F", "e_A"], boot(Q, lambda S: ols(pair_rows(S, A), "dL", xs), 4, seed)))
    return res


def h5b(Q, seed=2):
    xs = ["dp", "dp_m", "dT", "dF", "dA", "dA_m"]
    names = ["b", "b_m", "c_T", "d_F", "e_A", "e_m"]
    coef = ols(pair_rows(Q), "dL", xs)
    return {"coef": dict(zip(names, map(float, coef))),
            "ci95": dict(zip(names, boot(Q, lambda S: ols(pair_rows(S), "dL", xs), 6, seed)))}


def h5c(Q, seed=3):
    xs = ["dF", "dA", "dA_h"]
    names = ["f_F", "g_A", "g_h"]
    coef = ols(pair_rows(Q), "dlnpct", xs)
    return {"coef": dict(zip(names, map(float, coef))),
            "ci95": dict(zip(names, boot(Q, lambda S: ols(pair_rows(S), "dlnpct", xs), 3, seed)))}


def reliability(Q):
    diffs = [[], [], []]
    for q in Q:
        if len(q["wrong"][0]["Ak"]) != 3:
            continue  # reliability uses questions with all three keywords
        for a, b in combinations(q["wrong"], 2):
            for k in range(3):
                diffs[k].append(a["Ak"][k] - b["Ak"][k])
    C = np.corrcoef(np.array(diffs))
    r = float(np.mean([C[0, 1], C[0, 2], C[1, 2]]))
    return {"mean_pairwise_r": r, "spearman_brown_3": float(3 * r / (1 + 2 * r))}


def main():
    out = {"sizes": {}}
    for size in SIZES:
        Q = load(size)
        if Q is None:
            continue
        Q = attach(Q)
        full = size == PRIMARY
        res = {"H5a": h5a(Q, full=full), "H5a_short": h5a([q for q in Q if q["short"]], full=full, seed=4),
               "H5a_singlekw": h5a(Q, A="A1", full=False)}
        if full:
            res["H5b"] = h5b(Q)
            res["H5c"] = h5c(Q)
            res["reliability"] = reliability(Q)
            res["n_short"] = sum(q["short"] for q in Q)
        out["sizes"][size] = res
    json.dump(out, open("rerun/results5.json", "w"), indent=1)
    print(f"{'size':<6} {'b(A3)':>7} {'removed':>8} {'e_A3':>6} {'b short':>8} {'b(A1)':>7}")
    for s, r in out["sizes"].items():
        print(f"{s:<6} {r['H5a']['b']:>7.3f} {100 * r['H5a']['share_removed']:>7.0f}% {r['H5a']['e_A']:>6.3f} "
              f"{r['H5a_short']['b']:>8.3f} {r['H5a_singlekw']['b']:>7.3f}")
    r = out["sizes"].get(PRIMARY)
    if r:
        print("12B H5a:", {k: r["H5a"][k] for k in ("b", "p_perm", "share_removed")}, "CI", r["H5a"]["ci95"])
        print("12B H5a short (n=%d):" % r["n_short"], {k: r["H5a_short"][k] for k in ("b", "p_perm", "share_removed")},
              "CI", r["H5a_short"]["ci95"]["b"])
        print("reliability:", r["reliability"])
        print("H5b:", json.dumps(r["H5b"]))
        print("H5c:", json.dumps(r["H5c"]))


if __name__ == "__main__":
    main()
