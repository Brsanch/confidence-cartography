"""Study 6 scorer (PREREGISTRATION_STUDY6.md): score each sentence after an era prompt, summing log-probs of the
sentence tokens only. Inference only.

  python3 rerun/score6.py --size 12b [--items rerun/items6.json] [--out rerun/scores6]
"""
import argparse
import json
import os
import time
from pathlib import Path

os.environ.setdefault("HF_HOME", os.path.expanduser("~/.cache/huggingface"))
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

FP16_SIZES = {"6.9b", "12b"}
TEMPLATES = {"primary": "The following was written in {year}.\n", "secondary": "I remember this from {year}: ",
             "none": ""}
GROUP_YEAR_2022 = {"18-29": 2012, "30-44": 2000, "45-64": 1983, "65+": 1965}


@torch.no_grad()
def cond_logprob(model, tok, prefix, text, dev):
    bos = tok.convert_tokens_to_ids("<|endoftext|>")
    p_ids = tok(prefix, add_special_tokens=False)["input_ids"] if prefix else []
    t_ids = tok(text, add_special_tokens=False)["input_ids"]
    inp = torch.tensor([[bos] + p_ids + t_ids], device=dev)
    logp = torch.log_softmax(model(inp).logits[0].float()[:-1], dim=-1)
    tgt = inp[0, 1:]
    lp = logp.gather(1, tgt[:, None])[:, 0].cpu().tolist()
    return sum(lp[len(p_ids):]), len(t_ids)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", required=True)
    ap.add_argument("--items", default="rerun/items6.json")
    ap.add_argument("--out", default="rerun/scores6")
    a = ap.parse_args()
    name = f"EleutherAI/pythia-{a.size}"
    dev = "mps" if torch.backends.mps.is_available() else "cpu"
    tok = AutoTokenizer.from_pretrained(name)
    model = AutoModelForCausalLM.from_pretrained(
        name, dtype=torch.float16 if a.size in FP16_SIZES else torch.float32).to(dev).eval()
    items = json.load(open(a.items))
    rows, t0 = [], time.time()
    for it in items:
        shift = it["poll_year"] - 2022
        for tname, tpl in TEMPLATES.items():
            groups = GROUP_YEAR_2022.items() if tname != "none" else [("none", None)]
            for g, y in groups:
                prefix = tpl.format(year=y + shift) if y is not None else ""
                lf, tf = cond_logprob(model, tok, prefix, it["false"], dev)
                lt, tt = cond_logprob(model, tok, prefix, it["true"], dev)
                rows.append({"id": it["id"], "template": tname, "group": g, "prefix": prefix,
                             "L_false": lf, "L_true": lt, "D": lf - lt, "T_false": tf, "T_true": tt})
    Path(a.out).mkdir(parents=True, exist_ok=True)
    out = Path(a.out) / f"pythia_{a.size}.json"
    json.dump({"model": name, "rows": rows, "seconds": round(time.time() - t0, 1)}, open(out, "w"), indent=1)
    print(f"wrote {out} ({len(rows)} rows, {time.time() - t0:.0f}s)")


if __name__ == "__main__":
    main()
