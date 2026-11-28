import json, os
os.environ["HF_HOME"]=os.path.expanduser("~/.cache/huggingface"); os.environ["HF_HUB_OFFLINE"]="1"
from sentence_transformers import SentenceTransformer
S=__import__("os").path.dirname(__import__("os").path.abspath(__file__))
m=SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device="cpu")
Q=json.load(open(f"{S}/spans.json")); out={}
for q in Q:
    c=q["correct_span"]; ws=[w["span"] for w in q["wrong"]]
    cs=q["frame"].format(c); wss=[q["frame"].format(w) for w in ws]
    E=m.encode([c]+ws, normalize_embeddings=True); F=m.encode([cs]+wss, normalize_embeddings=True)
    for k in range(len(ws)):
        out[f"{q['id']}::W{k}"]={"sim_span":float(E[0]@E[k+1]),"sim_sent":float(F[0]@F[k+1])}
json.dump(out,open(f"{S}/sim.json","w"),indent=1); print(len(out))
