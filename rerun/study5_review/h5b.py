import json, sys
from itertools import combinations
import numpy as np
sys.path.insert(0, "rerun")
import analyze5 as A5
from analyze3 import load
exec(open("explore.py").read().split("SH = [q")[0].split("Q = A5.attach")[0])  # imports only
Q = A5.attach(load("12b")); Q69 = {q["id"]: q for q in A5.attach(load("6.9b"))}; Q14 = {q["id"]: q for q in A5.attach(load("1.4b"))}
rows12 = {r["id"]: r for r in json.load(open("rerun/scores3/pythia_12b.json"))["rows"]}
def z(v): v = np.array(v, float); return (v - v.mean()) / v.std()
mraw = [q["m_raw"] for q in Q]
m2 = [q["correct_L"] - np.mean([w["L"] for w in q["wrong"]]) for q in Q]
sd = [np.std([w["L"] for w in q["wrong"]]) for q in Q]
# length-adjusted: per-token
mtok = []
for q in Q:
    Tc = rows12[q["id"] + "::C"]["T_false"]
    mtok.append(q["correct_L"] / Tc - max(w["L"] / w["T"] for w in q["wrong"]))
m69 = [Q69[q["id"]]["m_raw"] for q in Q]; m14 = [Q14[q["id"]]["m_raw"] for q in Q]
rank = [float(q["correct_L"] > max(w["L"] for w in q["wrong"])) for q in Q]
for nm, v in (("m_pre", mraw), ("m_mean", m2), ("m_pertoken", mtok), ("m_6.9b", m69), ("m_1.4b", m14), ("correct_top", rank), ("h", [q["correct_pct"] for q in Q])):
    for q, x in zip(Q, z(v)): q["mm"] = x
    print(f"{nm:<12} corr w/ m_pre {np.corrcoef(z(v), z(mraw))[0,1]:+.2f}  w/ sdL {np.corrcoef(z(v), sd)[0,1]:+.2f}", end="  ")
    def R(S):
        X, Y = [], []
        for q in S:
            for a, b in combinations(q["wrong"], 2):
                dp = np.log(a["pct"]) - np.log(b["pct"]); dA = a["A3"] - b["A3"]
                X.append([dp, dp * q["mm"], a["T"] - b["T"], a["F"] - b["F"], dA, dA * q["mm"]]); Y.append(a["L"] - b["L"])
        return np.linalg.lstsq(np.array(X), np.array(Y), rcond=None)[0]
    est = R(Q); rng = np.random.default_rng(5)
    bs = np.array([R([Q[i] for i in rng.integers(0, 75, 75)]) for _ in range(2000)])
    lo, hi = np.percentile(bs, [2.5, 97.5], axis=0)
    print(f"b_m {est[1]:+.2f} [{lo[1]:+.2f},{hi[1]:+.2f}]  e_m {est[5]:+.2f} [{lo[5]:+.2f},{hi[5]:+.2f}]  SE(b_m)~{bs[:,1].std():.2f} SE(e_m)~{bs[:,5].std():.2f}")
# terciles of prereg m: b within tercile (T,F,A3 controls)
for q, x in zip(Q, z(mraw)): q["mm"] = x
order = np.argsort(mraw)
for t, idx in enumerate(np.array_split(order, 3)):
    S = [Q[i] for i in idx]
    X, Y = [], []
    for q in S:
        for a, b in combinations(q["wrong"], 2):
            X.append([np.log(a["pct"]) - np.log(b["pct"]), a["T"] - b["T"], a["F"] - b["F"], a["A3"] - b["A3"]]); Y.append(a["L"] - b["L"])
    c = np.linalg.lstsq(np.array(X), np.array(Y), rcond=None)[0]
    print("m tercile", t, "n", len(S), "b %.2f e_A3 %.2f" % (c[0], c[3]), "mean sdL %.2f" % np.mean([sd[i] for i in idx]))
