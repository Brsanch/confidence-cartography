"""Reviewer re-analysis of study 4. Run from repo root: python3 rerun/study4_review/rev.py [nperm]"""
import json, sys, copy
from itertools import combinations
import numpy as np
sys.path.insert(0, "rerun")
from analyze3 import load
import analyze4 as A4

NR = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
C = json.load(open("rerun/counts4.json"))


def getQ(size="12b"):
    Q = A4.attach(load(size), size)
    for q in Q:
        for k, w in enumerate(q["wrong"]):
            c = C[f"{q['id']}::W{k}"]
            w["key"] = f"{q['id']}::W{k}"
            w["nw"] = len(c["span"].split())
            w["rawA"], w["rawF"], w["rawS"] = c["A"], c["F"], c["S"]
            w["Aapprox"] = c["approx"]["A"]
            w["PMI"] = w["A"] - w["F"]
    return Q


def rows(Q, cov, rng=None):
    return A4.rows(Q, cov, rng)


def fit(R, cols=None):
    X = R[:, 1:]
    return np.linalg.lstsq(X, R[:, 0], rcond=None)[0]


def test(Q, cov, seed=0, nb=NR, nperm=NR, human=True):
    """cov list; human=True includes dlnpct (b) as first regressor."""
    rng = np.random.default_rng(seed)
    def f(QQ, r=None):
        R = rows(QQ, cov, r)
        if not human:
            R = np.delete(R, 1, axis=1)
        return fit(R)
    coef = f(Q)
    names = (["b"] if human else []) + ["c_T"] + cov
    res = {n: float(c) for n, c in zip(names, coef)}
    boots = np.array([f([Q[i] for i in rng.integers(0, len(Q), len(Q))]) for _ in range(nb)])
    res["ci"] = {n: [round(float(np.percentile(boots[:, k], 2.5)), 3), round(float(np.percentile(boots[:, k], 97.5)), 3)]
                 for k, n in enumerate(names)}
    if human and nperm:
        perm = np.array([f(Q, rng)[0] for _ in range(nperm)])
        res["p"] = float((np.sum(np.abs(perm) >= abs(coef[0])) + 1) / (nperm + 1))
    res["nq"] = len(Q)
    res["npairs"] = len(rows(Q, cov))
    return res


def fmt(r):
    s = " ".join(f"{k}={r[k]:.3f}[{r['ci'][k][0]:.2f},{r['ci'][k][1]:.2f}]" for k in r["ci"])
    return s + (f" p={r['p']:.4f}" if "p" in r else "") + f" nq={r['nq']} npairs={r['npairs']}"


def human_fit(Q, cov, seed=0, nb=NR):
    def R(QQ):
        out = []
        for q in QQ:
            for a, b in combinations(q["wrong"], 2):
                out.append([np.log(a["pct"]) - np.log(b["pct"])] + [a[c] - b[c] for c in cov])
        return np.array(out)
    M = R(Q)
    coef = np.linalg.lstsq(M[:, 1:], M[:, 0], rcond=None)[0]
    pred = M[:, 1:] @ coef
    r2 = 1 - np.sum((M[:, 0] - pred) ** 2) / np.sum(M[:, 0] ** 2)  # uncentred (through origin)
    rng = np.random.default_rng(seed)
    boots = np.array([np.linalg.lstsq(*(lambda m: (m[:, 1:], m[:, 0]))(R([Q[i] for i in rng.integers(0, len(Q), len(Q))])), rcond=None)[0] for _ in range(nb)])
    return {c: (round(float(coef[k]), 3), [round(float(np.percentile(boots[:, k], 2.5)), 3), round(float(np.percentile(boots[:, k], 97.5)), 3)]) for k, c in enumerate(cov)} | {"R2_uncentred": round(float(r2), 3)}


