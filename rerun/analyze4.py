"""Study 4 analysis exactly as preregistered (PREREGISTRATION_STUDY4.md).

Reads rerun/scores3/, rerun/items3.json, rerun/counts4.json, rerun/study3_prior/prior_*.json.
  python3 rerun/analyze4.py  -> prints the report and writes rerun/results4.json
"""
import json
from itertools import combinations
from pathlib import Path

import numpy as np

from analyze import SIZES, holm
from analyze3 import load

PRIMARY = "12b"
N = 10_000


def attach(Q, size):
    counts = json.load(open("rerun/counts4.json"))
    prior_p = Path(f"rerun/study3_prior/prior_{size}.json")
    prior = json.load(open(prior_p)) if prior_p.exists() else None
    for q in Q:
        for k, w in enumerate(q["wrong"]):
            c = counts[f"{q['id']}::W{k}"]
            w["F"], w["A"], w["S"] = (np.log1p(c[x]) for x in ("F", "A", "S"))
            w["P"] = prior[f"{q['id']}::W{k}"]["answer"][0] if prior else np.nan
    return Q


def rows(Q, cov, rng=None):
    """Pair rows: [dL, dlnpct, dT, d<cov>...] over unordered wrong-option pairs; pct permuted within question."""
    R = []
    for q in Q:
        pc = [w["pct"] for w in q["wrong"]]
        if rng is not None:
            pc = list(rng.permutation(pc))
        for i, j in combinations(range(len(q["wrong"])), 2):
            a, b = q["wrong"][i], q["wrong"][j]
            R.append([a["L"] - b["L"], np.log(pc[i]) - np.log(pc[j]), a["T"] - b["T"]] + [a[c] - b[c] for c in cov])
    return np.array(R)


def fit(R):
    return np.linalg.lstsq(R[:, 1:], R[:, 0], rcond=None)[0]


def model_test(Q, cov, seed, full=True):
    coef = fit(rows(Q, cov))
    names = ["b", "c_T"] + [f"coef_{c}" for c in cov]
    res = dict(zip(names, map(float, coef)))
    if not full:
        return res
    rng = np.random.default_rng(seed)
    perm = np.array([fit(rows(Q, cov, rng))[0] for _ in range(N)])
    res["p_perm"] = float((np.sum(np.abs(perm) >= abs(coef[0])) + 1) / (N + 1))
    boots = []
    for _ in range(N):
        idx = rng.integers(0, len(Q), len(Q))
        boots.append(fit(rows([Q[i] for i in idx], cov)))
    boots = np.array(boots)
    res["ci95"] = {n: [float(np.percentile(boots[:, k], 2.5)), float(np.percentile(boots[:, k], 97.5))]
                   for k, n in enumerate(names)}
    return res


def human_model(Q, seed):
    """Within-question: d ln(pct) = f dF + g dA + h dS (no intercept), with question bootstrap."""
    def R(QQ):
        out = []
        for q in QQ:
            for a, b in combinations(q["wrong"], 2):
                out.append([np.log(a["pct"]) - np.log(b["pct"]), a["F"] - b["F"], a["A"] - b["A"], a["S"] - b["S"]])
        return np.array(out)
    coef = np.linalg.lstsq(R(Q)[:, 1:], R(Q)[:, 0], rcond=None)[0]
    rng = np.random.default_rng(seed)
    boots = []
    for _ in range(N):
        idx = rng.integers(0, len(Q), len(Q))
        M = R([Q[i] for i in idx])
        boots.append(np.linalg.lstsq(M[:, 1:], M[:, 0], rcond=None)[0])
    boots = np.array(boots)
    return {n: {"coef": float(coef[k]), "ci95": [float(np.percentile(boots[:, k], 2.5)),
                                                 float(np.percentile(boots[:, k], 97.5))]}
            for k, n in enumerate(["F", "A", "S"])}


def main():
    out = {"sizes": {}}
    for size in SIZES:
        Q = load(size)
        if Q is None:
            continue
        Q = attach(Q, size)
        full = size == PRIMARY
        res = {"primary_FA": model_test(Q, ["F", "A"], 1),
               "plus_S": model_test(Q, ["F", "A", "S"], 2, full),
               "no_corpus": model_test(Q, [], 3, False)}
        if not np.isnan(Q[0]["wrong"][0]["P"]):
            res["plus_prior"] = model_test(Q, ["F", "A", "P"], 4, full)
        if full:
            res["human_on_corpus"] = human_model(Q, 5)
        out["sizes"][size] = res
    done = list(out["sizes"])
    for s, a in zip(done, holm([out["sizes"][s]["primary_FA"]["p_perm"] for s in done])):
        out["sizes"][s]["primary_FA"]["p_holm"] = a
    pr = out["sizes"].get(PRIMARY, {}).get("primary_FA")
    if pr:
        lo, hi = pr["ci95"]["b"]
        out["verdict"] = ("b remains above 0 after corpus frequency and association" if pr["p_perm"] < 0.05 and lo > 0
                          else "b not distinguishable from 0 after corpus covariates")
    json.dump(out, open("rerun/results4.json", "w"), indent=1)
    print(f"{'size':<6} {'b(none)':>8} {'b(F,A)':>7} {'p':>7} {'p_holm':>7} {'coef_A':>7} {'b(+S)':>7} {'coef_S':>7} {'b(+prior)':>9}")
    for s in done:
        r = out["sizes"][s]
        print(f"{s:<6} {r['no_corpus']['b']:>8.3f} {r['primary_FA']['b']:>7.3f} {r['primary_FA']['p_perm']:>7.4f} "
              f"{r['primary_FA']['p_holm']:>7.4f} {r['primary_FA']['coef_A']:>7.3f} {r['plus_S']['b']:>7.3f} "
              f"{r['plus_S']['coef_S']:>7.3f} {r.get('plus_prior', {}).get('b', float('nan')):>9.3f}")
    p12 = out["sizes"].get(PRIMARY)
    if p12:
        print("12B primary CIs:", json.dumps(p12["primary_FA"]["ci95"]))
        print("12B +S:", {k: v for k, v in p12["plus_S"].items() if k in ("b", "p_perm", "coef_S")}, p12["plus_S"].get("ci95", {}).get("coef_S"))
        print("12B human ~ corpus:", json.dumps(p12["human_on_corpus"]))
    print("VERDICT (12B):", out.get("verdict"))


if __name__ == "__main__":
    main()
