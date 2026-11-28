import json, sys
sys.path.insert(0, "rerun")
import numpy as np
from analyze import SIZES
from analyze6 import GROUPS, beta, demean, test
import analyze7 as a7
from transformers import AutoTokenizer
items7=json.load(open("rerun/items7.json")); items6={it["id"]:it for it in json.load(open("rerun/items6.json"))}
tr=json.load(open("rerun/study7_true.json"))
print("n7",len(items7),"n_true",len(tr))
bad=[it["id"] for it in items7 if it["true"]!=tr[it["id"]] or it["false"]!=items6[it["id"]]["false"] or it["h"]!=items6[it["id"]]["h"]]
print("mismatch",bad)
print("dropped from 6 health:",[k for k,v in items6.items() if v["poll"]=="Common_Health_Beliefs" and k not in tr])
tok=AutoTokenizer.from_pretrained("EleutherAI/pythia-12b")
for s in SIZES:
    rows=json.load(open(f"rerun/scores7/pythia_{s}.json"))["rows"]
    prefixes=sorted({r["prefix"] for r in rows})
    tokbad=sum(1 for r in rows if r["T_true"]!=len(tok(tr[r["id"]],add_special_tokens=False)["input_ids"]))
    tokbad6=sum(1 for r in rows if r["T_true"]==len(tok(items6[r["id"]]["true"],add_special_tokens=False)["input_ids"]))
    ids={r["id"] for r in rows}
    print(s,len(rows),len(ids),"tokmismatch",tokbad,"match-old-true",tokbad6, prefixes if s=="12b" else "")
