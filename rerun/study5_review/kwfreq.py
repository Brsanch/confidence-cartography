import json, sys, time
sys.path.insert(0, "rerun")
from count4 import query
K5 = json.load(open("rerun/study5_terms.json")); K4 = json.load(open("rerun/study4_terms.json"))
kws = sorted({k for v in K5.values() for k in v} | set(K4.values()))
out = json.load(open("kwfreq.json")) if __import__("os").path.exists("kwfreq.json") else {}
for kw in kws:
    if kw in out: continue
    out[kw] = query(kw)
    json.dump(out, open("kwfreq.json", "w"))
    time.sleep(0.4)
print(len(out))
