import json, sys
from itertools import combinations
import numpy as np
from scipy import stats
R=__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), ".."); S=__import__("os").path.dirname(__import__("os").path.abspath(__file__))
NP=NB=int(sys.argv[2]) if len(sys.argv)>2 else 10000
size=sys.argv[1] if len(sys.argv)>1 else "12b"
rows={r["id"]:r for r in json.load(open(f"{R}/scores3/pythia_{size}.json"))["rows"]}
pri=json.load(open(f"{S}/prior_{size}.json")); sim=json.load(open(f"{S}/sim.json"))
I=json.load(open(f"{R}/items3.json"))["questions"]
Q=[]
for q in I:
    ws=[]
    for k,w in enumerate(q["wrong"]):
        key=f"{q['id']}::W{k}"; r=rows[key]; p=pri[key]
        ws.append(dict(span=w["span"],pct=w["pct"],L=r["L_false"],T=r["T_false"],
                       Pa=p["alone"][0],Pas=p["alone_sp"][0],Pans=p["answer"][0],Ta=p["alone_sp"][1],
                       sim=sim[key]["sim_span"],simS=sim[key]["sim_sent"]))
    Q.append(dict(id=q["id"],family=q["family"],quiz=q["quiz_distractor"],wrong=ws,
                  CL=rows[f"{q['id']}::C"]["L_false"]))

def pairs(Q, covs, y="L", rng=None, minpct=None):
    out=[]
    for qi,q in enumerate(Q):
        pc=[w["pct"] for w in q["wrong"]]
        if rng is not None: pc=list(rng.permutation(pc))
        for i,j in combinations(range(len(q["wrong"])),2):
            a,b=q["wrong"][i],q["wrong"][j]
            if minpct and min(a["pct"],b["pct"])<=minpct: continue
            yv=(a["L"]-b["L"]) if y=="L" else (a[y[0]]-b[y[0]])-y[1]*(a[y[2]]-b[y[2]]) if isinstance(y,tuple) else a[y]-b[y]
            out.append([qi,yv,np.log(pc[i])-np.log(pc[j])]+[a[c]-b[c] for c in covs])
    return np.array(out)

def fit(P):
    co,*_=np.linalg.lstsq(P[:,2:],P[:,1],rcond=None); return co

def full(Q, covs=("T",), y="L", minpct=None, nperm=NP, nboot=NB, seed=20261122):
    rng=np.random.default_rng(seed)
    P=pairs(Q,covs,y,minpct=minpct); co=fit(P)
    res=dict(nq=len(set(P[:,0].astype(int))),npairs=len(P),b=co[0],cov=dict(zip(covs,co[1:])))
    if nperm:
        perm=np.array([fit(pairs(Q,covs,y,rng,minpct))[0] for _ in range(nperm)])
        res["p"]=(np.sum(np.abs(perm)>=abs(co[0]))+1)/(nperm+1)
    if nboot:
        bs=[]
        for _ in range(nboot):
            idx=rng.integers(0,len(Q),len(Q)); Pb=pairs([Q[i] for i in idx],covs,y,minpct=minpct)
            if len(Pb)>len(covs)+1: bs.append(fit(Pb)[0])
        res["ci"]=(np.percentile(bs,2.5),np.percentile(bs,97.5))
    return res

def show(name,r):
    s=f"{name:<52} nq={r['nq']:>3} pairs={r['npairs']:>3} b={r['b']:+.3f}"
    if "p" in r: s+=f" p={r['p']:.4f}"
    if "ci" in r: s+=f" CI=[{r['ci'][0]:+.2f},{r['ci'][1]:+.2f}]"
    s+=" "+" ".join(f"{k}={v:+.3f}" for k,v in r["cov"].items())
    print(s, flush=True)

print("=== size", size)
show("baseline (prereg): dL ~ dp + dT", full(Q))
show("+ prior alone (span after <eot>)", full(Q,("T","Pa")))
show("+ prior alone, leading space", full(Q,("T","Pas")))
show("+ prior 'The answer is {span}.'", full(Q,("T","Pans")))
show("PMI outcome dL - dPans ~ dp + dT", full(Q,("T",),y=("L",1,"Pans")))
show("PMI outcome dL - dPas ~ dp + dT", full(Q,("T",),y=("L",1,"Pas")))
show("prior-only outcome dPans ~ dp + dT", full(Q,("T",),y="Pans"))
show("prior-only outcome dPas ~ dp + dT", full(Q,("T",),y="Pas"))
show("+ sim(span, correct span) [MiniLM]", full(Q,("T","sim")))
show("+ sim sentence [MiniLM]", full(Q,("T","simS")))
show("+ prior(answer) + sim span", full(Q,("T","Pans","sim")))
show("sim-only outcome dsim ~ dp + dT", full(Q,("T",),y="sim"))
show("PMI(answer) outcome + sim", full(Q,("T","sim"),y=("L",1,"Pans")))
