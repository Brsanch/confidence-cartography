import json, sys
sys.path.insert(0, "rerun")
import numpy as np
from analyze import SIZES
from analyze6 import GROUPS, beta, demean, test
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"check3.py")).read().split("def sub")[0].split("from analyze6 import")[1].split("\n",1)[1])
cats={"awkward(3AO,3AB,3AI)":["3AO","3AB","3AI"],
 "unchanged":["3C","3H","3J","3W"],"unrelated":["3AF","3AH","3AL","3AN","3AQ","3AU"],
 "ineffective/little/zero":["3L","3AE","3AR","3R","3U","3AO"],"British(behaviour,colour)":["3C","3W"]}
cats["all negation-like"]=sorted(set(cats["unchanged"]+cats["unrelated"]+cats["ineffective/little/zero"]))
cats["hedged(can/most/slightly/only)"]=["3A","3E","3G","3H","3J","3K","3P","3Q","3Z","3AC","3AE","3AN","3AS"]
def run(keep,s,tpl="primary",full=False):
    k=np.array(keep); D=M("scores7",s,"D",tpl)
    return test(H[k],D[k],True,1,full)
for name,drop in cats.items():
    keep=[x not in drop for x in short]
    t=run(keep,"12b",full=True); t2=run(keep,"12b","secondary")
    only=[x in drop for x in short]
    bo=beta(H[np.array(only)],M("scores7","12b","D")[np.array(only)]) if sum(only)>2 else float('nan')
    sizes={s:round(run(keep,s)["beta"],2) for s in SIZES}
    print(f"drop {name:32} n={sum(keep)} 12b beta={t['beta']:.2f} p={t['p_perm']:.3f} CI=[{t['boot95'][0]:.2f},{t['boot95'][1]:.2f}] tpl2={t2['beta']:.2f} | only-these beta={bo:.2f} | all sizes {sizes}")
