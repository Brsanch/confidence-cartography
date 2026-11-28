"""Independent re-analysis of study 6 (reviewer). Run from repo root."""
import json, sys
import numpy as np

R = "rerun/"
G = ["18-29", "30-44", "45-64", "65+"]
items = json.load(open(R + "items6.json"))
X = json.load(open(R + "study6_crosstabs.json"))
SIZES = ["160m", "410m", "1b", "1.4b", "2.8b", "6.9b", "12b"]


def pct(s):
    s = str(s).strip().rstrip("%")
    if s in ("−", "-", "–"):
        return 0.0
    return 0.5 if s.startswith("<") else float(s)


def dm(A, two=True):
    A = A - A.mean(1, keepdims=True)
    return A - A.mean(0, keepdims=True) if two else A


def beta(H, D, two=True):
    h, d = dm(H, two).ravel(), dm(D, two).ravel()
    return h @ d / (h @ h)


def corr(H, D, two=True):
    h, d = dm(H, two).ravel(), dm(D, two).ravel()
    return h @ d / np.sqrt((h @ h) * (d @ d))


def Dmat(size, tpl, its, key="D"):
    rows = json.load(open(f"{R}scores6/pythia_{size}.json"))["rows"]
    m = {(r["id"], r["group"]): r[key] for r in rows if r["template"] == tpl}
    return np.array([[m[(it["id"], g)] for g in G] for it in its])


def Hmat(its):
    return np.array([[it["h"][g] for g in G] for it in its])


def perm_p(H, D, two=True, n=2000, seed=0, stat=beta):
    rng = np.random.default_rng(seed)
    b = stat(H, D, two)
    ps = np.array([stat(np.array([r[rng.permutation(4)] for r in H]), D, two) for _ in range(n)])
    return b, (np.sum(np.abs(ps) >= abs(b)) + 1) / (n + 1)


def boot(H, D, two=True, n=2000, seed=1, stat=beta):
    rng = np.random.default_rng(seed)
    bs = [stat(H[i], D[i], two) for i in (rng.integers(0, len(H), len(H)) for _ in range(n))]
    return np.percentile(bs, [2.5, 97.5])


out = {}
# ---- 1. reproduce
print("== reproduce (2000 perms/boots) ==")
H = Hmat(items)
for s in SIZES:
    D = Dmat(s, "primary", items)
    b, p = perm_p(H, D)
    print(s, "beta2way %.3f p %.3f" % (b, p), "itemFE %.3f" % beta(H, D, False))
D12 = Dmat("12b", "primary", items)
print("12b boot95", boot(H, D12))
ne = [it for it in items if it["key_source"] != "extractor"]
print("12b no-extractor", len(ne), beta(Hmat(ne), Dmat("12b", "primary", ne)))
print("12b secondary", beta(H, Dmat("12b", "secondary", items)))

# ---- 2. recompute h independently
xi = {}
for x in X:
    pk = x["poll"].split(".pdf")[0]
    for k in ["crosstabs_Mandela_Effect", "crosstabs_Civics_Test", "Common_Health_Beliefs", "Columbus_Day", "tabs_OPI_jurassic"]:
        if pk.startswith(k):
            xi[f"{k}:{x['question_number']}"] = x
maxdiff = 0
Nf = np.zeros((len(items), 4)); SE = np.zeros((len(items), 4))
for i, it in enumerate(items):
    x = xi[it["id"]]
    for j, g in enumerate(G):
        f = sum(pct(x["options"][o][g]) for o in it["false_options"])
        t = sum(pct(x["options"][o][g]) for o in it["true_options"])
        h = f / (f + t)
        maxdiff = max(maxdiff, abs(h - it["h"][g]))
        n_eff = x["n_unweighted"][g] * (f + t) / 100.0
        Nf[i, j] = n_eff
        SE[i, j] = np.sqrt(h * (1 - h) / n_eff)
print("max |h recomputed - h| =", maxdiff)
# check false option = most popular concrete wrong option in Total; print list for MC items
print("== false options (MC) ==")
for it in items:
    x = xi[it["id"]]
    if it["poll"] in ("Common_Health_Beliefs", "tabs_OPI_jurassic"):
        continue
    tot = {o: x["options"][o]["Total"] for o in x["options"]}
    print(it["id"], "F=", it["false_options"], "T=", it["true_options"], tot)

