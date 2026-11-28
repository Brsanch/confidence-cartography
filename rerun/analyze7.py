"""Study 7 analysis exactly as preregistered (PREREGISTRATION_STUDY7.md); reuses study 6's test.

  python3 rerun/analyze7.py  -> prints the report and writes rerun/results7.json
"""
import json
from pathlib import Path

import numpy as np

from analyze import SIZES, holm
from analyze6 import GROUPS, beta, demean, test

PRIMARY = "12b"


def matrices(items_path, scores_dir, size, template, ids=None):
    items = json.load(open(items_path))
    if ids is not None:
        items = [it for it in items if it["id"] in ids]
    rows = json.load(open(f"{scores_dir}/pythia_{size}.json"))["rows"]
    Dm = {(r["id"], r["group"]): r["D"] for r in rows if r["template"] == template}
    H = np.array([[it["h"][g] for g in GROUPS] for it in items])
    D = np.array([[Dm[(it["id"], g)] for g in GROUPS] for it in items])
    return H, D


def corr(H, D):
    h, d = demean(H).ravel(), demean(D).ravel()
    return float(np.corrcoef(h, d)[0, 1])


def main():
    ids = {it["id"] for it in json.load(open("rerun/items7.json"))}
    out = {"sizes": {}}
    for size in SIZES:
        if not Path(f"rerun/scores7/pythia_{size}.json").exists():
            continue
        full = size == PRIMARY
        H, D = matrices("rerun/items7.json", "rerun/scores7", size, "primary")
        res = {"primary": test(H, D, True, 1, True), "r": corr(H, D)}
        H2, D2 = matrices("rerun/items7.json", "rerun/scores7", size, "secondary")
        res["secondary_template"] = test(H2, D2, True, 2, full)
        H6, D6 = matrices("rerun/items6.json", "rerun/scores6", size, "primary", ids)
        res["study6_negation_same_items"] = {"beta": beta(H6, D6), "r": corr(H6, D6)}
        out["sizes"][size] = res
    done = list(out["sizes"])
    for s, a in zip(done, holm([out["sizes"][s]["primary"]["p_perm"] for s in done])):
        out["sizes"][s]["primary"]["p_holm"] = a
    json.dump(out, open("rerun/results7.json", "w"), indent=1)
    print(f"{'size':<6} {'beta':>7} {'p':>7} {'p_holm':>7} {'95% CI':>16} {'r':>6} {'beta tpl2':>9} {'study6 beta':>11}")
    for s in done:
        r = out["sizes"][s]
        p = r["primary"]
        print(f"{s:<6} {p['beta']:>7.3f} {p['p_perm']:>7.4f} {p['p_holm']:>7.4f} [{p['boot95'][0]:>6.2f},{p['boot95'][1]:>6.2f}] "
              f"{r['r']:>6.3f} {r['secondary_template']['beta']:>9.3f} {r['study6_negation_same_items']['beta']:>11.3f}")
    if PRIMARY in out["sizes"]:
        print("12B secondary template:", out["sizes"][PRIMARY]["secondary_template"])


if __name__ == "__main__":
    main()
