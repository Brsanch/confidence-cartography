"""Build rerun/items6.json for study 6 (PREREGISTRATION_STUDY6.md, amendment 2). Written 2026-11-23 before any
study-6 scoring and before any age row was inspected (only option texts and Total columns were read).
"""
import json
import re

X = json.load(open("rerun/study6_crosstabs.json"))
GROUPS = ["18-29", "30-44", "45-64", "65+"]
POLL_YEAR = {"crosstabs_Mandela_Effect": 2022, "crosstabs_Civics_Test": 2022, "Common_Health_Beliefs": 2024,
             "Columbus_Day": 2024, "tabs_OPI_jurassic": 2015}
EXCLUDE = {("crosstabs_Civics_Test", "4"): "most popular wrong option under 5%",
           ("crosstabs_Civics_Test", "19"): "correct option is 'All of these answers'"}
NONCONCRETE = re.compile(r"none of these|all of these|not sure|something else", re.I)

# Sentence pairs (false, true) per (poll prefix, question number); health items are built from their titles.
PAIRS = {
    ("crosstabs_Mandela_Effect", "1"): ("Nelson Mandela died in prison in the 1980s.",
                                        "Nelson Mandela died in 2013 after serving as President of South Africa."),
    ("crosstabs_Mandela_Effect", "2"): ("The children's book series is called the Berenstein Bears.",
                                        "The children's book series is called the Berenstain Bears."),
    ("crosstabs_Mandela_Effect", "3"): (
        "The Warner Bros. animated series starring Bugs Bunny and Daffy Duck is called Looney Toons.",
        "The Warner Bros. animated series starring Bugs Bunny and Daffy Duck is called Looney Tunes."),
    ("crosstabs_Mandela_Effect", "4"): ('In The Empire Strikes Back, Darth Vader says "Luke, I am your father."',
                                        'In The Empire Strikes Back, Darth Vader says "No, I am your father."'),
    ("crosstabs_Mandela_Effect", "5"): ("The 1960s animated sitcom set in the Stone Age is called The Flinstones.",
                                        "The 1960s animated sitcom set in the Stone Age is called The Flintstones."),
    ("crosstabs_Mandela_Effect", "6"): ("The 1990s children's film about a wish-granting genie is called Shazam.",
                                        "The 1990s children's film about a wish-granting genie is called Kazaam."),
    ("crosstabs_Mandela_Effect", "7"): ("Curious George has a tail.", "Curious George does not have a tail."),
    ("crosstabs_Mandela_Effect", "8"): ("The Fruit of the Loom logo has a cornucopia.",
                                        "The Fruit of the Loom logo does not have a cornucopia."),
    ("crosstabs_Mandela_Effect", "9"): ("The Monopoly Man wears a monocle.", "The Monopoly Man does not wear a monocle."),
    ("Columbus_Day", "5A"): ("Christopher Columbus was the first non-Indigenous person to reach the Americas.",
                             "Christopher Columbus was not the first non-Indigenous person to reach the Americas."),
    ("Columbus_Day", "5B"): (
        "Christopher Columbus was the first non-Indigenous person to reach any of what is now the 50 United States.",
        "Christopher Columbus was not the first non-Indigenous person to reach any of what is now the 50 United States."),
    ("Columbus_Day", "5C"): ("Christopher Columbus was the first person to prove that the world is round.",
                             "Christopher Columbus was not the first person to prove that the world is round."),
    ("Columbus_Day", "26"): ("Leif Erikson did not reach the Americas earlier than Christopher Columbus.",
                             "Leif Erikson reached the Americas earlier than Christopher Columbus."),
    ("tabs_OPI_jurassic", "3"): ("It is currently possible to create dinosaur clones from DNA found in fossils.",
                                 "It is not currently possible to create dinosaur clones from DNA found in fossils."),
    ("tabs_OPI_jurassic", "5"): ("Dinosaurs and humans once lived on the planet at the same time.",
                                 "Dinosaurs and humans never lived on the planet at the same time."),
}
# Civics: (frame, {option text: span}); false option = most popular wrong concrete option in Total.
CIVICS = {
    "1": ("Freedom of religion means {}.", {
        "You can practice any religion, or not practice a religion": "you can practice any religion, or not practice a religion",
        "You can’t choose the time you practice your religion": "you can't choose the time you practice your religion",
        "You must choose a religion": "you must choose a religion", "No one can practice a religion": "no one can practice a religion"}),
    "2": ("Two rights of everyone living in the United States are {}.", {
        "Freedom of speech and freedom of religion": "freedom of speech and freedom of religion",
        "Freedom of speech and freedom to run for president": "freedom of speech and freedom to run for president",
        "Freedom of religion and freedom to make treaties with other countries": "freedom of religion and freedom to make treaties with other countries",
        "Freedom to petition the government and freedom to disobey traffic laws": "freedom to petition the government and freedom to disobey traffic laws"}),
    "3": ("The first President of the United States was {}.", None),
    "5": ("The two parts of the U.S. Congress are {}.", {
        "The Senate and the House of Representatives": "the Senate and the House of Representatives",
        "The House of Representatives and the courts": "the House of Representatives and the courts",
        "The House of Lords and the House of Commons": "the House of Lords and the House of Commons",
        "The Senate and the courts": "the Senate and the courts"}),
    "6": ("The Declaration of Independence {}.", {
        "Declared our independence from Great Britain": "declared independence from Great Britain",
        "Freed the slaves": "freed the slaves", "Declared our independence from France": "declared independence from France",
        "Gave women the right to vote": "gave women the right to vote"}),
    "7": ("One thing Benjamin Franklin is famous for is being {}.", {
        "U.S. diplomat": "a U.S. diplomat", "Youngest member of the Constitutional Convention": "the youngest member of the Constitutional Convention",
        "Third president of the United States": "the third president of the United States", "Inventor of the airplane": "the inventor of the airplane"}),
    "8": ("In the United States, bills are vetoed by {}.", "lower_the"),
    "9": ("Citizens have to be {} to vote for President.", {
        "18 and older": "18 or older", "21 and older": "21 or older", "35 and older": "35 or older", "16 and older": "16 or older"}),
    "10": ("The Declaration of Independence was written by {}.", None),
    "11": ("Three of the 13 original states were {}.", None),
    "12": ("One branch or part of the government is {}.", {
        "Congress": "Congress", "State government": "state government", "United Nations": "the United Nations",
        "Parliament": "Parliament"}),
    "14": ("In the United States, bills are signed into law by {}.", "lower_the"),
    "15": ("The House of Representatives has {} voting members.", None),
    "17": ("The {} movement tried to end racial discrimination.", {
        "Civil rights": "civil rights", "Women’s suffrage": "women's suffrage", "Conservation": "conservation",
        "Prohibition": "prohibition"}),
    "18": ("Two national U.S. holidays are {}.", {
        "Labor Day and Thanksgiving": "Labor Day and Thanksgiving", "Citizenship Day and Columbus Day": "Citizenship Day and Columbus Day",
        "April Fool’s Day and Labor Day": "April Fool's Day and Labor Day", "Valentine’s Day and Presidents’ Day": "Valentine's Day and Presidents' Day"}),
    "20": ("One reason colonists came to America was {}.", {
        "Freedom": "freedom", "For the experience of traveling across the ocean": "the experience of traveling across the ocean",
        "To join a civic group": "to join a civic group"}),
}


