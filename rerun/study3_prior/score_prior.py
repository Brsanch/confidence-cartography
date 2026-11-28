import json, os, sys
os.environ.setdefault("HF_HOME", os.path.expanduser("~/.cache/huggingface")); os.environ.setdefault("HF_HUB_OFFLINE", "1")
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
size = sys.argv[1]
S = __import__("os").path.dirname(__import__("os").path.abspath(__file__))
name = f"EleutherAI/pythia-{size}"
dt = torch.float16 if size in ("6.9b", "12b") else torch.float32
tok = AutoTokenizer.from_pretrained(name)
m = AutoModelForCausalLM.from_pretrained(name, dtype=dt).to("mps").eval()
bos = tok.convert_tokens_to_ids("<|endoftext|>")

@torch.no_grad()
def lp(prefix, text):
    """sum log p(text | <eot> + prefix); returns (L, T)"""
    pid = tok(prefix, add_special_tokens=False)["input_ids"] if prefix else []
    full = tok(prefix + text, add_special_tokens=False)["input_ids"]
    assert full[:len(pid)] == pid, (prefix, text)
    inp = torch.tensor([[bos] + full], device="mps")
    logp = torch.log_softmax(m(inp).logits[0].float()[:-1], -1)
    tgt = inp[0, 1:]
    l = logp.gather(1, tgt[:, None])[:, 0].cpu().tolist()
    return sum(l[len(pid):]), len(full) - len(pid)

Q = json.load(open(f"{S}/spans.json"))
out = {}
for q in Q:
    opts = [("C", q["correct_span"])] + [(f"W{k}", w["span"]) for k, w in enumerate(q["wrong"])]
    for key, sp in opts:
        r = {}
        r["alone"] = lp("", sp)                      # span alone after <eot>
        r["alone_sp"] = lp("", " " + sp)             # leading-space variant (mid-sentence tokenisation)
        r["answer"] = lp("The answer is", " " + sp + ".")   # neutral frame, span+period scored
        r["answer_full"] = lp("", "The answer is " + sp + ".")
        out[f"{q['id']}::{key}"] = r
json.dump(out, open(f"{S}/prior_{size}.json", "w"), indent=1)
print("done", size, len(out))
