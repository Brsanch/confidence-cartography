"""Re-query infini-gram: A with alternative keywords; retest of original A for a subset. Resumable."""
import json, time, urllib.request, sys
from pathlib import Path
API = "https://api.infini-gram.io/"; INDEX = "v4_piletrain_llama"
D = Path(__import__("os").path.dirname(__import__("os").path.abspath(__file__)))
OUT = D / "requery.json"
def query(q, **extra):
    body = json.dumps({"index": INDEX, "query_type": "count", "query": q, **extra}).encode()
    err = None
    for attempt in range(8):
        try:
            req = urllib.request.Request(API, data=body, headers={"Content-Type": "application/json", "User-Agent": "research-script"})
            r = json.load(urllib.request.urlopen(req, timeout=90))
            if r.get("error"): raise RuntimeError(r["error"])
            return int(r["count"]), bool(r.get("approx", False))
        except Exception as e:
            err = e; time.sleep(2 ** attempt)
    raise RuntimeError(f"failed {q!r}: {err}")
C = json.load(open(sys.argv[1]))
ALT = json.load(open(D / "alt_kw.json"))
done = json.load(open(OUT)) if OUT.exists() else {}
jobs = []
for key, c in C.items():
    qid = key.split("::")[0]
    if qid in ALT:
        jobs.append(("alt::" + key, f"{ALT[qid]} AND {c['span']}"))
# retest original A for every option whose A was approx in first 40 approx ones
appr = [k for k, c in C.items() if c["approx"]["A"]][:40]
for key in appr:
    jobs.append(("retest::" + key, f"{C[key]['keyword']} AND {C[key]['span']}"))
for tag, q in jobs:
    if tag in done: continue
    n, a = query(q, max_diff_tokens=50, max_clause_freq=500000)
    done[tag] = {"q": q, "count": n, "approx": a}
    json.dump(done, open(OUT, "w"), indent=1)
    print(tag, n, a, flush=True)
    time.sleep(0.5)
print("done", len(done))
