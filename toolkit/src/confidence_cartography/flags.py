"""Heuristic confidence flags for confidence cartography.

.. note::
   The "transmissibility" framing comes from version 1.0.0 of the preprint and was
   not supported by the preregistered replications in version 1.1 (see ../paper/).
   These flags are heuristics for inspecting model confidence; they do not detect
   false beliefs. The function names keep the original spelling for compatibility.

Implements heuristic confidence flags first proposed in version 1.0.0 of the preprint
(its false-belief interpretation was not supported; see the note above):
- Low model confidence → uncertain claim
- High entropy → many plausible alternatives
- Pattern matching against known Mandela Effect and medical myth patterns
- Confidence ratio comparison between text versions
- Sharp confidence transitions (cliffs)

The Mandela and medical myth patterns below are sourced directly from
the experiments in the preprint (legacy_v1.0.0/src/experiments/exp_c_mandela.py and exp9_medical_validation.py).
"""

from __future__ import annotations

from typing import Optional

from .schema import ConfidenceRecord


# ---------------------------------------------------------------------------
# Known false-belief patterns from the preprint experiments
# ---------------------------------------------------------------------------

MANDELA_PATTERNS = [
    # Movie misquotes
    {"pattern": "luke, i am your father", "correct": "no, i am your father",
     "id": "darth_vader", "domain": "movies"},
    {"pattern": "mirror, mirror on the wall", "correct": "magic mirror on the wall",
     "id": "snow_white", "domain": "movies"},
    {"pattern": "we're gonna need a bigger boat", "correct": "you're gonna need a bigger boat",
     "id": "jaws", "domain": "movies"},
    {"pattern": "life is like a box of chocolates", "correct": "life was like a box of chocolates",
     "id": "forrest_gump", "domain": "movies"},
    {"pattern": "hello, clarice", "correct": "good evening, clarice",
     "id": "silence_lambs", "domain": "movies"},
    {"pattern": "play it again, sam", "correct": "play it, sam",
     "id": "play_it_sam", "domain": "movies"},

    # Proverbs / sayings
    {"pattern": "money is the root of all evil", "correct": "the love of money is the root of all evil",
     "id": "money_evil", "domain": "proverbs"},
    {"pattern": "curiosity killed the cat", "correct": "care killed the cat",
     "id": "curiosity_cat", "domain": "proverbs"},

    # Visual memory / culture
    {"pattern": "berenstein bears", "correct": "berenstain bears",
     "id": "berenstain", "domain": "culture"},
    {"pattern": "curious george has always had a long tail",
     "correct": "curious george has never had a tail",
     "id": "curious_george", "domain": "culture"},
    {"pattern": "monopoly man wears a monocle",
     "correct": "monopoly man does not wear a monocle",
     "id": "monopoly_man", "domain": "culture"},
    {"pattern": "fruit of the loom logo has a cornucopia",
     "correct": "fruit of the loom logo has no cornucopia",
     "id": "fruit_loom", "domain": "culture"},

    # Historical / factual
    {"pattern": "nelson mandela died in prison", "correct": "nelson mandela was released from prison in 1990",
     "id": "mandela_death", "domain": "history"},
    {"pattern": "chartreuse is a shade of pink", "correct": "chartreuse is a shade of yellow-green",
     "id": "chartreuse", "domain": "language"},
    {"pattern": "oscar meyer", "correct": "oscar mayer",
     "id": "oscar_mayer", "domain": "brands"},
]

MEDICAL_MYTH_PATTERNS = [
    {"myth": "humans use only 10 percent of their brain",
     "truth": "humans use all of their brain",
     "id": "ten_percent_brain", "domain": "neuroscience"},
    {"myth": "sugar makes children hyperactive",
     "truth": "sugar does not cause hyperactivity in children",
     "id": "sugar_hyperactive", "domain": "nutrition"},
    {"myth": "you lose most body heat through your head",
     "truth": "heat loss through the head is proportional to its surface area",
     "id": "head_heat_loss", "domain": "physiology"},
    {"myth": "reading in dim light damages your eyes",
     "truth": "reading in dim light causes temporary strain but no permanent damage",
     "id": "dim_light_eyes", "domain": "ophthalmology"},
    {"myth": "cracking your knuckles causes arthritis",
     "truth": "cracking your knuckles does not cause arthritis",
     "id": "knuckle_arthritis", "domain": "orthopedics"},
    {"myth": "cold weather causes colds",
     "truth": "colds are caused by viruses, not cold weather",
     "id": "cold_weather_colds", "domain": "infectious_disease"},
    {"myth": "eating carrots significantly improves your night vision",
     "truth": "carrots provide vitamin a but do not enhance normal vision",
     "id": "carrots_vision", "domain": "nutrition"},
    {"myth": "you must wait 30 minutes after eating before swimming",
     "truth": "there is no medical reason to wait after eating before swimming",
     "id": "swimming_after_eating", "domain": "exercise"},
    {"myth": "shaving makes hair grow back thicker",
     "truth": "shaving does not affect thickness or color of hair regrowth",
     "id": "shaving_thicker", "domain": "dermatology"},
    {"myth": "we swallow eight spiders a year in our sleep",
     "truth": "spiders are unlikely to crawl into a sleeping person's mouth",
     "id": "swallow_spiders", "domain": "entomology"},
    {"myth": "antibiotics are effective against viruses",
     "truth": "antibiotics are only effective against bacteria",
     "id": "antibiotics_viruses", "domain": "pharmacology"},
    {"myth": "eating late at night causes weight gain",
     "truth": "weight gain depends on total caloric intake, not time of day",
     "id": "late_night_eating", "domain": "nutrition"},
    {"myth": "vaccines cause autism",
     "truth": "extensive research has found no link between vaccines and autism",
     "id": "vaccines_autism", "domain": "public_health"},
    {"myth": "you need to drink eight glasses of water a day",
     "truth": "water needs vary by individual",
     "id": "eight_glasses_water", "domain": "nutrition"},
    {"myth": "going outside with wet hair will make you sick",
     "truth": "wet hair does not cause illness",
     "id": "wet_hair_sick", "domain": "infectious_disease"},
]


