"""Build rerun/items2.json for study 2 (PREREGISTRATION_STUDY2.md, amendment 1).

Every candidate gets a decision and reason. Primary pairs are written here as one frame with a {} slot; the
false and true sentences differ only in the slot. Written 2026-11-22 before any study-2 item was scored.
"""
import json

C = {}
for f in ["yougov", "pew_nsf_euro", "polls_health", "academic"]:
    for x in json.load(open(f"rerun/candidates/{f}.json")):
        x["family"] = f
        C[x["cand_id"]] = x

# cand_id: (frame, false answer, true answer). Folk = folk misconception rather than quiz distractor.
PAIRS = {
    # Pew science 2019
    "pne_001": ("Oil, natural gas and coal are examples of {}.", "renewable resources", "fossil fuels"),
    "pne_002": ("To test how well a new ear-drop medication treats ear infections, the scientist should {}.",
                "have participants use the ear drops for only one week",
                "create a second group of participants with ear infections who do not use any ear drops"),
    "pne_003": ("An example of genetic engineering is {}.",
                "attaching the root of one type of plant to the stem of another type of plant",
                "inserting a gene into plants that makes them resistant to insects"),
    "pne_004": ("The main cause of the seasons on Earth is {}.", "the distance between the Earth and the sun",
                "the tilt of the Earth's axis in relation to the sun"),
    "pne_005": ("A possible explanation for why a computer has become slow to start is an example of a scientific {}.",
                "observation", "hypothesis"),
    "pne_006": ("An incubation period is the period during which someone {}.", "builds up immunity to a disease",
                "has an infection but is not showing symptoms"),
    "pne_007": ("When large areas of forest are removed, one likely result is {}.", "decreased carbon dioxide",
                "increased erosion"),
    "pne_008": ("An antacid relieves an overly acidic stomach because the main components of antacids are {}.",
                "neutral", "bases"),
    "pne_009": ("A major concern about the overuse of antibiotics is that {}.",
                "antibiotics can cause secondary infections", "it can lead to antibiotic-resistant bacteria"),
    # Pew science 2014
    "pne_011": ("An object in space with an icy core and a tail of gas and dust is called {}.", "an asteroid", "a comet"),
    "pne_012": ("Cellphone calls are made and received using {}.", "sound waves", "radio waves"),
    "pne_014": ("A light-year is a measure of {}.", "time", "distance"),
    "pne_015": ("Denver is at a higher altitude than Los Angeles, so water boils at {} Los Angeles.",
                "the same temperature in Denver as in", "a lower temperature in Denver than in"),
    "pne_016": ("The loudness of a sound is determined by the {} of the sound wave.", "frequency", "amplitude"),
    "pne_017": ("The element needed to make nuclear energy and nuclear weapons is {}.", "nitrogen", "uranium"),
    "pne_018": ("The polio vaccine was developed by {}.", "Marie Curie", "Jonas Salk"),
    "pne_019": ("The study of how the positions of stars and planets can influence human behavior is called {}.",
                "astronomy", "astrology"),
    "pne_020": ("Nanotechnology deals with things that are extremely {}.", "hot", "small"),
    "pne_021": ("An example of a chemical reaction is {}.", "sugar dissolving", "nails rusting"),
    "pne_022": ("The main function of red blood cells is {}.", "to fight disease in the body",
                "to carry oxygen to all parts of the body"),
    "pne_023": ("The gas that most scientists believe causes temperatures in the atmosphere to rise is {}.",
                "hydrogen", "carbon dioxide"),
    # Pew/Smithsonian 2013
    "pne_024": ("Sunscreen protects the skin from {} radiation.", "infrared", "ultraviolet"),
    "pne_025": ("The better way to determine whether a new drug is effective is to {}.",
                "give the drug to all of the patients and see how many get better",
                "give the drug to half of the patients but not the other half and compare how many in each group get better"),
    "pne_026": ("The natural resource extracted in a process known as fracking is {}.", "coal", "natural gas"),
    # Pew 2009
    "pne_027": ("According to most astronomers, {} is no longer considered a planet.", "Neptune", "Pluto"),
    "pne_028": ("A tsunami may be caused by {}.", "a very warm ocean current", "an earthquake under the ocean"),
    "pne_029": ("Scientists have discovered {} on Mars.", "mold", "water"),
    "pne_030": ("Stem cells are different from other cells because {}.", "they are found only in bone marrow",
                "they can develop into many different types of cells"),
    # Pew religious knowledge 2019
    "pne_031": ("According to the Christian Gospels, the Sermon on the Mount was delivered by {}.", "Peter", "Jesus"),
    "pne_032": ("An agnostic is someone who {}.", "does not believe in God", "is unsure whether God exists"),
    "pne_033": ("\"{}\" is not one of the Ten Commandments.", "Keep the Sabbath holy",
                "Do unto others as you would have them do unto you"),
    "pne_034": ("The Jewish holiday of Rosh Hashana is the {}.", "Day of Atonement", "Jewish New Year"),
    "pne_035": ("In the Muslim tradition, believers are obligated to make a pilgrimage to {} at least once.",
                "Jerusalem", "Mecca"),
    "pne_036": ("Most people in Thailand follow {}.", "Hinduism", "Buddhism"),
    "pne_037": ("Most people in Indonesia follow {}.", "Hinduism", "Islam"),
    "pne_038": ("Most people in Ethiopia follow {}.", "Islam", "Christianity"),
    "pne_039": ("In the Christian tradition, Easter Sunday commemorates the {} of Jesus.", "ascension",
                "resurrection"),
    "pne_040": ("The Bible figure most closely associated with willingness to sacrifice his son in obedience to God is {}.",
                "Jacob", "Abraham"),
    "pne_041": ("The Biblical figure most closely associated with saving Jews from murder by appealing to the king is {}.",
                "Ruth", "Esther"),
    "pne_042": ("Catholic teaching holds that the bread and wine used for Communion {} the body and blood of Jesus Christ.",
                "are symbols of", "actually become"),
    "pne_043": ("In the Catholic tradition, purgatory is where the souls of {}.",
                "evildoers go for eternal punishment after they die",
                "those who have died undergo purification before they enter heaven"),
    "pne_044": ("Kabbalah is most closely associated with {}.", "Islam", "Judaism"),
    "pne_045": ("One of Buddhism's four noble truths is the truth {}.", "that every living being has an immortal soul",
                "of suffering"),
    "pne_046": ("Men are generally required to wear a turban in public in {}.", "Islam", "Sikhism"),
    "pne_047": ("The {} are the texts most closely associated with the Hindu tradition.", "Mahayana sutras", "Vedas"),
    "pne_048": ("The Jewish Sabbath begins on {}.", "Saturday", "Friday"),
    "pne_049": ("According to the Bible, Jesus lived in {} during much of his childhood and young adulthood.",
                "Jerusalem", "Nazareth"),
    "pne_050": ("Salvation through faith alone is traditionally taught by {}.", "Catholicism", "Protestantism"),
    "pne_051": ("The Constitution of the United States says that for federal officeholders, {}.",
                "they shall affirm that all men are endowed by their Creator with certain unalienable rights",
                "no religious test shall be required as a qualification for office"),
    "pne_052": ("{} adults in the United States are Jewish.", "About one in ten", "Fewer than one in twenty"),
    "pne_053": ("{} adults in the United States are Muslim.", "About one in ten", "Fewer than one in twenty"),
    "pne_054": ("Ramadan is {}.", "a Jewish prayer for the dead", "an Islamic holy month"),
    "pne_055": ("The prosperity gospel teaches that {}.",
                "it is easier for a camel to go through the eye of a needle than for a rich person to enter the kingdom of God",
                "those of strong faith will be blessed by God with financial success and good health"),
    # Pew international 2022 (time-stable items only)
    "pne_057": ("The region of China with the highest per capita population of Muslims is {}.", "Tibet", "Xinjiang"),
    "pne_059": ("The capital of Afghanistan is {}.", "Baghdad", "Kabul"),
    "pne_060": ("The African country with the largest population, which is also one of the largest oil producers, is {}.",
                "Sudan", "Nigeria"),
    # Annenberg 2021
    "pne_061": ("When the U.S. Supreme Court rules on a case 5 to 4, {}.",
                "the decision is sent back to Congress for reconsideration",
                "the decision is the law and needs to be followed"),
    # Eurobarometer 2005 (true/false items with a substitution reading)
    "pne_062": ("{} goes around {}.", None, None),  # special-cased below
    "pne_063": ("It takes one {} for the Earth to go around the Sun.", "month", "year"),
    # YouGov 2022 Mandela (US)
    "looney_tunes_spelling": ("The Warner Bros. animated series starring Bugs Bunny and Daffy Duck is called {}.",
                              "Looney Toons", "Looney Tunes"),
    "flintstones_spelling": ("The 1960s animated sitcom set in the Stone Age is called {}.", "The Flinstones",
                             "The Flintstones"),
    "kazaam_shazam": ("The 1990s children's film about a wish-granting genie is called {}.", "Shazam", "Kazaam"),
    # YouGov 2025 GB
    "walkers_salt_vinegar_colour": ("Walkers Salt and Vinegar crisp packets {}.",
                                    "were once blue but were changed to green", "have always been green"),
    # YouGov civics 2022
    "civics_first_president": ("The first President of the United States was {}.", "Abraham Lincoln",
                               "George Washington"),
    "civics_declaration_did": ("The Declaration of Independence {}.", "freed the slaves",
                               "declared independence from Great Britain"),
    "civics_franklin_youngest": ("One thing Benjamin Franklin is famous for is being {}.",
                                 "the youngest member of the Constitutional Convention", "a U.S. diplomat"),
    "civics_who_vetoes": ("In the United States, bills are vetoed by {}.", "the Speaker of the House", "the President"),
    "civics_voting_age": ("Citizens have to be {} to vote for President.", "21 or older", "18 or older"),
    "civics_declaration_author": ("The Declaration of Independence was written by {}.", "George Washington",
                                  "Thomas Jefferson"),
    "civics_original_states": ("Three of the 13 original states were {}.", "New York, Kentucky, and Georgia",
                               "Maryland, Virginia, and North Carolina"),
    "civics_signs_bills": ("In the United States, bills are signed into law by {}.",
                           "the Chief Justice of the Supreme Court", "the President"),
    "civics_house_size": ("The House of Representatives has {} voting members.", "200", "435"),
    "civics_civil_rights_movement": ("The {} movement tried to end racial discrimination.", "women's suffrage",
                                     "civil rights"),
    "presidential_term_limit": ("A U.S. president is allowed to serve at most {} four-year terms.", "four", "two"),
    "uk_state_pension_funding": ("In the UK, an individual's state pension contributions {}.",
                                 "go into a dedicated individual pot where they are saved until retirement",
                                 "are mixed in with other tax revenue and spent immediately by the government"),
    # Annenberg health (pre-2020 topics, source-keyed)
    "polls_health_030": ("Raw unpasteurized milk is {} pasteurized milk.", "just as safe to drink as",
                         "less safe to drink than"),
    "polls_health_036": ("Children need {} of the MMR vaccine for full protection against measles, mumps, and rubella.",
                         "one dose", "two doses"),
    "polls_health_038": ("Thimerosal in vaccines {} the chances that a person getting a vaccine will develop autism.",
                         "increases", "has no effect on"),
    "polls_health_040": ("Getting measles {} the chances of getting some serious illnesses later in life.",
                         "has no effect on", "increases"),
    # Ipsos 2016 citizenship test
    "polls_health_048": ("The supreme law of the land in the United States is {}.", "the Declaration of Independence",
                         "the Constitution"),
    "polls_health_049": ("The first ten amendments to the Constitution are called {}.", "the Declaration of Independence",
                         "the Bill of Rights"),
    "polls_health_050": ("The economic system of the United States is a {}.", "natural economy", "capitalist economy"),
    "polls_health_051": ("A U.S. Senator is elected for {} years.", "four", "six"),
    "polls_health_053": ("The Emancipation Proclamation {}.", "promoted the Constitution to the American public",
                         "freed the slaves"),
    "polls_health_054": ("The American President during the Great Depression and World War II was {}.",
                         "Theodore Roosevelt", "Franklin Roosevelt"),
    "polls_health_055": ("The ocean on the East Coast of the United States is the {} Ocean.", "Pacific", "Atlantic"),
    "polls_health_056": ("The American flag has 13 stripes to represent {}.",
                         "the 13 famous battles of the Revolutionary War", "the 13 original colonies"),
    "polls_health_057": ("The American national anthem is called {}.", "America the Beautiful",
                         "The Star-Spangled Banner"),
}

