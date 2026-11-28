"""Study 6 analysis exactly as preregistered (PREREGISTRATION_STUDY6.md).

Reads rerun/items6.json (with per-group human h) and rerun/scores6/pythia_*.json.
  python3 rerun/analyze6.py  -> prints the report and writes rerun/results6.json
"""
import json
from pathlib import Path

import numpy as np

from analyze import SIZES, holm

PRIMARY = "12b"
GROUPS = ["18-29", "30-44", "45-64", "65+"]
N = 10_000


def matrices(size, template, no_extractor=False):
    items = json.load(open("rerun/items6.json"))
    if no_extractor:
        items = [it for it in items if it["key_source"] != "extractor"]
    rows = json.load(open(f"rerun/scores6/pythia_{size}.json"))["rows"]
    Dmap = {(r["id"], r["group"]): r["D"] for r in rows if r["template"] == template}
    H = np.array([[it["h"][g] for g in GROUPS] for it in items])
    D = np.array([[Dmap[(it["id"], g)] for g in GROUPS] for it in items])
    return H, D, [it["id"] for it in items]


def demean(X, two_way=True):
    X = X - X.mean(axis=1, keepdims=True)
    if two_way:
        X = X - X.mean(axis=0, keepdims=True)
    return X


def beta(H, D, two_way=True):
    h, d = demean(H, two_way).ravel(), demean(D, two_way).ravel()
    return float(h @ d / (h @ h))


def test(H, D, two_way=True, seed=0, full=True):
    b = beta(H, D, two_way)
    res = {"beta": b, "n_items": len(H)}
    if not full:
        return res
    rng = np.random.default_rng(seed)
    perm = []
    for _ in range(N):
        Hp = np.array([row[rng.permutation(4)] for row in H])
        perm.append(beta(Hp, D, two_way))
    perm = np.array(perm)
    res["p_perm"] = float((np.sum(np.abs(perm) >= abs(b)) + 1) / (N + 1))
    boots = []
    for _ in range(N):
        idx = rng.integers(0, len(H), len(H))
        boots.append(beta(H[idx], D[idx], two_way))
    res["boot95"] = [float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))]
    return res


def descriptives(H, D):
    years = np.array([2012, 2000, 1983, 1965], float)  # era order matching GROUPS
    sh = [np.polyfit(years, h, 1)[0] for h in H]
    sd = [np.polyfit(years, d, 1)[0] for d in D]
    return {"share_same_sign": float(np.mean(np.sign(sh) == np.sign(sd))),
            "corr_slopes": float(np.corrcoef(sh, sd)[0, 1]), "mean_h_by_group": H.mean(0).tolist(),
            "mean_D_by_group": D.mean(0).tolist()}


def main():
    out = {"sizes": {}}
    for size in SIZES:
        if not Path(f"rerun/scores6/pythia_{size}.json").exists():
            continue
        H, D, _ = matrices(size, "primary")
        full = size == PRIMARY
        res = {"primary_twoway": test(H, D, True, 1, True), "item_fe": test(H, D, False, 2, full)}
        H2, D2, _ = matrices(size, "secondary")
        res["secondary_template_twoway"] = test(H2, D2, True, 3, full)
        res["descriptives"] = descriptives(H, D)
        H3, D3, _ = matrices(size, "primary", no_extractor=True)
        res["no_extractor_twoway"] = test(H3, D3, True, 4, full)
        out["sizes"][size] = res
    done = list(out["sizes"])
    for s, a in zip(done, holm([out["sizes"][s]["primary_twoway"]["p_perm"] for s in done])):
        out["sizes"][s]["primary_twoway"]["p_holm"] = a
    json.dump(out, open("rerun/results6.json", "w"), indent=1)
    print(f"{'size':<6} {'beta 2way':>9} {'p':>7} {'p_holm':>7} {'95% CI':>16} {'beta item':>9} {'beta tpl2':>9} "
          f"{'same sign':>9} {'r slopes':>8}")
    for s in done:
        r = out["sizes"][s]
        p = r["primary_twoway"]
        print(f"{s:<6} {p['beta']:>9.3f} {p['p_perm']:>7.4f} {p['p_holm']:>7.4f} "
              f"[{p['boot95'][0]:>6.2f},{p['boot95'][1]:>6.2f}] {r['item_fe']['beta']:>9.3f} "
              f"{r['secondary_template_twoway']['beta']:>9.3f} {100 * r['descriptives']['share_same_sign']:>8.0f}% "
              f"{r['descriptives']['corr_slopes']:>8.2f}")
    r = out["sizes"].get(PRIMARY)
    if r:
        print("12B item-FE:", r["item_fe"], "| template 2:", r["secondary_template_twoway"])
        print("12B without extractor keys:", r["no_extractor_twoway"])
        print("12B mean h by group:", [round(x, 3) for x in r["descriptives"]["mean_h_by_group"]],
              "mean D by group:", [round(x, 3) for x in r["descriptives"]["mean_D_by_group"]])


if __name__ == "__main__":
    main()