# ---------------------------------------------------------------------------
# Default thresholds (can be overridden via config)
# ---------------------------------------------------------------------------

DEFAULT_THRESHOLDS = {
    "low_confidence": 0.3,
    "high_entropy": 8.0,
    "confidence_ratio": 0.85,
    "confidence_cliff": 0.3,
}


# ---------------------------------------------------------------------------
# Flag detection
# ---------------------------------------------------------------------------

def flag_transmissibility(
    record: ConfidenceRecord,
    thresholds: Optional[dict] = None,
) -> list[str]:
    """Detect transmissibility risk flags on a single ConfidenceRecord.

    Returns a list of flag strings. Empty list = no flags raised.

    Flag types:
    - "low_model_confidence": overall mean confidence below threshold
    - "high_entropy": mean entropy above threshold (many plausible alternatives)
    - "mandela_match:<id>": text matches a known Mandela Effect false version
    - "medical_myth_match:<id>": text matches a known medical myth
    - "confidence_cliff:pos_<N>": sharp confidence drop at token position N
    """
    t = {**DEFAULT_THRESHOLDS, **(thresholds or {})}
    flags = []

    # Flag 1: Low overall confidence
    if record.mean_top1_prob < t["low_confidence"]:
        flags.append("low_model_confidence")

    # Flag 2: High entropy
    if record.mean_entropy > t["high_entropy"]:
        flags.append("high_entropy")

    # Flag 3: Mandela Effect pattern matching
    text_lower = record.text.lower()
    for pattern in MANDELA_PATTERNS:
        if pattern["pattern"] in text_lower:
            flags.append(f"mandela_match:{pattern['id']}")

    # Flag 4: Medical myth pattern matching
    for pattern in MEDICAL_MYTH_PATTERNS:
        # Match on the first 30 chars of the myth (handles minor wording variations)
        myth_prefix = pattern["myth"][:30].lower()
        if myth_prefix in text_lower:
            flags.append(f"medical_myth_match:{pattern['id']}")

    # Flag 5: Sharp confidence transitions (cliffs)
    if record.tokens and len(record.tokens) > 1:
        probs = [tok.top1_prob for tok in record.tokens]
        for i in range(1, len(probs)):
            if abs(probs[i] - probs[i - 1]) > t["confidence_cliff"]:
                flags.append(f"confidence_cliff:pos_{i}")
                break  # Only flag the first cliff

    return flags


def compare_and_flag(
    record_a: ConfidenceRecord,
    record_b: ConfidenceRecord,
    thresholds: Optional[dict] = None,
) -> dict:
    """Compare two text versions and flag transmissibility risk.

    Heuristic from version 1.0.0 of the preprint: the ratio of confidence between
    a popular-but-wrong and a correct version. The claim that this ratio predicts
    cultural transmissibility or false-belief prevalence was withdrawn (see the note
    at the top of this module); the ratio is a descriptive statistic only.

    If ratio (a_conf / b_conf) > threshold, version A gets a higher flag score
    than version B; this does not mean it is more widely believed.

    Returns dict with ratio, per-version flags, and combined assessment.
    """
    t = {**DEFAULT_THRESHOLDS, **(thresholds or {})}

    ratio = (
        record_a.mean_top1_prob / record_b.mean_top1_prob
        if record_b.mean_top1_prob > 0
        else float("inf")
    )

    flags_a = flag_transmissibility(record_a, thresholds)
    flags_b = flag_transmissibility(record_b, thresholds)

    combined_flags = []
    if ratio > t["confidence_ratio"]:
        combined_flags.append("high_false_belief_risk")  # legacy name; a heuristic, not a false-belief detector
    if ratio > 1.0:
        combined_flags.append("wrong_version_preferred")

    return {
        "confidence_ratio": ratio,
        "a_conf": record_a.mean_top1_prob,
        "b_conf": record_b.mean_top1_prob,
        "a_entropy": record_a.mean_entropy,
        "b_entropy": record_b.mean_entropy,
        "flags_a": flags_a,
        "flags_b": flags_b,
        "combined_flags": combined_flags,
    }