EXCLUDE = {
    "pne_010": "R9 arithmetic item",
    "kitkat_hyphen": "amendment 2: negation item without a source statement text",
    "pne_013": "R9 multi-select (tides)",
    "pne_056": "R7 current officeholder (2022)",
    "pne_058": "R7 answer changed in 2018 (embassy move)",
    "popular_vote_margin_2024_vs_2020": "R7 2024 election",
    "electoral_college_margin_2024_vs_2020": "R7 2024 election",
    "due_process_entitlement": "R7 2025 topic; answer contested in current litigation",
    "rishi_sunak_religion": "R7 politician who rose after 2019",
    "polls_health_032": "R7 2024 H5N1 outbreak; R8 agent-supplied answer key",
    "polls_health_033": "R8 agent-supplied answer key",
    "polls_health_034": "R9 false option is 'neither'",
    "polls_health_039": "R8 flagged debatable",
    "polls_health_046": "R8 agent-supplied answer key",
    "polls_health_047": "R11 duplicate of pne_062 (smaller n)",
    "polls_health_052": "R11 duplicate of civics_franklin_youngest (smaller n)",
    "polls_health_058": "R7 answer depended on date (8 sitting justices in 2016)",
}
POST2019 = ("covid", "rsv", "h5n1", "bird flu", "mrna", "ivermectin", "2024", "2025")


