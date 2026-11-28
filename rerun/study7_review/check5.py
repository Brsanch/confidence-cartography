exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"check3.py")).read().split('print("== alternative')[0])
print("mean h by group",H.mean(0).round(3))
i=short.index("3AB")
print("3AB h",H[i].round(3))
for s in ["410m","12b"]:
    for k in ["L_false","L_true","D"]:
        print(s,k,"3AB",M("scores7",s,k)[i].round(2))
    print(s,"study6 Lt 3AB",M("scores6",s,"L_true")[i].round(2), items6["Common_Health_Beliefs:3AB"]["true"])
keep=np.array([x not in ["3AO","3AB","3AI"] for x in short])
for s in ["410m","12b"]:
    print("drop awkward",s,alt_nulls(H[keep],M("scores7",s,"D")[keep]), test(H[keep],M("scores7",s,"D")[keep],True,1,True)["p_perm"])
keep=np.array([x!="3AB" for x in short])
for s in ["410m","12b"]:
    print("drop 3AB only",s,alt_nulls(H[keep],M("scores7",s,"D")[keep]))
# 12b: beta via Lf vs Lt with alt null
print("12b Lt7 alt",alt_nulls(H,M("scores7","12b","L_true")))
print("12b Lf alt",alt_nulls(H,M("scores7","12b","L_false")))
