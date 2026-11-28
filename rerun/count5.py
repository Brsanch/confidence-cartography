"""Study 5 counts (PREREGISTRATION_STUDY5.md): "keyword AND span" co-occurrence for three blind keywords per
question, every study-3 wrong option, in the Pile (infini-gram v4_piletrain_llama). Writes rerun/counts5.json;
resumable.

  python3 rerun/count5.py
"""
import json
import time
from pathlib import Path

from count4 import query, strip_article

OUT = Path("rerun/counts5.json")


def main():
    K = json.load(open("rerun/study5_terms.json"))
    Q = json.load(open("rerun/items3.json"))["questions"]
    done = json.load(open(OUT)) if OUT.exists() else {}
    for q in Q:
        for k, w in enumerate(q["wrong"]):
            span = strip_article(w["span"])
            for kw in K[q["id"]]:
                key = f"{q['id']}::W{k}::{kw}"
                if key in done:
                    continue
                n, approx = query(f"{kw} AND {span}", max_diff_tokens=50, max_clause_freq=500000)
                done[key] = {"keyword": kw, "span": span, "A": n, "approx": approx}
                json.dump(done, open(OUT, "w"), indent=1)
                print(f"{key:<60} {n}", flush=True)
                time.sleep(0.3)
    print("done", len(done))


if __name__ == "__main__":
    main()
