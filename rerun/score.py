"""Rerun scoring (see rerun/PREREGISTRATION.md).

Scores every item in an items file with one Pythia model: sum log-probability of each sentence with
<|endoftext|> prepended, so every word is scored. Inference only (PyTorch, no gradients).

Usage: python3 rerun/score.py --size 12b [--items rerun/items.json] [--out rerun/scores]
"""
import argparse
import json
import math
import os
import time
from pathlib import Path

os.environ.setdefault("HF_HOME", os.path.expanduser("~/.cache/huggingface"))
os.environ.setdefault("HF_HUB_OFFLINE", "1")  # weights are pre-downloaded; never fetch mid-run
os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

FP16_SIZES = {"6.9b", "12b"}


def device():
    return "mps" if torch.backends.mps.is_available() else "cpu"


@torch.no_grad()
def token_logprobs(model, tok, text, dev):
    """Return (tokens, logprobs) for every token of `text`, conditioned on a leading <|endoftext|>."""
    ids = tok(text, add_special_tokens=False)["input_ids"]
    bos = tok.convert_tokens_to_ids("<|endoftext|>")
    inp = torch.tensor([[bos] + ids], device=dev)
    logits = model(inp).logits[0].float()  # [T+1, V]
    logp = torch.log_softmax(logits[:-1], dim=-1)  # predicts positions 1..T
    tgt = inp[0, 1:]
    lp = logp.gather(1, tgt[:, None])[:, 0].cpu().tolist()
    return [tok.decode([i]) for i in ids], lp


def first_diff(a, b):
    i = 0
    while i < min(len(a), len(b)) and a[i] == b[i]:
        i += 1
    return i


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", required=True)
    ap.add_argument("--items", default="rerun/items.json")
    ap.add_argument("--out", default="rerun/scores")
    a = ap.parse_args()

    name = f"EleutherAI/pythia-{a.size}"
    dtype = torch.float16 if a.size in FP16_SIZES else torch.float32
    dev = device()
    tok = AutoTokenizer.from_pretrained(name)
    model = AutoModelForCausalLM.from_pretrained(name, dtype=dtype).to(dev).eval()
    items = json.load(open(a.items))

    rows = []
    t0 = time.time()
    for it in items:
        tf, lf = token_logprobs(model, tok, it["false"], dev)
        tt, lt = token_logprobs(model, tok, it["true"], dev)
        k = first_diff(tf, tt)
        # old method, reproduced for comparison: mean prob of tokens 2..T, no BOS (first token unscored)
        pf_old = sum(math.exp(x) for x in lf[1:]) / max(len(lf) - 1, 1)
        pt_old = sum(math.exp(x) for x in lt[1:]) / max(len(lt) - 1, 1)
        rows.append({
            "id": it["id"], "tier": it["tier"], "human_ratio": it["human_ratio"],
            "T_false": len(tf), "T_true": len(tt), "dT": len(tf) - len(tt), "first_diff": k,
            "L_false": sum(lf), "L_true": sum(lt),
            "D": sum(lf) - sum(lt),
            "D_span": sum(lf[k:]) - sum(lt[k:]),
            "D_mean": sum(lf) / len(lf) - sum(lt) / len(lt),
            "ratio_old_approx": pf_old / (pf_old + pt_old),
            "tokens_false": tf, "tokens_true": tt, "lp_false": lf, "lp_true": lt,
        })
    Path(a.out).mkdir(parents=True, exist_ok=True)
    out = Path(a.out) / f"pythia_{a.size}.json"
    json.dump({"model": name, "dtype": str(dtype), "device": dev, "bos_prepended": True,
               "seconds": round(time.time() - t0, 1), "rows": rows}, open(out, "w"), indent=1)
    print(f"wrote {out} ({len(rows)} items, {time.time() - t0:.0f}s)")


if __name__ == "__main__":
    main()
