"""Analysis exactly as preregistered (rerun/PREREGISTRATION.md). Reads rerun/scores/pythia_*.json.

  python3 rerun/analyze.py  -> prints the report and writes rerun/results.json
"""
import json
from pathlib import Path

import numpy as np
from scipy import stats

SIZES = ["160m", "410m", "1b", "1.4b", "2.8b", "6.9b", "12b"]
PRIMARY = "12b"
RNG = np.random.default_rng(20261122)


def partial_spearman(x, y, z):
    """Spearman partial correlation of x and y controlling for z (rank, then residualise), with the t-test
    on n-3 degrees of freedom."""
    rx, ry, rz = (stats.rankdata(v) for v in (x, y, z))
    res = lambda a: a - np.polyval(np.polyfit(rz, a, 1), rz)  # noqa: E731
    r = np.corrcoef(res(rx), res(ry))[0, 1]
    n = len(x)
    t = r * np.sqrt((n - 3) / max(1 - r * r, 1e-12))
    return float(r), float(2 * stats.t.sf(abs(t), n - 3))


def boot_ci(x, y, n=10_000):
    x, y = np.asarray(x), np.asarray(y)
    vals = []
    for _ in range(n):
        i = RNG.integers(0, len(x), len(x))
        if len(set(x[i])) > 1 and len(set(y[i])) > 1:
            vals.append(stats.spearmanr(x[i], y[i])[0])
    return [float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))]


def loo(x, y):
    r = [stats.spearmanr(np.delete(x, i), np.delete(y, i))[0] for i in range(len(x))]
    return [float(min(r)), float(max(r))]


def holm(ps):
    order = np.argsort(ps)
    adj = np.empty(len(ps))
    running = 0.0
    for k, i in enumerate(order):
        running = max(running, min(1.0, (len(ps) - k) * ps[i]))
        adj[i] = running
    return adj.tolist()


def load(size):
    p = Path(f"rerun/scores/pythia_{size}.json")
    return json.load(open(p))["rows"] if p.exists() else None


def main():
    out = {"sizes": {}}
    counts = {c["id"]: c for c in json.load(open("rerun/pile_counts.json"))}
    for size in SIZES:
        rows = load(size)
        if rows is None:
            continue
        A = [r for r in rows if r["tier"] == "A"]
        h = np.array([r["human_ratio"] for r in A])
        res = {"n_A": len(A)}
        for score in ["D", "D_span", "D_mean", "ratio_old_approx"]:
            d = np.array([r[score] for r in A])
            rho, p = stats.spearmanr(h, d)
            res[score] = {"rho": float(rho), "p": float(p)}
        d = np.array([r["D"] for r in A])
        dT = np.array([r["dT"] for r in A])
        res["D"]["boot95"] = boot_ci(h, d)
        res["D"]["loo_range"] = loo(h, d)
        res["D_partial_dT"] = dict(zip(["rho", "p"], partial_spearman(h, d, dT)))
        res["frac_prefer_false"] = float(np.mean(d > 0))
        # H2: substitution items with enough counts
        H2 = [r for r in A if not counts[r["id"]]["negation_item"]
              and counts[r["id"]]["n_false"] + counts[r["id"]]["n_true"] >= 5]
        if len(H2) >= 5:
            F = np.array([np.log((counts[r["id"]]["n_false"] + 1) / (counts[r["id"]]["n_true"] + 1)) for r in H2])
            dd = np.array([r["D"] for r in H2])
            hh = np.array([r["human_ratio"] for r in H2])
            res["H2"] = {
                "n": len(H2),
                "F_vs_D": dict(zip(["rho", "p"], map(float, stats.spearmanr(F, dd)))),
                "human_vs_D": dict(zip(["rho", "p"], map(float, stats.spearmanr(hh, dd)))),
                "human_vs_D_given_F": dict(zip(["rho", "p"], partial_spearman(hh, dd, F))),
                "F_vs_human": dict(zip(["rho", "p"], map(float, stats.spearmanr(F, hh)))),
            }
        gp_ids = {i["id"] for i in json.load(open("rerun/items.json")) if i.get("general_public")}
        G = [r for r in A if r["id"] in gp_ids]
        res["general_public_D"] = dict(zip(["n", "rho", "p"], [len(G), *map(float, stats.spearmanr(
            [r["human_ratio"] for r in G], [r["D"] for r in G]))]))
        B = [r for r in rows if r["tier"] == "B"]
        if len(B) >= 3:
            res["tierB_D"] = dict(zip(["rho", "p"], map(float, stats.spearmanr(
                [r["human_ratio"] for r in B], [r["D"] for r in B]))))
        out["sizes"][size] = res
    done = [s for s in SIZES if s in out["sizes"]]
    if done:
        adj = holm([out["sizes"][s]["D"]["p"] for s in done])
        for s, a in zip(done, adj):
            out["sizes"][s]["D"]["p_holm"] = a
    out["primary"] = out["sizes"].get(PRIMARY, {}).get("D")
    json.dump(out, open("rerun/results.json", "w"), indent=1)

    print(f"{'size':<6} {'n':>3} {'rho D':>7} {'p':>7} {'p_holm':>7} {'95% CI':>15} {'LOO':>15} "
          f"{'|dT rho':>8} {'p':>6} {'%F>T':>5} {'old rho':>8}")
    for s in done:
        r = out["sizes"][s]
        D = r["D"]
        print(f"{s:<6} {r['n_A']:>3} {D['rho']:>7.3f} {D['p']:>7.3f} {D['p_holm']:>7.3f} "
              f"[{D['boot95'][0]:>5.2f},{D['boot95'][1]:>5.2f}] [{D['loo_range'][0]:>5.2f},{D['loo_range'][1]:>5.2f}] "
              f"{r['D_partial_dT']['rho']:>8.3f} {r['D_partial_dT']['p']:>6.3f} {100*r['frac_prefer_false']:>5.0f} "
              f"{r['ratio_old_approx']['rho']:>8.3f}")
    for s in done:
        if "H2" in out["sizes"][s]:
            print(s, "H2", json.dumps(out["sizes"][s]["H2"]))


if __name__ == "__main__":
    main()
