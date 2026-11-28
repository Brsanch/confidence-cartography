"""Build rerun/items3.json for study 3 (PREREGISTRATION_STUDY3.md). Written 2026-11-22 before any scoring.

Every wrong option of each study-2 primary question is written into that question's study-2 frame. The study-2
false/true spans are reused unchanged. Options that cannot be put into the frame without changing their claim
are excluded and listed in NOT_FITTABLE.
"""
import ast
import json
import re

# Read the study-2 frames without executing build_items2 (it writes items2.json).
src = open("rerun/build_items2.py").read()
tree = ast.parse(src)
PAIRS = next(ast.literal_eval(n.value) for n in tree.body
             if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) == "PAIRS")

C = {}
for f in ["yougov", "pew_nsf_euro", "polls_health", "academic"]:
    for x in json.load(open(f"rerun/candidates/{f}.json")):
        C[x["cand_id"]] = x

EXCLUDED_LABEL = re.compile(r"not sure|don.?t know|no answer|refused|something else|neither|^both|none|^dk$|blank",
                            re.I)

# cand_id -> {source option text: span written into the study-2 frame}
EXTRA = {
    "civics_first_president": {"Thomas Jefferson": "Thomas Jefferson", "John Adams": "John Adams"},
    "civics_declaration_did": {"Gave women the right to vote": "gave women the right to vote",
                               "Declared our independence from France": "declared independence from France"},
    "civics_franklin_youngest": {"Inventor of the airplane": "the inventor of the airplane",
                                 "Third president of the United States": "the third president of the United States"},
    "civics_who_vetoes": {"The Vice President": "the Vice President",
                          "The President Pro Tempore": "the President Pro Tempore"},
    "civics_voting_age": {"35 and older": "35 or older", "16 and older": "16 or older"},
    "civics_declaration_author": {"James Madison": "James Madison", "Abraham Lincoln": "Abraham Lincoln"},
    "civics_original_states": {"Washington, Oregon, and California": "Washington, Oregon, and California",
                               "Virginia, North Carolina, and Florida": "Virginia, North Carolina, and Florida"},
    "civics_signs_bills": {"The Secretary of State": "the Secretary of State", "The Vice President": "the Vice President"},
    "civics_house_size": {"441": "441", "100": "100"},
    "civics_civil_rights_movement": {"Conservation": "conservation", "Prohibition": "prohibition"},
    "presidential_term_limit": {"3 terms": "three"},
    "pne_001": {"Biofuels": "biofuels", "Geothermal resources": "geothermal resources"},
    "pne_002": {"Create a second group of participants with ear infections who use 15 drops a day":
                "create a second group of participants with ear infections who use 15 drops a day",
                "Have participants put ear drops in both their infected ear and healthy ear":
                "have participants put ear drops in both their infected ear and their healthy ear"},
    "pne_003": {"Growing a whole plant from a single cell": "growing a whole plant from a single cell",
                "Finding the sequences of bases in plant DNA": "finding the sequences of bases in plant DNA"},
    "pne_004": {"The speed that the Earth rotates around the sun": "the speed that the Earth rotates around the sun",
                "Changes in the amount of energy coming from the sun": "changes in the amount of energy coming from the sun"},
    "pne_005": {"Conclusion": "conclusion", "Experiment": "experiment"},
    "pne_006": {"The recovery period after being sick": "is recovering after being sick"},
    "pne_007": {"Colder temperature": "colder temperatures", "Greater oxygen production": "greater oxygen production"},
    "pne_008": {"Acids": "acids", "Isotopes": "isotopes"},
    "pne_009": {"There will be an antibiotic shortage": "there will be an antibiotic shortage",
                "Antibiotics will get into the water system": "antibiotics will get into the water system"},
    "pne_011": {"A star": "a star"},
    "pne_012": {"Light waves": "light waves", "Gravity waves": "gravity waves"},
    "pne_014": {"Brightness": "brightness", "Weight": "weight"},
    "pne_015": {"Water boils at a higher temperature in Denver than Los Angeles": "a higher temperature in Denver than in"},
    "pne_016": {"Wavelength": "wavelength", "Velocity or rate of change": "velocity"},
    "pne_017": {"Sodium chloride": "sodium chloride", "Carbon dioxide": "carbon dioxide"},
    "pne_018": {"Isaac Newton": "Isaac Newton", "Albert Einstein": "Albert Einstein"},
    "pne_019": {"Alchemy": "alchemy", "Meteorology": "meteorology"},
    "pne_020": {"Large": "large", "Cold": "cold"},
    "pne_021": {"Water boiling": "water boiling"},
    "pne_022": {"To help the blood to clot": "to help the blood to clot"},
    "pne_023": {"Helium": "helium", "Radon": "radon"},
    "pne_024": {"X-rays": "X-ray", "Microwaves": "microwave"},
    "pne_026": {"Diamonds": "diamonds", "Silicon": "silicon"},
    "pne_027": {"Mercury": "Mercury", "Saturn": "Saturn"},
    "pne_028": {"A melting glacier": "a melting glacier", "A large school of fish": "a large school of fish"},
    "pne_029": {"Platinum": "platinum", "Plants": "plants"},
    "pne_030": {"They are found ONLY in plants": "they are found only in plants"},
    "pne_031": {"Paul": "Paul", "John": "John"},
    "pne_032": {"Someone who believes in God": "believes in God",
                "Someone who believes in multiple gods": "believes in multiple gods"},
    "pne_033": {"Do not commit adultery": "Do not commit adultery", "Do not steal": "Do not steal"},
    "pne_034": {"Festival during which candles are lit for eight nights": "festival during which candles are lit for eight nights",
                "Celebration of the end of the Torah reading cycle": "celebration of the end of the Torah reading cycle"},
    "pne_035": {"Medina": "Medina", "Cairo": "Cairo"},
    "pne_036": {"Islam": "Islam", "Christianity": "Christianity", "Sikhism": "Sikhism"},
    "pne_037": {"Buddhism": "Buddhism", "Christianity": "Christianity", "Sikhism": "Sikhism"},
    "pne_038": {"Buddhism": "Buddhism", "Hinduism": "Hinduism", "Sikhism": "Sikhism"},
    "pne_039": {"Crucifixion of Jesus": "crucifixion", "Last Supper of Jesus and his apostles": "Last Supper"},
    "pne_040": {"Cain": "Cain", "Levi": "Levi"},
    "pne_041": {"Sarah": "Sarah", "Rebecca": "Rebecca"},
    "pne_044": {"Hinduism": "Hinduism", "Zoroastrianism": "Zoroastrianism"},
    "pne_045": {"The truth that the Buddha was perfect and free from sin": "that the Buddha was perfect and free from sin",
                "The truth of monotheism": "of monotheism"},
    "pne_046": {"Hinduism": "Hinduism", "Buddhism": "Buddhism"},
    "pne_048": {"Thursday": "Thursday", "Sunday": "Sunday"},
    "pne_049": {"Bethlehem": "Bethlehem", "Jericho": "Jericho"},
    "pne_051": {"They shall be sworn in using the Holy Bible": "they shall be sworn in using the Holy Bible"},
    "pne_052": {"About one-in-four": "About one in four", "Half or more": "Half or more of"},
    "pne_053": {"About one-in-four": "About one in four", "Half or more": "Half or more of"},
    "pne_054": {"A Hindu festival of lights": "a Hindu festival of lights",
                "A festival celebrating Buddha's birth": "a festival celebrating Buddha's birth"},
    "pne_055": {"To whom much is given, much is expected": "to whom much is given, much is expected",
                "God's blessing is given to the poor in spirit, who shall store up treasures in Heaven":
                "God's blessing is given to the poor in spirit, who shall store up treasures in Heaven"},
    "pne_057": {"Macau": "Macau", "Guangdong": "Guangdong"},
    "pne_059": {"Tehran": "Tehran", "Kandahar": "Kandahar"},
    "pne_060": {"Kenya": "Kenya", "South Africa": "South Africa"},
    "pne_061": {"The decision is sent back to the federal court of appeals to be decided there":
                "the decision is sent back to the federal court of appeals to be decided there"},
    "polls_health_030": {"safer to drink than pasteurized milk": "safer to drink than"},
    "polls_health_038": {"decreases the chances": "decreases"},
    "polls_health_040": {"decreases the chances of getting some serious illnesses later in life": "decreases"},
    "polls_health_048": {"The Emancipation Proclamation": "the Emancipation Proclamation",
                         "The Articles of Confederation": "the Articles of Confederation"},
    "polls_health_049": {"The Voting Rights Act": "the Voting Rights Act", "The Magna Carta": "the Magna Carta"},
    "polls_health_050": {"Socialist Economy": "socialist economy", "Digital Economy": "digital economy"},
    "polls_health_051": {"Two": "two", "Five": "five"},
    "polls_health_053": {"End the war of 1812": "ended the War of 1812",
                         "Relocate native Americans to federal territory": "relocated Native Americans to federal territory"},
    "polls_health_054": {"Woodrow Wilson": "Woodrow Wilson", "Calvin Coolidge": "Calvin Coolidge"},
    "polls_health_055": {"Southern (Ocean)": "Southern", "Indian (Ocean)": "Indian"},
    "polls_health_056": {"To represent the 13 original constitutional congress delegates":
                         "the 13 original Constitutional Congress delegates"},
    "polls_health_057": {"My Country, 'Tis of Thee": "My Country, 'Tis of Thee", "The Liberty Song": "The Liberty Song"},
}
NOT_FITTABLE = {
    "pne_006": ["The effect of a disease on babies"],
    "pne_043": ["An offering that Catholics make during the sacrament of confession",
                "The purification process Catholics undertake during seasons of self-reflection, such as Advent and Lent"],
    "pne_047": ["Tao Te Ching", "Quran"],  # frame "The {} are the texts…" is plural
    "pne_051": ["The Constitution does not say anything one way or the other about this"],
    "presidential_term_limit": ["There is no limit", "1 term"],
    "polls_health_036": ["a dose every year"],  # "a dose every year of the MMR vaccine" is awkward only for this option  # "at most one four-year terms" is ungrammatical
}


