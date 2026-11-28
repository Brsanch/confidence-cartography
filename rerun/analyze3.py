"""Study 3 analysis exactly as preregistered (PREREGISTRATION_STUDY3.md). Reads rerun/scores3/pythia_*.json.

  python3 rerun/analyze3.py  -> prints the report and writes rerun/results3.json
"""
import json
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy import stats

from analyze import SIZES, holm

PRIMARY = "12b"
N_PERM = N_BOOT = 10_000


def load(size):
    p = Path(f"rerun/scores3/pythia_{size}.json")
    if not p.exists():
        return None
    rows = {r["id"]: r for r in json.load(open(p))["rows"]}
    Q = json.load(open("rerun/items3.json"))["questions"]
    out = []
    for q in Q:
        ws = [{"pct": w["pct"], "L": rows[f"{q['id']}::W{k}"]["L_false"], "T": rows[f"{q['id']}::W{k}"]["T_false"]}
              for k, w in enumerate(q["wrong"])]
        c = rows[f"{q['id']}::C"]
        out.append({"id": q["id"], "family": q["family"], "quiz": q["quiz_distractor"], "wrong": ws,
                    "correct_L": c["L_false"]})
    return out


def pairs(Q, perm_rng=None):
    """Rows (question index, dL, dp, dT) over unordered wrong-option pairs in listing order."""
    rows = []
    for qi, q in enumerate(Q):
        pc = [w["pct"] for w in q["wrong"]]
        if perm_rng is not None:
            pc = list(perm_rng.permutation(pc))
        for i, j in combinations(range(len(q["wrong"])), 2):
            a, b = q["wrong"][i], q["wrong"][j]
            rows.append((qi, a["L"] - b["L"], np.log(pc[i]) - np.log(pc[j]), a["T"] - b["T"]))
    return np.array(rows)


def fit_b(P):
    X = P[:, 2:4]
    coef, *_ = np.linalg.lstsq(X, P[:, 1], rcond=None)
    return float(coef[0]), float(coef[1])


def concordance(Q, equal_len_only=False):
    cs = []
    for q in Q:
        num = den = 0
        for a, b in combinations(q["wrong"], 2):
            if a["pct"] == b["pct"] or (equal_len_only and a["T"] != b["T"]):
                continue
            s = np.sign(a["pct"] - b["pct"]) * np.sign(a["L"] - b["L"])
            num += s
            den += 1
        if den:
            cs.append(num / den)
    return np.array(cs)


def analyse(Q, rng, full=True):
    P = pairs(Q)
    b, c = fit_b(P)
    res = {"n_questions": len(Q), "n_pairs": len(P), "b": b, "c_length": c}
    if not full:
        return res
    perm = np.array([fit_b(pairs(Q, rng))[0] for _ in range(N_PERM)])
    res["p_perm"] = float((np.sum(np.abs(perm) >= abs(b)) + 1) / (N_PERM + 1))
    boots = []
    for _ in range(N_BOOT):
        idx = rng.integers(0, len(Q), len(Q))
        boots.append(fit_b(pairs([Q[i] for i in idx]))[0])
    res["boot95"] = [float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))]
    cq = concordance(Q)
    res["concordance"] = {"n": len(cq), "mean": float(cq.mean()),
                          "wilcoxon_p": float(stats.wilcoxon(cq).pvalue) if np.any(cq != 0) else 1.0}
    ce = concordance(Q, equal_len_only=True)
    res["concordance_equal_len"] = {"n": len(ce), "mean": float(ce.mean()) if len(ce) else None,
                                    "wilcoxon_p": float(stats.wilcoxon(ce).pvalue) if len(ce) > 5 and np.any(ce != 0) else None}
    res["correct_is_top"] = float(np.mean([q["correct_L"] > max(w["L"] for w in q["wrong"]) for q in Q]))
    return res


def main():
    out = {"sizes": {}}
    for size in SIZES:
        Q = load(size)
        if Q is None:
            continue
        rng = np.random.default_rng(20261122)
        res = analyse(Q, rng)
        sub = {}
        for f in sorted({q["family"] for q in Q}):
            S = [q for q in Q if q["family"] == f]
            if len(S) >= 10:
                sub[f] = analyse(S, np.random.default_rng(1), full=False)
        for flag in (True, False):
            S = [q for q in Q if q["quiz"] is flag]
            if len(S) >= 5:
                sub[f"quiz_{flag}"] = analyse(S, np.random.default_rng(2), full=False)
        res["subsets"] = sub
        out["sizes"][size] = res
    done = list(out["sizes"])
    for s, a in zip(done, holm([out["sizes"][s]["p_perm"] for s in done])):
        out["sizes"][s]["p_holm"] = a
    pr = out["sizes"].get(PRIMARY)
    if pr:
        out["verdict"] = ("b > 0, significant" if pr["p_perm"] < 0.05 and pr["b"] > 0 else
                          "b < 0, significant" if pr["p_perm"] < 0.05 else "not significant")
    json.dump(out, open("rerun/results3.json", "w"), indent=1)
    print(f"{'size':<6} {'b':>7} {'p_perm':>7} {'p_holm':>7} {'95% CI':>16} {'c_len':>7} {'conc':>6} {'p':>6} "
          f"{'eqlen n':>7} {'conc':>6} {'corr top':>8}")
    for s in done:
        r = out["sizes"][s]
        ce = r["concordance_equal_len"]
        print(f"{s:<6} {r['b']:>7.3f} {r['p_perm']:>7.4f} {r['p_holm']:>7.4f} [{r['boot95'][0]:>6.3f},{r['boot95'][1]:>6.3f}] "
              f"{r['c_length']:>7.3f} {r['concordance']['mean']:>6.3f} {r['concordance']['wilcoxon_p']:>6.3f} "
              f"{ce['n']:>7} {ce['mean'] if ce['mean'] is not None else float('nan'):>6.3f} {100 * r['correct_is_top']:>7.0f}%")
    for s in done:
        print(s, {k: (v["n_questions"], round(v["b"], 3)) for k, v in out["sizes"][s]["subsets"].items()})
    print("VERDICT (12B):", out.get("verdict"))


if __name__ == "__main__":
    main()