# ---- 3a. human gradient reliability
print("== human h noise ==")
Ht = dm(H)
print("median n_eff per cell", np.median(Nf), "median SE (binomial)", np.median(SE))
I = len(items)
shrink = (1 - 1 / 4) * (1 - 1 / I)  # expected fraction of independent noise var surviving two-way demeaning
for deff in (1.0, 1.5, 2.0):
    noise = np.mean((SE ** 2) * deff) * shrink
    tot = Ht.var() * (I * 4) / (I * 4 - I - 3)  # dof-corrected
    tot = np.mean(Ht ** 2) / shrink
    print(f"deff {deff}: total var(h~)={np.mean(Ht**2):.5f}  noise expected={noise:.5f} reliability={1 - noise/np.mean(Ht**2):.2f}")
# item-FE only (keeps common age trend)
Hi = dm(H, False)
print("item-FE var(h) %.5f, of which common age trend %.5f" % (np.mean(Hi ** 2), np.mean(Hi.mean(0) ** 2)))
print("SD of h~ (two-way) %.4f; typical cell SE %.4f" % (Ht.std(), np.sqrt(np.mean(SE ** 2))))
# simulate: chi-square-like test of item x age interaction in h
z = (Ht ** 2 / (SE ** 2 * shrink)).sum()
print("sum h~^2/(SE^2*shrink) = %.1f on ~%d df (deff 1)" % (z, (I - 1) * 3))
for name, pre in [("mandela", "crosstabs_Mandela"), ("civics", "crosstabs_Civics"), ("health", "Common_Health"), ("columbus+jur", ("Columbus", "tabs_OPI"))]:
    idx = [i for i, it in enumerate(items) if it["id"].startswith(pre)]
    Hs = dm(H[idx]); SEs = SE[idx]
    sh = (1 - 1 / 4) * (1 - 1 / len(idx))
    print(f"  {name:12s} n={len(idx)} var(h~)={np.mean(Hs**2):.5f} noise(deff1)={np.mean(SEs**2)*sh:.5f} rel={1-np.mean(SEs**2)*sh/np.mean(Hs**2):.2f}  (deff1.5 rel={1-1.5*np.mean(SEs**2)*sh/np.mean(Hs**2):.2f})")
np.save(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"SE.npy"), SE)

# ---- 3b. D: item-specific era shifts
print("== D item x era interaction ==")
for s in SIZES:
    D = Dmat(s, "primary", items); D2 = Dmat(s, "secondary", items)
    Dt, D2t = dm(D), dm(D2)
    print(f"{s:5s} SD(D~ primary)={Dt.std():.3f} SD(D~ secondary)={D2t.std():.3f} SD(item means)={D.mean(1).std():.2f} "
          f"common era shift={np.round(D.mean(0)-D.mean(),3)}  r(D~prim,D~sec)={np.corrcoef(Dt.ravel(),D2t.ravel())[0,1]:.2f}")
Dt12 = dm(Dmat("12b", "primary", items)); Dt69 = dm(Dmat("6.9b", "primary", items))
print("r(D~ 12b, D~ 6.9b) =", np.corrcoef(Dt12.ravel(), Dt69.ravel())[0, 1])

# ---- 3c. standardized effect
print("== standardized r(h~, D~) ==")
for s in ["6.9b", "12b"]:
    for tpl in ["primary", "secondary"]:
        D = Dmat(s, tpl, items)
        r, p = perm_p(H, D, stat=corr)
        ci = boot(H, D, stat=corr)
        print(f"{s} {tpl}: r={r:.3f} p={p:.3f} 95%CI [{ci[0]:.3f},{ci[1]:.3f}]")
        rif = corr(H, D, False); cif = boot(H, D, False, stat=corr)
        print(f"      item-FE r={rif:.3f} CI [{cif[0]:.3f},{cif[1]:.3f}]")

# ---- 5. subsets
print("== subsets 12b primary ==")
for name, pre in [("mandela", ("crosstabs_Mandela",)), ("civics", ("crosstabs_Civics",)), ("health", ("Common_Health",)), ("other", ("Columbus", "tabs_OPI"))]:
    sub = [it for it in items if it["id"].startswith(pre)]
    Hs, Ds = Hmat(sub), Dmat("12b", "primary", sub)
    b, p = perm_p(Hs, Ds)
    r = corr(Hs, Ds)
    ci = boot(Hs, Ds, stat=corr) if len(sub) > 4 else [np.nan, np.nan]
    bi, pi = perm_p(Hs, Ds, False)
    print(f"{name:8s} n={len(sub)} beta={b:.3f} p={p:.3f} r={r:.3f} CI[{ci[0]:.2f},{ci[1]:.2f}] itemFE beta={bi:.3f} p={pi:.3f}")
# Mandela item detail
for it in items[:0]:
    pass
D = Dmat("12b", "primary", items); Dn = Dmat("12b", "none", items) if False else None
for i, it in enumerate(items):
    if it["id"].startswith("crosstabs_Mandela"):
        print(it["id"], "h", np.round(H[i], 3), "D", np.round(D[i], 2))
