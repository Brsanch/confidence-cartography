import json, sys, re
from itertools import combinations
import numpy as np
sys.path.insert(0, "rerun")
import analyze5 as A5
from analyze3 import load
from count4 import strip_article

np.set_printoptions(precision=3, suppress=True)
Q = A5.attach(load("12b"))
items = {q["id"]: q for q in json.load(open("rerun/items3.json"))["questions"]}
c4 = json.load(open("rerun/counts4.json")); c5 = json.load(open("rerun/counts5.json"))
K5 = json.load(open("rerun/study5_terms.json")); K4 = json.load(open("rerun/study4_terms.json"))
rows12 = {r["id"]: r for r in json.load(open("rerun/scores3/pythia_12b.json"))["rows"]}
for q in Q:
    it = items[q["id"]]
    q["short4"] = all(len(strip_article(w["span"]).split()) <= 2 for w in it["wrong"])
    q["Tc"] = rows12[q["id"] + "::C"]["T_false"]
    Ls = [w["L"] for w in q["wrong"]]
    q["sdL"] = np.std(Ls); q["m_mean_raw"] = q["correct_L"] - np.mean(Ls)
    ks = K5[q["id"]]
    tot = [sum(np.log1p(c5[f"{q['id']}::W{k}::{kw}"]["A"]) for k in range(len(q["wrong"]))) for kw in ks]
    best = int(np.argmin(tot))  # rarest keyword by summed co-occurrence (blind to pct and L)
    for k, w in enumerate(q["wrong"]):
        w["Abest"] = w["Ak"][best]
        w["Amax"] = max(w["Ak"])
        for s in range(3):
            w[f"S{s}"] = w["Ak"][s] if s < len(w["Ak"]) else w["Ak"][0]
        w["A1A3"] = (w["A1"] + w["A3"]) / 2
print("short (study5 def) n", sum(q["short"] for q in Q), "short4 def n", sum(q["short4"] for q in Q),
      "same set", all(q["short"] == q["short4"] for q in Q))

def stdz(Q, key, out):
    v = np.array([q[key] for q in Q]); 
    for q in Q: q[out] = (q[key] - v.mean()) / v.std()

def R(Q, extra_q=()):
    out = []
    for q in Q:
        for a, b in combinations(q["wrong"], 2):
            d = {k: a[k] - b[k] for k in ("L", "T", "F", "A1", "A3", "Abest", "Amax", "S0", "A1A3")}
            d["Ak0"], d["Ak1"], d["Ak2"] = [(a["Ak"][s] - b["Ak"][s]) if s < len(a["Ak"]) else 0.0 for s in range(3)]
            d["p"] = np.log(a["pct"]) - np.log(b["pct"]); d["q"] = q
            out.append(d)
    return out

def fit(rows, y, xs, inter=None):
    X = []
    for r in rows:
        x = []
        for v in xs:
            if "*" in v:
                a, m = v.split("*"); x.append(r[a] * r["q"][m])
            else: x.append(r[v])
        X.append(x)
    X = np.array(X); Y = np.array([r[y] for r in rows])
    return np.linalg.lstsq(X, Y, rcond=None)[0]

def boot(Q, y, xs, n=2000, seed=0):
    rng = np.random.default_rng(seed); est = fit(R(Q), y, xs); out = []
    for _ in range(n):
        S = [Q[i] for i in rng.integers(0, len(Q), len(Q))]
        out.append(fit(R(S), y, xs))
    out = np.array(out)
    return est, np.percentile(out, [2.5, 97.5], axis=0)

def show(label, Q, y, xs, n=2000):
    est, ci = boot(Q, y, xs, n)
    print(f"{label:<44}", "  ".join(f"{x}={e:+.2f}[{lo:+.2f},{hi:+.2f}]" for x, e, lo, hi in zip(xs, est, ci[0], ci[1])))

SH = [q for q in Q if q["short"]]; LG = [q for q in Q if not q["short"]]
print("\n== model, 12B: b under different association measures ==")
for nm, S in (("all", Q), ("short", SH)):
    for xs in (["p", "T"], ["p", "T", "F"], ["p", "T", "A1"], ["p", "T", "A3"], ["p", "T", "F", "A1"], ["p", "T", "F", "A3"],
               ["p", "T", "F", "A1", "A3"], ["p", "T", "F", "Ak0", "Ak1", "Ak2"], ["p", "T", "F", "Abest"], ["p", "T", "F", "Amax"],
               ["p", "T", "Abest"], ["p", "T", "F", "A1A3"]):
        show(f"{nm} {'+'.join(xs[2:])}", S, "L", xs, n=1000)

print("\n== correlations of pair differences (all / short) ==")
for nm, S in (("all", Q), ("short", SH)):
    rr = R(S); M = {k: np.array([r[k] for r in rr]) for k in ("F", "A1", "A3", "Abest", "Amax", "p", "L")}
    for a, b in (("A1", "A3"), ("A1", "Abest"), ("A3", "F"), ("A1", "F"), ("Abest", "F"), ("Amax", "F"), ("A3", "p"), ("A1", "p"), ("Abest", "p"), ("F", "p"), ("A1", "L"), ("A3", "L"), ("Abest","L"), ("F","L")):
        print(nm, a, b, round(np.corrcoef(M[a], M[b])[0, 1], 3))