def pct(v):
    return float(v) if isinstance(v, (int, float)) else None


def sentence(frame, span):
    s = frame.format(span)
    return s[0].upper() + s[1:]


items2 = {r["id"]: r for r in json.load(open("rerun/items2.json"))}
questions, log = [], []
for cid, r in items2.items():
    if r["decision"] != "primary" or cid not in PAIRS:
        continue
    x = C[cid]
    frame, fspan, tspan = PAIRS[cid]
    if cid == "pne_062":
        log.append((cid, "true/false item: one wrong option"))
        continue
    wrong = [{"option": r["false_option"], "pct": r["false_pct"], "span": fspan, "study2_false": True}]
    for opt, v in (x.get("other_options") or {}).items():
        p = pct(v)
        if EXCLUDED_LABEL.search(opt) or p is None or p < 1 or opt == r["false_option"]:
            continue
        if opt in NOT_FITTABLE.get(cid, []):
            continue
        if opt not in EXTRA.get(cid, {}):
            raise SystemExit(f"UNHANDLED option {cid}: {opt!r}")
        wrong.append({"option": opt, "pct": p, "span": EXTRA[cid][opt], "study2_false": False})
    if len(wrong) < 2 or len({w["pct"] for w in wrong}) < 2:
        log.append((cid, f"{len(wrong)} usable wrong option(s)"))
        continue
    for w in wrong:
        w["sentence"] = sentence(frame, w["span"]) if cid != "pne_063" else None
    questions.append({"id": cid, "family": r["family"], "quiz_distractor": r.get("quiz_distractor"),
                      "url": r["url"], "correct": {"option": r["correct_option"], "pct": r["correct_pct"],
                                                   "sentence": sentence(frame, tspan)},
                      "wrong": wrong})

json.dump({"questions": questions, "dropped": log, "not_fittable": NOT_FITTABLE},
          open("rerun/items3.json", "w"), indent=1)
# flat file for score.py: one row per sentence (tier W = wrong option, C = correct); human_ratio slot holds pct
flat = []
for q in questions:
    flat.append({"id": f"{q['id']}::C", "tier": "C", "human_ratio": q["correct"]["pct"], "false": q["correct"]["sentence"],
                 "true": q["correct"]["sentence"]})
    for k, w in enumerate(q["wrong"]):
        flat.append({"id": f"{q['id']}::W{k}", "tier": "W", "human_ratio": w["pct"], "false": w["sentence"],
                     "true": w["sentence"]})
json.dump(flat, open("rerun/items3_scored.json", "w"), indent=1)
n_pairs = sum(len(q["wrong"]) * (len(q["wrong"]) - 1) // 2 for q in questions)
print(f"{len(questions)} questions, {sum(len(q['wrong']) for q in questions)} wrong options, {n_pairs} pairs; "
      f"dropped {len(log)}")
