"""Build the H2 count phrases (PREREGISTRATION.md, H2) and count them in the Pile via infini-gram.

Phrase rule: split both sentences into words; the distinguishing phrase of each version is the shortest
contiguous word span covering every word that differs from the other version, plus one word of shared
context on each side where it exists. Punctuation attached to a word stays attached, except that quote
marks are stripped from phrase edges.

  python3 rerun/phrases.py build  [--items rerun/items_draft.json]   -> rerun/phrases.json
  python3 rerun/phrases.py count                                     -> rerun/pile_counts.json
"""
import argparse
import difflib
import json
import sys
import time
import urllib.request

API = "https://api.infini-gram.io/"
INDEX = "v4_piletrain_llama"


def span(words, other):
    """Differing region of `words` (from the first to the last non-equal opcode, so an insertion on the
    other side still anchors here), widened by one shared word on each side."""
    ops = [op for op in difflib.SequenceMatcher(a=words, b=other, autojunk=False).get_opcodes()
           if op[0] != "equal"]
    start, end = ops[0][1], ops[-1][2]  # half-open [start, end) in `words`; may be empty
    lo, hi = max(start - 1, 0), min(end + 1, len(words))
    return " ".join(words[lo:hi]).strip('"\'“”')


def build(items_path):
    out = []
    for it in json.load(open(items_path)):
        f, t = it["false"].split(), it["true"].split()
        out.append({"id": it["id"], "phrase_false": span(f, t), "phrase_true": span(t, f)})
    json.dump(out, open("rerun/phrases.json", "w"), indent=1)
    for p in out:
        print(f'{p["id"]:<24} F: {p["phrase_false"]!r}\n{"":<24} T: {p["phrase_true"]!r}')


def query(q):
    body = json.dumps({"index": INDEX, "query_type": "count", "query": q}).encode()
    for attempt in range(5):
        try:
            req = urllib.request.Request(API, data=body, headers={"Content-Type": "application/json",
                                                                  "User-Agent": "research-script"})
            r = json.load(urllib.request.urlopen(req, timeout=60))
            if "count" in r:
                return r["count"], r.get("approx", False)
            raise RuntimeError(r)
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(2 ** attempt)
    raise RuntimeError(f"infini-gram failed for {q!r}: {err}")


def count():
    out = []
    for p in json.load(open("rerun/phrases.json")):
        nf, af = query(p["phrase_false"])
        nt, at = query(p["phrase_true"])
        out.append({**p, "n_false": nf, "n_true": nt, "approx": af or at, "index": INDEX})
        print(f'{p["id"]:<24} {nf:>9} {nt:>9}', flush=True)
        time.sleep(0.3)
    json.dump(out, open("rerun/pile_counts.json", "w"), indent=1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["build", "count"])
    ap.add_argument("--items", default="rerun/items_draft.json")
    a = ap.parse_args()
    build(a.items) if a.cmd == "build" else count()
