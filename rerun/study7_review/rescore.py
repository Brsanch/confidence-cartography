import json, sys, os
sys.path.insert(0, "rerun")
os.environ["HF_HOME"]=os.path.expanduser("~/.cache/huggingface"); os.environ["HF_HUB_OFFLINE"]="1"
import numpy as np, torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from score6 import cond_logprob
size=sys.argv[1]; name=f"EleutherAI/pythia-{size}"
tok=AutoTokenizer.from_pretrained(name)
orig={(r["id"],r["template"],r["group"]):r for r in json.load(open(f"rerun/scores7/pythia_{size}.json"))["rows"]}
items={it["id"]:it for it in json.load(open("rerun/items7.json"))}
out={}
for dev,dt in [("mps",torch.float32),("cpu",torch.float32),("cpu",torch.float64)]:
    model=AutoModelForCausalLM.from_pretrained(name,dtype=dt).to(dev).eval()
    diffs=[];rows=[]
    for k,r in orig.items():
        it=items[k[0]]
        lf,_=cond_logprob(model,tok,r["prefix"],it["false"],dev); lt,_=cond_logprob(model,tok,r["prefix"],it["true"],dev)
        diffs.append(abs((lf-lt)-r["D"])); rows.append({"id":k[0],"template":k[1],"group":k[2],"D":lf-lt})
    print(dev,dt,"max|dD| vs scores7",max(diffs),"mean",np.mean(diffs),flush=True)
    json.dump(rows,open(f"/tmp/cc_study7_review/rescore_{size}_{dev}_{str(dt)[-7:]}.json","w"))
    del model
