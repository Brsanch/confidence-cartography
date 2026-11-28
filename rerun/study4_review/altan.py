import sys, json, copy
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__))); sys.argv = ["x", "1000"]
from rev import *
RQ = json.load(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"requery.json")))
Q = getQ()
# retest
rt = [(k[8:], v) for k, v in RQ.items() if k.startswith("retest::")]
o = np.array([C[k]["A"] for k, _ in rt]); n = np.array([v["count"] for _, v in rt])
print("retest n=%d identical=%d  corr(ln1p)=%.4f  median |dln|=%.3f max|dln|=%.3f" % (
    len(rt), int(np.sum(o == n)), np.corrcoef(np.log1p(o), np.log1p(n))[0, 1],
    np.median(np.abs(np.log1p(o) - np.log1p(n))), np.max(np.abs(np.log1p(o) - np.log1p(n)))))
# alt keyword
alt = {k[5:]: v for k, v in RQ.items() if k.startswith("alt::")}
qids = sorted({k.split("::")[0] for k in alt})
S = [q for q in Q if q["id"] in qids and all(w["key"] in alt for w in q["wrong"])]
for q in S:
    for w in q["wrong"]:
        w["A2"] = float(np.log1p(alt[w["key"]]["count"]))
        w["A2approx"] = alt[w["key"]]["approx"]
print("alt-keyword questions:", len(S), "options", sum(len(q["wrong"]) for q in S),
      "A2 zeros", sum(alt[w["key"]]["count"] == 0 for q in S for w in q["wrong"]))
# reliability of pair differences and option-level within-question demeaned
R = rows(S, ["A", "A2"])
dA, dA2 = R[:, 3], R[:, 4]
cosAA = dA @ dA2 / np.sqrt((dA @ dA) * (dA2 @ dA2))
print("pair-diff reliability (uncentred cos dA,dA2) = %.3f ; centred r = %.3f" % (cosAA, np.corrcoef(dA, dA2)[0, 1]))
# Spearman-ish: within-question rank agreement of A and A2
agree = []
for q in S:
    for a, b in combinations(q["wrong"], 2):
        s1, s2 = np.sign(a["A"] - b["A"]), np.sign(a["A2"] - b["A2"])
        if s1 != 0 and s2 != 0:
            agree.append(s1 == s2)
print("pair order agreement A vs A2: %.2f of %d" % (np.mean(agree), len(agree)))
for q in S[:0]: pass
print("== on subset, original vs alternative keyword")
for cov in (["F", "A"], ["F", "A2"], ["A"], ["A2"], ["F", "A", "A2"], [], ["F"], ["F", "A", "P"], ["F", "A2", "P"]):
    print(cov, fmt(test(S, cov, 1, nperm=0)))
print("human:", human_fit(S, ["F", "A"]), human_fit(S, ["F", "A2"]), human_fit(S, ["A2"]))
# averaged keyword measure
for q in S:
    for w in q["wrong"]:
        w["Am"] = (w["A"] + w["A2"]) / 2
print("mean of two keywords:", fmt(test(S, ["F", "Am"], 1, nperm=0)))
print("human Am:", human_fit(S, ["F", "Am"]))
# largest disagreements
dis = sorted(((abs(w["A"] - w["A2"]), w["key"], C[w["key"]]["A"], alt[w["key"]]["count"], alt[w["key"]]["q"]) for q in S for w in q["wrong"]), reverse=True)[:12]
for d in dis: print("  %.2f %s orig=%d alt=%d  %s" % d)
