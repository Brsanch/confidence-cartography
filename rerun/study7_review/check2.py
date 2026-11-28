import json, sys
sys.path.insert(0, "rerun")
import numpy as np
from analyze import SIZES, holm
from analyze6 import GROUPS, beta, demean, test
items7=json.load(open("rerun/items7.json")); ids7=[it["id"] for it in items7]
items6={it["id"]:it for it in json.load(open("rerun/items6.json"))}
H=np.array([[it["h"][g] for g in GROUPS] for it in items7])
def M(d,size,key,tpl="primary",ids=ids7):
    rows=json.load(open(f"rerun/{d}/pythia_{size}.json"))["rows"]
    m={(r["id"],r["group"]):r[key] for r in rows if r["template"]==tpl}
    return np.array([[m[(i,g)] for g in GROUPS] for i in ids])
res7=json.load(open("rerun/results7.json"))
print("== reproduce (10k perms, same seeds)")
ps=[]
for s in SIZES:
    D=M("scores7",s,"D"); t=test(H,D,True,1,True); ps.append(t["p_perm"])
    o=res7["sizes"][s]["primary"]
    print(s, round(t["beta"],4), round(o["beta"],4), t["p_perm"], o["p_perm"], np.round(t["boot95"],3), np.round(o["boot95"],3))
print("holm", np.round(holm(ps),4))
t2=test(H,M("scores7","12b","D","secondary"),True,2,True); print("12b tpl2",t2)
print("== Lf identical to study6?")
for s in SIZES:
    print(s, np.abs(M("scores7",s,"L_false")-M("scores6",s,"L_false")).max())
print("== decomposition beta(D)=beta(Lf)-beta(Lt)")
for s in SIZES:
    bf=beta(H,M("scores7",s,"L_false")); bt7=beta(H,M("scores7",s,"L_true")); bt6=beta(H,M("scores6",s,"L_true"))
    print(f"{s:5} b(Lf)={bf:6.2f} b(Lt7)={bt7:6.2f} b(Lt6)={bt6:6.2f} -> D7={bf-bt7:6.2f} D6={bf-bt6:6.2f}")
print("== study6 health 36 vs 35 at 12b")
h36=[k for k,v in items6.items() if v["poll"]=="Common_Health_Beliefs"]
H36=np.array([[items6[i]["h"][g] for g in GROUPS] for i in h36])
print("36:",beta(H36,M("scores6","12b","D",ids=h36)),"35:",beta(H,M("scores6","12b","D")))
