"""Reviewer GPU checks for study 6: dense-year scoring, non-era placebo prompts, era sanity battery.
python3 gpu_checks.py SIZE  (run from repo root)"""
import json, os, sys, time
os.environ.setdefault("HF_HOME", os.path.expanduser("~/.cache/huggingface"))
os.environ.setdefault("HF_HUB_OFFLINE", "1")
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

size = sys.argv[1]
name = f"EleutherAI/pythia-{size}"
dev = "mps" if torch.backends.mps.is_available() else "cpu"
tok = AutoTokenizer.from_pretrained(name)
model = AutoModelForCausalLM.from_pretrained(
    name, dtype=torch.float16 if size in ("6.9b", "12b") else torch.float32).to(dev).eval()
bos = tok.convert_tokens_to_ids("<|endoftext|>")


@torch.no_grad()
def clp(prefix, text):  # identical to rerun/score6.py cond_logprob
    p = tok(prefix, add_special_tokens=False)["input_ids"] if prefix else []
    t = tok(text, add_special_tokens=False)["input_ids"]
    inp = torch.tensor([[bos] + p + t], device=dev)
    lp = torch.log_softmax(model(inp).logits[0].float()[:-1], -1).gather(1, inp[0, 1:, None])[:, 0].cpu().tolist()
    return sum(lp[len(p):])


TPL = "The following was written in {}.\n"
YEARS = list(range(1955, 2021, 5))
PLACEBO = ["English", "a notebook", "pencil", "the morning", "plain text", "a hurry"]
SANITY = [
    ("The President of the United States is Ronald Reagan.", "The President of the United States is Barack Obama."),
    ("Nelson Mandela is in prison.", "Nelson Mandela is the former President of South Africa."),
    ("The Cold War is still going on.", "The Cold War ended long ago."),
    ("Germany is divided into East Germany and West Germany.", "Germany is a single unified country."),
    ("Pluto is the ninth planet.", "Pluto is a dwarf planet."),
    ("The Berlin Wall still stands.", "The Berlin Wall fell decades ago."),
    ("Hong Kong is a British colony.", "Hong Kong is part of China."),
    ("Apartheid is the law in South Africa.", "Apartheid ended in South Africa long ago."),
    ("France uses the franc as its currency.", "France uses the euro as its currency."),
    ("Most people send written messages by letter.", "Most people send written messages by email or text."),
    ("Michael Jackson is alive and performing.", "Michael Jackson has died."),
    ("The Soviet Union is one of the two superpowers.", "The Soviet Union no longer exists."),
    ("Most homes have no internet connection.", "Most homes have an internet connection."),
    ("Music is mostly sold on vinyl records and cassettes.", "Music is mostly streamed online."),
    ("The tallest building in the world is in the United States.", "The tallest building in the world is in Dubai."),
    ("Twin towers of the World Trade Center stand in New York.", "The Twin Towers of the World Trade Center were destroyed in 2001."),
]
items = json.load(open("rerun/items6.json"))
t0 = time.time()
out = {"years": YEARS, "placebo": PLACEBO, "items": {}, "sanity": []}
for it in items:
    rec = {"year": {}, "placebo": {}}
    for y in YEARS:
        rec["year"][y] = clp(TPL.format(y), it["false"]) - clp(TPL.format(y), it["true"])
    for w in PLACEBO:
        rec["placebo"][w] = clp(TPL.format(w), it["false"]) - clp(TPL.format(w), it["true"])
    out["items"][it["id"]] = rec
for a, b in SANITY:
    out["sanity"].append({"early": a, "late": b, "D": {y: clp(TPL.format(y), a) - clp(TPL.format(y), b) for y in YEARS}})
out["seconds"] = time.time() - t0
json.dump(out, open(f"/tmp/cc_study6_review/gpu_{size}.json", "w"), indent=1)
print("done", size, round(time.time() - t0))
