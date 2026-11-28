import sys, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__))); sys.argv=[sys.argv[0], "1000"]
from rev import *
Q = getQ()
allzero = [q["id"] for q in Q if all(w["rawA"] == 0 for w in q["wrong"])]
print("questions with all A=0:", len(allzero))
inf = [q for q in Q if not all(w["rawA"] == 0 for w in q["wrong"])]
for lab, S in (("all", Q), ("A-informative qs", inf),
               ("<=2 words", [q for q in Q if all(w["nw"] <= 2 for w in q["wrong"])]),
               ("<=1 word", [q for q in Q if all(w["nw"] <= 1 for w in q["wrong"])])):
    print(lab, len(S))
    for cov in ([], ["F"], ["A"], ["F", "A"], ["P"], ["F", "A", "P"]):
        print("   ", cov, fmt(test(S, cov, 3, nb=500, nperm=0)))

def eiv(Q, cov, rel):
    """method-of-moments errors-in-variables correction; rel: dict cov->reliability of pair differences"""
    R = rows(Q, cov); y = R[:, 0]; X = R[:, 1:]
    Sxx = X.T @ X; Sxy = X.T @ y
    names = ["b", "T"] + cov
    E = np.zeros_like(Sxx)
    for c, r in rel.items():
        k = names.index(c); E[k, k] = (1 - r) * Sxx[k, k]
    return dict(zip(names, np.linalg.solve(Sxx - E, Sxy)))

print("== errors-in-variables (full sample, cov F,A)")
for r in (1, .9, .8, .7, .6, .5, .4, .3):
    c = eiv(Q, ["F", "A"], {"A": r}); c2 = eiv(Q, ["F", "A"], {"A": r, "F": 0.9})
    print(f"rel_A={r}: b={c['b']:.3f} A={c['A']:.3f} F={c['F']:.3f} | with rel_F=.9: b={c2['b']:.3f} A={c2['A']:.3f}")
print("== EIV in <=2 word subset")
S2 = [q for q in Q if all(w["nw"] <= 2 for w in q["wrong"])]
for r in (1, .8, .6, .4, .3):
    c = eiv(S2, ["F", "A"], {"A": r}); print(f"rel_A={r}: b={c['b']:.3f} A={c['A']:.3f} F={c['F']:.3f}")
# omitted-variable arithmetic: b_drop = e * delta, delta = coef of dA on dlnpct given dT,dF
R = rows(Q, ["F", "A"])
X = R[:, [1, 2, 3]]
delta = np.linalg.lstsq(X, R[:, 4], rcond=None)[0][0]
print("aux: dA on dlnpct|dT,dF coefficient =", round(delta, 3))