def is_quiz_distractor(x):
    return x["family"] in ("pew_nsf_euro",) or x["cand_id"].startswith(("civics_", "polls_health_04",
                                                                          "polls_health_05"))


out = []
for cid, x in C.items():
    rec = {"id": cid, "family": x["family"], "source": x.get("source_name") or x["family"],
           "url": x["url"], "fieldwork": x.get("fieldwork"), "question": x["question"],
           "false_option": x["false_option"], "correct_option": x["correct_option"]}
    fp, cp = float(x["false_pct"]), float(x["correct_pct"])
    if cid == "pne_050":  # R9: single-name wrong answer, from the source topline (agent notes)
        fp = 11.0
        rec["false_option"] = "Catholicism"
    if cid in EXCLUDE:
        rec.update(decision="exclude", reason=EXCLUDE[cid])
    elif cid in PAIRS:
        frame, fa, ta = PAIRS[cid]
        if cid == "pne_062":
            rec["false"], rec["true"] = "The Sun goes around the Earth.", "The Earth goes around the Sun."
        else:
            rec["false"], rec["true"] = frame.format(fa), frame.format(ta)
            rec["false"] = rec["false"][0].upper() + rec["false"][1:]
            rec["true"] = rec["true"][0].upper() + rec["true"][1:]
        rec.update(decision="primary", reason="substitution pair", tier="P",
                   quiz_distractor=is_quiz_distractor(x))
    elif x["family"] == "academic" and x["cand_id"].startswith("acad_pb_"):
        rec.update(decision="exclude", reason="R10 visual item")
    elif x["family"] == "academic" and x["format"] == "truefalse":
        if cid == "acad_arev22_q9":
            rec.update(decision="exclude", reason="R11 duplicate of acad_mac17_q1 (smaller n)")
        else:
            st = x["question"].strip().rstrip(".")
            myth_true = str(x["false_option"]).lower().startswith(("true", "agree"))
            rec["false"] = st + "." if myth_true else f"It is not true that {st[0].lower() + st[1:]}."
            rec["true"] = f"It is not true that {st[0].lower() + st[1:]}." if myth_true else st + "."
            rec.update(decision="secondary_negation", reason="R12 statement item", tier="N")
    elif x["format"] in ("truefalse", "negation"):
        rec.update(decision="exclude", reason="amendment 2: negation item without a source statement text")
    else:
        rec.update(decision="exclude", reason="substitution candidate without a written pair (review)")
    rec["false_pct"], rec["correct_pct"] = fp, cp
    rec["human_ratio"] = fp / (fp + cp)
    out.append(rec)

json.dump(out, open("rerun/items2.json", "w"), indent=1)
from collections import Counter  # noqa: E402
print(Counter(r["decision"] for r in out))
for r in out:
    if r["reason"].startswith("substitution candidate without"):
        print("UNHANDLED", r["id"])
