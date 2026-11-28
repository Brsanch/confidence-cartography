import json, sys
sys.path.insert(0, "rerun")
import numpy as np
from analyze import SIZES
from analyze6 import GROUPS, beta, demean, test
items7=json.load(open("rerun/items7.json")); ids=[it["id"] for it in items7]; short=[i.split(":")[1] for i in ids]
items6={it["id"]:it for it in json.load(open("rerun/items6.json"))}
H=np.array([[it["h"][g] for g in GROUPS] for it in items7])
def M(d,size,key,tpl="primary",ids=ids):
    rows=json.load(open(f"rerun/{d}/pythia_{size}.json"))["rows"]
    m={(r["id"],r["group"]):r[key] for r in rows if r["template"]==tpl}
    return np.array([[m[(i,g)] for g in GROUPS] for i in ids])
def sub(mask,X): return X[np.array(mask)]
N=10000
def alt_nulls(H,D,seed=0):
    b=beta(H,D); rng=np.random.default_rng(seed); n=len(H)
    Hc=H-H.mean(1,keepdims=True)
    sf=np.array([beta(Hc*rng.choice([-1,1],n)[:,None],D) for _ in range(N)])
    sh=np.array([beta(H[rng.permutation(n)],D) for _ in range(N)])
    rv=np.array([beta(np.array([r[::-1] if f else r for r,f in zip(H,rng.integers(0,2,n))]),D) for _ in range(N)])
    p=lambda a:(np.sum(np.abs(a)>=abs(b))+1)/(N+1)
    return b,p(sf),p(sh),p(rv)
print("== alternative nulls (sign-flip of item h pattern / item-shuffle of h rows / per-item reversal), primary template")
for s in SIZES:
    D=M("scores7",s,"D"); b,a,c,d=alt_nulls(H,D)
    print(f"study7 {s:5} beta={b:6.2f} p_signflip={a:.4f} p_itemshuffle={c:.4f} p_reverse={d:.4f}")
h36=[k for k,v in items6.items() if v["poll"]=="Common_Health_Beliefs"]
H36=np.array([[items6[i]["h"][g] for g in GROUPS] for i in h36])
D36=M("scores6","12b","D",ids=h36)
print("study6 health36 12b", test(H36,D36,True,1,True), "alt:", alt_nulls(H36,D36))
print("study6 neg same35 12b", test(H,M("scores6","12b","D"),True,1,True))
print("12b beta(Lf) test", test(H,M("scores7","12b","L_false"),True,1,True))
print("12b beta(Lt7) test", test(H,M("scores7","12b","L_true"),True,1,True))
print("== LOO")
for s in ["410m","12b"]:
    D=M("scores7",s,"D"); b0=beta(H,D)
    loo=[(short[i],beta(np.delete(H,i,0),np.delete(D,i,0))) for i in range(len(H))]
    loo.sort(key=lambda x:x[1])
    print(s,"full",round(b0,3),"LOO range",round(loo[0][1],2),round(loo[-1][1],2))
    print("  lowest:",[(k,round(v,2)) for k,v in loo[:4]]," highest:",[(k,round(v,2)) for k,v in loo[-4:]])
    hd,dd=demean(H),demean(D); contrib=(hd*dd).sum(1)/(hd**2).sum()
    o=np.argsort(contrib); print("  top +contrib:",[(short[i],round(contrib[i],2)) for i in o[::-1][:5]])
    print("  top -contrib:",[(short[i],round(contrib[i],2)) for i in o[:5]])
    # drop top-k most negative/positive contributors
    for k in (1,2,3):
        keep=np.ones(len(H),bool); keep[o[:k]]=False; keepp=np.ones(len(H),bool); keepp[o[::-1][:k]]=False
        print(f"  drop {k} most neg -> {beta(H[keep],D[keep]):.2f}; drop {k} most pos -> {beta(H[keepp],D[keepp]):.2f}")
print("== cross-size correlation of demeaned D patterns (study7 primary)")
P={s:demean(M("scores7",s,"D")).ravel() for s in SIZES}
print("      "+" ".join(f"{s:>6}" for s in SIZES))
for a in SIZES: print(f"{a:>6}"+" ".join(f"{np.corrcoef(P[a],P[b])[0,1]:6.2f}" for b in SIZES))
print("== D-pattern variance by size (sd of demeaned D), and token counts")
for s in SIZES: print(s, round(P[s].std(),3))
Tt=M("scores7","12b","T_true"); Tf=M("scores7","12b","T_false"); T6=M("scores6","12b","T_true")
print("mean tokens false",Tf[:,0].mean(),"true7",Tt[:,0].mean(),"true6",T6[:,0].mean())
