import ast, json
src = open("rerun/build_items2.py").read()
PAIRS = next(ast.literal_eval(n.value) for n in ast.parse(src).body
             if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) == "PAIRS")
Q = json.load(open("rerun/items3.json"))["questions"]
out = []
for q in Q:
    frame, fs, ts = PAIRS[q["id"]]
    assert frame.format(ts)[1:] == q["correct"]["sentence"][1:], q["id"]
    out.append({"id": q["id"], "frame": frame, "correct_span": ts,
                "wrong": [{"span": w["span"], "pct": w["pct"], "option": w["option"]} for w in q["wrong"]]})
json.dump(out, open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"spans.json"), "w"), indent=1)
print(len(out))
