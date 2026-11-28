import sys; sys.argv=[sys.argv[0], sys.argv[1], "0"]
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"review.py")).read().split('print("=== size"')[0])
import json, numpy as np
URL={q["id"]:q["url"] for q in I}
for q in Q: q["url"]=URL[q["id"]]
NP=NB=10000
def F(Qs,covs=("T",),y="L",minpct=None,**k): return full(Qs,covs,y,minpct,nperm=NP,nboot=NB,**k)
print("=== robustness, size", size)
for covs,lab in [(("T",),"base"),(("T","Pans"),"+prior(answer)")]:
    show(f"[{lab}] all", F(Q,covs))
    for fam in sorted({q["family"] for q in Q}):
        show(f"[{lab}] drop family {fam}", F([q for q in Q if q["family"]!=fam],covs))
        show(f"[{lab}] only family {fam}", F([q for q in Q if q["family"]==fam],covs))
    show(f"[{lab}] drop Pew religion (21 q)", F([q for q in Q if "Religious-Knowledge" not in q["url"]],covs))
    show(f"[{lab}] only Pew religion", F([q for q in Q if "Religious-Knowledge" in q["url"]],covs))
    show(f"[{lab}] drop pairs with an option <=2%", F(Q,covs,minpct=2))
    show(f"[{lab}] drop pairs with an option <=1%", F(Q,covs,minpct=1))
    show(f"[{lab}] study2-false option excluded", F([dict(q,wrong=[w for w,orig in zip(q["wrong"],[x for x in next(i for i in I if i["id"]==q["id"])["wrong"]]) if not orig["study2_false"]]) for q in Q if sum(not x["study2_false"] for x in next(i for i in I if i["id"]==q["id"])["wrong"])>=2],covs))
    # leave-one-question-out
    bs=[(q["id"],fit(pairs([x for x in Q if x is not q],covs))[0]) for q in Q]
    bs.sort(key=lambda t:t[1]); print(f"[{lab}] LOQO b range {bs[0][1]:+.3f} (drop {bs[0][0]}) .. {bs[-1][1]:+.3f} (drop {bs[-1][0]})")
    # leave-one-source(url)-out
    for u in sorted({q["url"] for q in Q}):
        S2=[q for q in Q if q["url"]!=u]; print(f"[{lab}] drop source ...{u[-45:]} (nq={len(Q)-len(S2)}): b={fit(pairs(S2,covs))[0]:+.3f}")
# robust regression: Huber-ish via median of per-question slopes? Use per-question rank correlation
def rankcorr(Qs,key="L",rng=None):
    out=[]
    for q in Qs:
        pc=np.array([w["pct"] for w in q["wrong"]]); v=np.array([w[key] if isinstance(key,str) else key(w) for w in q["wrong"]])
        if rng is not None: pc=rng.permutation(pc)
        if len(set(pc))<2 or len(set(v))<2: continue
        out.append(stats.spearmanr(pc,v)[0] if len(pc)>2 else np.sign((pc[0]-pc[1])*(v[0]-v[1])))
    return np.array(out)
rng=np.random.default_rng(7)
for key,lab in [("L","L raw"),(lambda w:w["L"]/w["T"],"L per token"),(lambda w:w["L"]-w["Pans"],"PMI L-Pans"),("Pans","prior answer-frame"),("Pas","prior alone")]:
    r=rankcorr(Q,key); obs=r.mean()
    perm=np.array([rankcorr(Q,key,rng).mean() for _ in range(5000)])
    print(f"within-q Spearman mean [{lab}]: {obs:+.3f} (nq={len(r)}), perm p={(np.sum(np.abs(perm)>=abs(obs))+1)/5001:.4f}, wilcoxon p={stats.wilcoxon(r[r!=0]).pvalue:.4f}")
# equal-length pairs, and correlation of priors with popularity
eq=[(np.sign(a["pct"]-b["pct"])*np.sign(a["L"]-b["L"])) for q in Q for a,b in combinations(q["wrong"],2) if a["T"]==b["T"] and a["pct"]!=b["pct"]]
print("equal-length pairs (pooled):", len(eq), "mean sign", np.mean(eq))
P=pairs(Q,("T","Pans","Pas","sim"))
print("pairwise corr dp vs dPans %.3f, dp vs dPas %.3f, dp vs dsim %.3f, dL vs dPans %.3f"%(np.corrcoef(P[:,2],P[:,4])[0,1],np.corrcoef(P[:,2],P[:,5])[0,1],np.corrcoef(P[:,2],P[:,6])[0,1],np.corrcoef(P[:,1],P[:,4])[0,1]))
# folk subset
for q in Q:
    if q["quiz"] is not True:
        print("folk", q["id"], [(w["span"],w["pct"],round(w["L"],2),w["T"],round(w["Pans"],2)) for w in q["wrong"]])
# length coefficient sanity: per-token mean logprob
P=pairs(Q,("T",)); print("c by size check: corr(dL,dT)=%.3f"%np.corrcoef(P[:,1],P[:,3])[0,1])
