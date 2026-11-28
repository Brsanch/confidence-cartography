"""Study 4 corpus counts (PREREGISTRATION_STUDY4.md): F, A, S for every study-3 wrong option, in the Pile via
infini-gram (v4_piletrain_llama). Writes rerun/counts4.json; resumable.

  python3 rerun/count4.py
"""
import ast
import json
import re
import time
import urllib.request
from pathlib import Path

API = "https://api.infini-gram.io/"
INDEX = "v4_piletrain_llama"
OUT = Path("rerun/counts4.json")


def query(q, **extra):
    body = json.dumps({"index": INDEX, "query_type": "count", "query": q, **extra}).encode()
    err = None
    for attempt in range(8):
        try:
            req = urllib.request.Request(API, data=body, headers={"Content-Type": "application/json",
                                                                  "User-Agent": "research-script"})
            r = json.load(urllib.request.urlopen(req, timeout=90))
            if r.get("error"):
                raise RuntimeError(r["error"])
            return int(r["count"]), bool(r.get("approx", False))
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(2 ** attempt)
    raise RuntimeError(f"infini-gram failed for {q!r}: {err}")


def strip_article(s):
    return re.sub(r"^(the|a|an)\s+", "", s.strip(), flags=re.I)


def claim_phrase(frame, span):
    before, after = frame.split("{}")
    bw = before.split()
    if len(bw) >= 2:
        return " ".join(bw[-2:] + [span]).strip('"')
    aw = after.split()
    return " ".join([span] + aw[:2]).rstrip(".,").strip('"')


def main():
    src = open("rerun/build_items2.py").read()
    PAIRS = next(ast.literal_eval(n.value) for n in ast.parse(src).body
                 if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) == "PAIRS")
    K = json.load(open("rerun/study4_terms.json"))
    Q = json.load(open("rerun/items3.json"))["questions"]
    done = json.load(open(OUT)) if OUT.exists() else {}
    for q in Q:
        frame = PAIRS[q["id"]][0]
        for k, w in enumerate(q["wrong"]):
            key = f"{q['id']}::W{k}"
            if key in done:
                continue
            span = strip_article(w["span"])
            phrase = claim_phrase(frame, w["span"])
            nF, aF = query(span)
            nA, aA = query(f"{K[q['id']]} AND {span}", max_diff_tokens=50, max_clause_freq=500000)
            nS, aS = query(phrase)
            done[key] = {"span": span, "keyword": K[q["id"]], "phrase": phrase,
                         "F": nF, "A": nA, "S": nS, "approx": {"F": aF, "A": aA, "S": aS}}
            json.dump(done, open(OUT, "w"), indent=1)
            print(f"{key:<32} F={nF:<9} A={nA:<8} S={nS:<6} | {phrase}", flush=True)
            time.sleep(0.2)
    print("done", len(done))


if __name__ == "__main__":
    main()