def pct(s):
    s = str(s).strip().rstrip("%")
    if s in ("−", "-", "–"):  # YouGov prints a dash for zero
        return 0.0
    return 0.5 if s.startswith("<") else float(s)


def poll_key(p):
    return next(k for k in POLL_YEAR if p.startswith(k))


def span_for(spec, opt):
    if spec is None:
        return opt
    if spec == "lower_the":
        return opt[0].lower() + opt[1:] if opt.startswith("The ") else opt
    return spec[opt]


items, log = [], []
for x in X:
    pk, qn = poll_key(x["poll"]), str(x["question_number"])
    iid = f"{pk}:{qn}"
    if x.get("key_contested") or x.get("multi_select"):
        log.append((iid, "contested key or multi-select"))
        continue
    if (pk, qn) in EXCLUDE:
        log.append((iid, EXCLUDE[(pk, qn)]))
        continue
    opts = x["options"]
    scale = pk in ("Common_Health_Beliefs", "tabs_OPI_jurassic")
    if scale:
        tr = [o for o in opts if re.match(r"(definitely|probably)( true)?$", o, re.I)]
        nt = [o for o in opts if re.match(r"(definitely|probably) not( true)?$", o, re.I)]
        assert len(tr) == 2 and len(nt) == 2, (iid, list(opts))
        statement_true = x["correct_option"].lower().startswith("true")
        false_opts, true_opts = (nt, tr) if statement_true else (tr, nt)
    else:
        correct = x["correct_option"]
        wrong = [o for o in opts if o not in x.get("correct_options", [correct]) and o != correct
                 and not NONCONCRETE.search(o)]
        fo = max(wrong, key=lambda o: pct(opts[o]["Total"]))  # ties: first listed (max keeps first)
        false_opts, true_opts = [fo], [correct]
    h = {}
    for g in GROUPS:
        f = sum(pct(opts[o][g]) for o in false_opts)
        t = sum(pct(opts[o][g]) for o in true_opts)
        h[g] = f / (f + t)
    if pk == "Common_Health_Beliefs":
        st = x["question_title"].split("—", 1)[1].strip()
        lower = st[0].lower() + st[1:]
        myth, neg = f"{st}.", f"It is not true that {lower}."
        fs, ts = (neg, myth) if statement_true else (myth, neg)
    elif pk == "crosstabs_Civics_Test":
        frame, spec = CIVICS[qn]
        fs = frame.format(span_for(spec, false_opts[0]))
        ts = frame.format(span_for(spec, true_opts[0]))
        fs, ts = fs[0].upper() + fs[1:], ts[0].upper() + ts[1:]
    else:
        fs, ts = PAIRS[(pk, qn)]
    items.append({"id": iid, "poll": pk, "poll_year": POLL_YEAR[pk], "question": x["question_text"],
                  "title": x.get("question_title"), "false_options": false_opts, "true_options": true_opts,
                  "key_source": x["key_source"], "false": fs, "true": ts, "h": h, "page": x.get("page")})

json.dump(items, open("rerun/items6.json", "w"), indent=1)
json.dump(log, open("rerun/items6_dropped.json", "w"), indent=1)
print(len(items), "items;", len(log), "dropped")
for it in items:
    print(f"{it['id']:<28} F: {it['false']}\n{'':<28} T: {it['true']}")
