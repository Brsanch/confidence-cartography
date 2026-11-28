"""Study 2 analysis exactly as preregistered (PREREGISTRATION_STUDY2.md). Reads rerun/scores2/pythia_*.json.

  python3 rerun/analyze2.py  -> prints the report and writes rerun/results2.json
"""
import json
from pathlib import Path

import numpy as np
from scipy import stats

from analyze import SIZES, boot_ci, holm, loo, partial_spearman

PRIMARY = "12b"


def sp(x, y):
    r, p = stats.spearmanr(x, y)
    return {"n": len(x), "rho": float(r), "p": float(p)}


def main():
    meta = {i["id"]: i for i in json.load(open("rerun/items2_scored.json"))}
    out = {"sizes": {}}
    for size in SIZES:
        p = Path(f"rerun/scores2/pythia_{size}.json")
        if not p.exists():
            continue
        rows = json.load(open(p))["rows"]
        P = [r for r in rows if r["tier"] == "P"]
        h = np.array([r["human_ratio"] for r in P])
        d = np.array([r["D"] for r in P])
        res = {"primary": sp(h, d)}
        res["primary"]["boot95"] = boot_ci(h, d)
        res["primary"]["loo_range"] = loo(h, d)
        res["partial_dT"] = dict(zip(["rho", "p"], partial_spearman(h, d, np.array([r["dT"] for r in P]))))
        res["D_mean"] = sp(h, [r["D_mean"] for r in P])
        res["frac_prefer_false"] = float(np.mean(d > 0))
        fam = {}
        for f in sorted({meta[r["id"]]["family"] for r in P}):
            S = [r for r in P if meta[r["id"]]["family"] == f]
            if len(S) >= 10:
                fam[f] = sp([r["human_ratio"] for r in S], [r["D"] for r in S])
        res["by_family"] = fam
        for flag in (True, False):
            S = [r for r in P if meta[r["id"]].get("quiz_distractor") is flag]
            if len(S) >= 5:
                res[f"quiz_distractor_{flag}"] = sp([r["human_ratio"] for r in S], [r["D"] for r in S])
        N = [r for r in rows if r["tier"] == "N"]
        res["negation_set"] = sp([r["human_ratio"] for r in N], [r["D"] for r in N])
        out["sizes"][size] = res
    done = list(out["sizes"])
    for s, a in zip(done, holm([out["sizes"][s]["primary"]["p"] for s in done])):
        out["sizes"][s]["primary"]["p_holm"] = a
    if PRIMARY in out["sizes"]:
        pr = out["sizes"][PRIMARY]["primary"]
        lo, hi = pr["boot95"]
        if pr["p"] < 0.05:
            verdict = f"significant: rho = {pr['rho']:.3f}"
        elif hi < 0.30:
            verdict = "no effect as large as rho = 0.3 (95% upper bound below 0.3)"
        else:
            verdict = "inconclusive (interval spans 0 and 0.3)"
        out["verdict"] = verdict
    json.dump(out, open("rerun/results2.json", "w"), indent=1)

    print(f"{'size':<6} {'n':>3} {'rho':>7} {'p':>7} {'p_holm':>7} {'95% CI':>15} {'LOO':>15} {'|dT':>7} "
          f"{'%F>T':>5} {'neg rho':>8} {'neg p':>6}")
    for s in done:
        r = out["sizes"][s]
        pr = r["primary"]
        print(f"{s:<6} {pr['n']:>3} {pr['rho']:>7.3f} {pr['p']:>7.3f} {pr['p_holm']:>7.3f} "
              f"[{pr['boot95'][0]:>5.2f},{pr['boot95'][1]:>5.2f}] [{pr['loo_range'][0]:>5.2f},{pr['loo_range'][1]:>5.2f}] "
              f"{r['partial_dT']['rho']:>7.3f} {100 * r['frac_prefer_false']:>5.0f} "
              f"{r['negation_set']['rho']:>8.3f} {r['negation_set']['p']:>6.3f}")
    for s in done:
        r = out["sizes"][s]
        print(s, "families", {k: (v["n"], round(v["rho"], 2), round(v["p"], 3)) for k, v in r["by_family"].items()},
              "quiz", {k: (r[k]["n"], round(r[k]["rho"], 2)) for k in r if k.startswith("quiz")})
    print("VERDICT (12B):", out.get("verdict"))


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(Path(__file__).parent))
    main()