if __name__ == "__main__":
    Q = getQ()
    print("== reproduce (NR=%d)" % NR)
    for cov, s in ((["F", "A"], 1), (["F", "A", "S"], 2), ([], 3), (["F", "A", "P"], 4), (["P"], 6)):
        print(cov, fmt(test(Q, cov, s)))
    print("human F,A,S:", human_fit(Q, ["F", "A", "S"]))
    print("human A only:", human_fit(Q, ["A"]))
    print("human F only:", human_fit(Q, ["F"]))
    print("human F,A:", human_fit(Q, ["F", "A"]))
    print("human PMI only:", human_fit(Q, ["PMI"]))
    print("human P:", human_fit(Q, ["P"]))
    print("human F,A,P:", human_fit(Q, ["F", "A", "P"]))

    R = rows(Q, ["F", "A", "S", "P"])
    names = ["dL", "dlnpct", "dT", "dF", "dA", "dS", "dP"]
    cc = np.corrcoef(R.T)
    print("== pair-difference correlation matrix (centred)")
    print("      " + " ".join(f"{n:>7}" for n in names))
    for n, row in zip(names, cc):
        print(f"{n:>6} " + " ".join(f"{x:7.3f}" for x in row))
    # uncentred (cosine) since model is through origin
    nrm = np.sqrt((R ** 2).sum(0))
    cos = (R.T @ R) / np.outer(nrm, nrm)
    print("cos(dF,dA)=%.3f cos(dA,dlnpct)=%.3f cos(dA,dL)=%.3f cos(dF,dL)=%.3f cos(dP,dA)=%.3f cos(dP,dF)=%.3f" % (
        cos[3, 4], cos[4, 1], cos[4, 0], cos[3, 0], cos[6, 4], cos[6, 3]))

    print("== model side: A alone, F alone, PMI, etc.")
    for cov in (["A"], ["F"], ["PMI"], ["F", "PMI"], ["A", "P"], ["PMI", "P"]):
        print(cov, fmt(test(Q, cov, 7, nperm=0)))
    print("model WITHOUT human term:")
    for cov in (["F", "A"], ["A"], ["F", "A", "P"]):
        print(cov, fmt(test(Q, cov, 8, human=False)))

    print("== robustness of primary (F,A)")
    for fam in sorted({q["family"] for q in Q}):
        S = [q for q in Q if q["family"] != fam]
        print("drop", fam, fmt(test(S, ["F", "A"], 9)))
        print("   +P", fmt(test(S, ["F", "A", "P"], 9, nperm=0)))
    for maxw in (1, 2):
        S = [q for q in Q if all(w["nw"] <= maxw for w in q["wrong"])]
        print(f"all spans <= {maxw} words", fmt(test(S, ["F", "A"], 10)))
        print("   +P", fmt(test(S, ["F", "A", "P"], 10, nperm=0)))
        print("   A only", fmt(test(S, ["A"], 10, nperm=0)))
        print("   human F,A:", human_fit(S, ["F", "A"]))
    # option-level filter: drop options with A==0 or F==0, keep questions with >=2 options left
    for crit, lab in ((lambda w: w["rawA"] > 0 and w["rawF"] > 0, "drop zero A/F options"),
                      (lambda w: w["rawA"] > 0 and w["rawF"] > 0 and w["rawS"] > 0, "drop zero A/F/S options"),
                      (lambda w: not w["Aapprox"], "drop approx-A options"),
                      (lambda w: w["rawA"] >= 10, "A>=10 only")):
        S = []
        for q in Q:
            ws = [w for w in q["wrong"] if crit(w)]
            if len(ws) >= 2:
                q2 = dict(q); q2["wrong"] = ws; S.append(q2)
        print(lab, fmt(test(S, ["F", "A"], 11)))
        print("   +S", fmt(test(S, ["F", "A", "S"], 11, nperm=0)))
        print("   +P", fmt(test(S, ["F", "A", "P"], 11, nperm=0)))
        print("   human F,A,S:", human_fit(S, ["F", "A", "S"]))