# overlap: same keyword in study 4 and study 5 -> count reproducibility
print("\n== same keyword in study 4 and 5: count agreement ==")
same = []
for q in Q:
    for kw in K5[q["id"]]:
        if kw.lower() == K4[q["id"]].lower():
            for k in range(len(q["wrong"])):
                a4 = c4[f"{q['id']}::W{k}"]["A"]; a5 = c5[f"{q['id']}::W{k}::{kw}"]["A"]
                same.append((q["id"], kw, a4, a5, c4[f"{q['id']}::W{k}"]["approx"]["A"], c5[f"{q['id']}::W{k}::{kw}"]["approx"]))
print("questions whose K4 keyword is in K5:", len({s[0] for s in same}), "of", len(Q))
x = np.log1p([s[2] for s in same]); z = np.log1p([s[3] for s in same])
print("n options", len(same), "r(log)", round(np.corrcoef(x, z)[0, 1], 3), "exact equal", sum(s[2] == s[3] for s in same))
for s in same:
    if s[2] != s[3]: print("  differs", s)
print("short questions where K4 keyword in K5:", len({s[0] for s in same if next(q for q in Q if q['id']==s[0])['short']}), "of", len(SH))

print("\n== reliability: sensitivity to keyword slot order ==")
rng = np.random.default_rng(0); vals = []
for t in range(500):
    diffs = [[], [], []]
    for q in Q:
        if len(q["wrong"][0]["Ak"]) != 3: continue
        perm = rng.permutation(3) if t else np.arange(3)
        for a, b in combinations(q["wrong"], 2):
            for s in range(3): diffs[s].append(a["Ak"][perm[s]] - b["Ak"][perm[s]])
    C = np.corrcoef(np.array(diffs)); vals.append(np.mean([C[0, 1], C[0, 2], C[1, 2]]))
print("reported order r", round(vals[0], 3), "random slot orders: mean", round(np.mean(vals[1:]), 3), "range", round(min(vals[1:]), 3), round(max(vals[1:]), 3))
# within-question-centered (pooled) and per-pair-of-keyword partial on F
diffs = [[], [], []]; dF = []
for q in Q:
    if len(q["wrong"][0]["Ak"]) != 3: continue
    for a, b in combinations(q["wrong"], 2):
        for s in range(3): diffs[s].append(a["Ak"][s] - b["Ak"][s])
        dF.append(a["F"] - b["F"])
D = np.array(diffs); dF = np.array(dF)
res = np.array([d - np.polyfit(dF, d, 1)[0] * dF - np.polyfit(dF, d, 1)[1] for d in D])
C = np.corrcoef(res); r = np.mean([C[0, 1], C[0, 2], C[1, 2]])
print("reliability after partialling dF: mean r", round(r, 3), "SB", round(3 * r / (1 + 2 * r), 3))
print("corr of each slot with dF:", [round(np.corrcoef(d, dF)[0, 1], 3) for d in D])

print("\n== human side: dlnpct ==")
for nm, S in (("all", Q), ("short", SH), ("long", LG)):
    for xs in (["F"], ["A3"], ["A1"], ["Abest"], ["F", "A3"], ["F", "A1"], ["F", "Abest"], ["F", "A3", "A1"], ["T", "F", "A3"]):
        show(f"people {nm} {'+'.join(xs)}", S, "p", xs, n=1000)

print("\n== H5b/H5c variants ==")
stdz(Q, "m_mean_raw", "m2"); stdz(Q, "sdL", "sd"); stdz(Q, "Tc", "tc")
mm = np.array([q["m"] for q in Q]); hh = np.array([q["h"] for q in Q])
print("corr(m,h)", round(np.corrcoef(mm, hh)[0, 1], 3), "corr(m, sdL)", round(np.corrcoef(mm, [q['sd'] for q in Q])[0, 1], 3),
      "corr(m2, sdL)", round(np.corrcoef([q['m2'] for q in Q], [q['sd'] for q in Q])[0, 1], 3), "corr(m,Tc)", round(np.corrcoef(mm,[q['tc'] for q in Q])[0,1],3))
show("H5b prereg", Q, "L", ["p", "p*m", "T", "F", "A3", "A3*m"])
show("H5b m=L(c)-mean L(w)", Q, "L", ["p", "p*m2", "T", "F", "A3", "A3*m2"])
show("H5b prereg + p*sdL control", Q, "L", ["p", "p*m", "p*sd", "T", "F", "A3", "A3*m", "A3*sd"])
show("H5b p*sdL only", Q, "L", ["p", "p*sd", "T", "F", "A3", "A3*sd"])
show("H5b human memory h instead of m", Q, "L", ["p", "p*h", "T", "F", "A3", "A3*h"])
show("H5b + F*m, T*m", Q, "L", ["p", "p*m", "T", "T*m", "F", "F*m", "A3", "A3*m"])
show("H5b only b_m", Q, "L", ["p", "p*m", "T", "F", "A3"])
show("H5c prereg", Q, "p", ["F", "A3", "A3*h"])
show("H5c + F*h", Q, "p", ["F", "F*h", "A3", "A3*h"])
show("H5c A1", Q, "p", ["F", "A1", "A1*h"])
show("H5c short", SH, "p", ["F", "A3", "A3*h"])
show("H5c model memory m", Q, "p", ["F", "A3", "A3*m"])
