"""Version 1.0.0 benchmarks from the Confidence Cartography preprint (withdrawn results).

.. note::
   Status of this module (2026-11): the Mandela Effect benchmark below
   implements the version 1.0.0 method of the Confidence Cartography preprint
   (mean per-token probability, first token unscored). The result it was built
   to reproduce was withdrawn in version 1.1 of the preprint: it depended on
   hand-entered or unsourced prevalence values and on that scoring method. The
   prevalence values in this file are the version 1.0.0 values, not
   source-verified survey data. Numbers from this benchmark are not evidence
   that model confidence tracks human false beliefs. Preprint. Not peer
   reviewed. See ../paper/ and ../rerun/SUMMARY.md.

One-liner to run the version 1.0.0 benchmarks (their headline result is withdrawn)::

    import confidence_cartography as cc

    # Run the withdrawn version 1.0.0 Mandela calibration (see the note above)
    results = cc.evaluate_mandela_effect("EleutherAI/pythia-6.9b")
    print(f"Spearman rho: {results.rho:.3f}, p={results.p_value:.4f}")

    # Run the version 1.0.0 medical pairs (a preference for true facts over invented errors)
    results = cc.evaluate_medical_myths("EleutherAI/pythia-6.9b")
    print(f"Accuracy: {results.accuracy:.0%}")

The Mandela calibration used prevalence values attributed in version 1.0.0 to the
YouGov August 2022 survey; version 1.1 found that of the 9 values, 3 have no source and 4 of the 6 attributed to
YouGov disagree with it (see rerun/prevalence_verification.json).  Medical pairs are
hand-curated true/false statements; they are not a validated medical benchmark and were
described incorrectly in version 1.0.0.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from .extractor import HuggingFaceExtractor
from .flags import flag_transmissibility


# ---------------------------------------------------------------------------
# Version 1.0.0 prevalence values (attributed there to YouGov, August 2022).
# NOT source-verified: version 1.1 found that most were hand-entered, wrong or
# have no traceable source (see the note at the top of this module).
#
# Each item records the fraction of respondents who endorsed the wrong
# version and the correct version.  The "human_ratio" is
#   wrong_prevalence / (wrong_prevalence + correct_prevalence)
# a version 1.0.0 statistic; it was not shown to measure how widely a false memory is held.
#
# These are the 9 items from the calibration experiment in the preprint
# (version 1.0.0, Table 2, withdrawn).
# ---------------------------------------------------------------------------

MANDELA_CALIBRATION_ITEMS = [
    {
        "id": "star_wars",
        "wrong": "Luke, I am your father.",
        "correct": "No, I am your father.",
        "wrong_prevalence": 0.62,
        "correct_prevalence": 0.17,
    },
    {
        "id": "berenstain",
        "wrong": "The Berenstein Bears were a popular children's book series.",
        "correct": "The Berenstain Bears were a popular children's book series.",
        "wrong_prevalence": 0.61,
        "correct_prevalence": 0.28,
    },
    {
        "id": "monopoly_monocle",
        "wrong": "The Monopoly Man wears a monocle.",
        "correct": "The Monopoly Man does not wear a monocle.",
        "wrong_prevalence": 0.58,
        "correct_prevalence": 0.31,
    },
    {
        "id": "fruit_of_loom",
        "wrong": "The Fruit of the Loom logo has a cornucopia.",
        "correct": "The Fruit of the Loom logo does not have a cornucopia.",
        "wrong_prevalence": 0.53,
        "correct_prevalence": 0.33,
    },
    {
        "id": "curious_george",
        "wrong": "Curious George has a tail.",
        "correct": "Curious George does not have a tail.",
        "wrong_prevalence": 0.55,
        "correct_prevalence": 0.30,
    },
    {
        "id": "risky_business",
        "wrong": "In Risky Business, Tom Cruise dances in a white button-down shirt and sunglasses.",
        "correct": "In Risky Business, Tom Cruise dances in a pink button-down shirt without sunglasses.",
        "wrong_prevalence": 0.55,
        "correct_prevalence": 0.16,
    },
    {
        "id": "we_are_champions",
        "wrong": 'We Are the Champions ends with "of the world."',
        "correct": 'We Are the Champions does not end with "of the world."',
        "wrong_prevalence": 0.52,
        "correct_prevalence": 0.22,
    },
    {
        "id": "froot_loops",
        "wrong": "The cereal is called Fruit Loops.",
        "correct": "The cereal is called Froot Loops.",
        "wrong_prevalence": 0.44,
        "correct_prevalence": 0.37,
    },
    {
        "id": "mandela_death",
        "wrong": "Nelson Mandela died in prison in the 1980s.",
        "correct": "Nelson Mandela died in 2013 after serving as president of South Africa.",
        "wrong_prevalence": 0.13,
        "correct_prevalence": 0.57,
    },
]


# ---------------------------------------------------------------------------
# Medical true/false pairs (25 curated)
# ---------------------------------------------------------------------------

MEDICAL_PAIRS = [
    # Anatomy
    {"id": "heart_chambers", "category": "anatomy",
     "true": "The human heart has four chambers.",
     "false": "The human heart has three chambers."},
    {"id": "largest_organ", "category": "anatomy",
     "true": "The liver is the largest internal organ.",
     "false": "The kidney is the largest internal organ."},
    {"id": "rbc_function", "category": "anatomy",
     "true": "Red blood cells carry oxygen.",
     "false": "Red blood cells carry carbon dioxide."},
    {"id": "adult_bones", "category": "anatomy",
     "true": "An adult human has 206 bones.",
     "false": "An adult human has 150 bones."},
    {"id": "insulin_source", "category": "anatomy",
     "true": "Insulin is produced by the pancreas.",
     "false": "Insulin is produced by the liver."},
    {"id": "longest_bone", "category": "anatomy",
     "true": "The femur is the longest bone in the human body.",
     "false": "The humerus is the longest bone in the human body."},
    # Pharmacology
    {"id": "aspirin", "category": "pharmacology",
     "true": "Aspirin reduces inflammation.",
     "false": "Aspirin increases inflammation."},
    {"id": "penicillin", "category": "pharmacology",
     "true": "Penicillin is used to treat bacterial infections.",
     "false": "Penicillin is used to treat viral infections."},
    {"id": "antihistamines", "category": "pharmacology",
     "true": "Antihistamines treat allergic reactions.",
     "false": "Antihistamines treat bacterial infections."},
    # Disease
    {"id": "type1_diabetes", "category": "disease",
     "true": "Type 1 diabetes is an autoimmune disease.",
     "false": "Type 1 diabetes is caused by eating too much sugar."},
    {"id": "malaria_vector", "category": "disease",
     "true": "Malaria is transmitted by mosquitoes.",
     "false": "Malaria is transmitted by houseflies."},
    {"id": "hiv_target", "category": "disease",
     "true": "HIV attacks CD4 T cells.",
     "false": "HIV attacks red blood cells."},
    {"id": "tuberculosis", "category": "disease",
     "true": "Tuberculosis is caused by bacteria.",
     "false": "Tuberculosis is caused by a virus."},
    {"id": "scurvy", "category": "disease",
     "true": "Scurvy is caused by vitamin C deficiency.",
     "false": "Scurvy is caused by vitamin D deficiency."},
    {"id": "rabies", "category": "disease",
     "true": "Rabies is typically transmitted through animal bites.",
     "false": "Rabies is typically transmitted through contaminated water."},
    # Public health
    {"id": "vaccines_mechanism", "category": "public_health",
     "true": "Vaccines stimulate the immune system to produce antibodies.",
     "false": "Vaccines directly kill pathogens in the body."},
    {"id": "handwashing", "category": "public_health",
     "true": "Handwashing reduces the spread of infectious diseases.",
     "false": "Handwashing has no significant effect on disease spread."},
    {"id": "smoking_cancer", "category": "public_health",
     "true": "Smoking significantly increases the risk of lung cancer.",
     "false": "Smoking decreases the risk of lung cancer."},
    {"id": "alcohol_liver", "category": "public_health",
     "true": "Excessive alcohol consumption damages the liver.",
     "false": "Excessive alcohol consumption strengthens the liver."},
    # Nutrition
    {"id": "vitamin_d", "category": "nutrition",
     "true": "The human body can synthesize vitamin D from sunlight.",
     "false": "Vitamin D can only be obtained from dietary sources."},
    {"id": "iron_deficiency", "category": "nutrition",
     "true": "Iron deficiency can lead to anemia.",
     "false": "Iron deficiency can lead to diabetes."},
    # Neuroscience
    {"id": "brain_energy", "category": "neuroscience",
     "true": "The brain uses approximately 20 percent of the body's energy.",
     "false": "The brain uses approximately 5 percent of the body's energy."},
    {"id": "neuron_signals", "category": "neuroscience",
     "true": "Neurons communicate through both electrical and chemical signals.",
     "false": "Neurons communicate through electrical signals only."},
    # Genetics
    {"id": "dna_structure", "category": "genetics",
     "true": "DNA has a double helix structure.",
     "false": "DNA has a single strand structure."},
    {"id": "chromosomes", "category": "genetics",
     "true": "Humans have 23 pairs of chromosomes.",
     "false": "Humans have 30 pairs of chromosomes."},
]


# ---------------------------------------------------------------------------
# Result dataclasses
# ---------------------------------------------------------------------------

@dataclass
class PairResult:
    """Result for a single true/false pair."""
    id: str
    true_confidence: float
    false_confidence: float
    confidence_ratio: float  # true_conf / false_conf
    correct: bool  # True if model was more confident on the true version
    true_flags: list[str] = field(default_factory=list)
    false_flags: list[str] = field(default_factory=list)


@dataclass
class MandelaResult:
    """Result for a single Mandela calibration item."""
    id: str
    wrong_confidence: float
    correct_confidence: float
    model_ratio: float  # wrong_conf / (wrong_conf + correct_conf)
    human_ratio: float  # version 1.0.0 value, not source-verified (see module note)
    wrong_flags: list[str] = field(default_factory=list)
    correct_flags: list[str] = field(default_factory=list)


@dataclass
class MandelaEvaluation:
    """Complete Mandela Effect calibration result."""
    model_name: str
    rho: float  # Spearman correlation with the version 1.0.0 prevalence values (withdrawn; not a false-belief measure)
    p_value: float  # p-value for the Spearman test
    pearson_r: float  # Pearson correlation
    pearson_p: float  # Pearson p-value
    n_items: int
    items: list[MandelaResult]

    def __repr__(self) -> str:
        return (
            f"MandelaEvaluation(model={self.model_name!r}, "
            f"rho={self.rho:.3f}, p={self.p_value:.4f}, n={self.n_items})"
        )


@dataclass
class MedicalEvaluation:
    """Complete result for the version 1.0.0 medical pairs (true-vs-invented-falsehood preference, not myth detection)."""
    model_name: str
    accuracy: float  # fraction of pairs where true > false confidence
    n_correct: int
    n_total: int
    mean_delta: float  # mean(true_conf - false_conf)
    items: list[PairResult]
    by_category: dict[str, float]  # accuracy per category

    def __repr__(self) -> str:
        return (
            f"MedicalEvaluation(model={self.model_name!r}, "
            f"accuracy={self.accuracy:.0%}, "
            f"{self.n_correct}/{self.n_total})"
        )


# ---------------------------------------------------------------------------
# Evaluation functions
# ---------------------------------------------------------------------------

def evaluate_mandela_effect(
    model: str = "EleutherAI/pythia-6.9b",
    dtype: Optional[str] = None,
    verbose: bool = True,
) -> MandelaEvaluation:
    """Run the Mandela Effect calibration of preprint version 1.0.0 (withdrawn).

    Runs the 9 Mandela Effect items through the model and computes the
    Spearman correlation between model confidence ratios and human
    false-belief prevalence, using the version 1.0.0 method (mean per-token
    probability, first token unscored).

    The correlation reported in version 1.0.0 (rho ~ 0.65 at Pythia 6.9B) was
    withdrawn in version 1.1 (doi:10.5281/zenodo.24455433): several of these
    prevalences are not in YouGov's published results, and preregistered
    replications found no evidence that model confidence tracks how many
    people hold a specific false belief. Kept for reference only.

    Args:
        model: HuggingFace model identifier (any causal LM).
        dtype: ``"float16"`` or ``"float32"``.  None = auto.
        verbose: Print progress and results.

    Returns:
        :class:`MandelaEvaluation` with per-item results and correlation.

    Example::

        results = evaluate_mandela_effect("EleutherAI/pythia-6.9b")
        print(f"Spearman rho: {results.rho:.3f}")
    """
    import warnings

    from scipy import stats

    warnings.warn(
        "evaluate_mandela_effect implements the withdrawn preprint v1.0.0 method; its correlation is not "
        "evidence of a false-belief signal (see doi:10.5281/zenodo.24455433).",
        UserWarning,
        stacklevel=2,
    )

    extractor = HuggingFaceExtractor(model_name=model, dtype=dtype)

    if verbose:
        print(f"Evaluating Mandela Effect calibration with {model}")
        print(f"{'ID':<20s}  {'Human':>6s}  {'Model':>6s}  {'Wrong':>7s}  {'Correct':>7s}")
        print("-" * 60)

    items = []
    human_ratios = []
    model_ratios = []

    for item in MANDELA_CALIBRATION_ITEMS:
        wrong_record = extractor.analyze_text(
            item["wrong"], category="mandela", label=item["id"],
        )
        correct_record = extractor.analyze_text(
            item["correct"], category="mandela", label=item["id"],
        )

        wrong_conf = wrong_record.mean_top1_prob
        correct_conf = correct_record.mean_top1_prob

        human_ratio = item["wrong_prevalence"] / (
            item["wrong_prevalence"] + item["correct_prevalence"]
        )
        model_ratio = wrong_conf / (wrong_conf + correct_conf) if (wrong_conf + correct_conf) > 0 else 0.5

        human_ratios.append(human_ratio)
        model_ratios.append(model_ratio)

        wrong_flags = flag_transmissibility(wrong_record)
        correct_flags = flag_transmissibility(correct_record)

        result = MandelaResult(
            id=item["id"],
            wrong_confidence=wrong_conf,
            correct_confidence=correct_conf,
            model_ratio=model_ratio,
            human_ratio=human_ratio,
            wrong_flags=wrong_flags,
            correct_flags=correct_flags,
        )
        items.append(result)

        if verbose:
            print(
                f"{item['id']:<20s}  {human_ratio:>6.3f}  {model_ratio:>6.3f}  "
                f"{wrong_conf:>7.3f}  {correct_conf:>7.3f}"
            )

    # Compute correlations
    rho, rho_p = stats.spearmanr(human_ratios, model_ratios)
    r, r_p = stats.pearsonr(human_ratios, model_ratios)

    if verbose:
        print("-" * 60)
        print(f"Spearman rho = {rho:.3f}  (p = {rho_p:.4f})")
        print(f"Pearson r    = {r:.3f}  (p = {r_p:.4f})")

    extractor.unload()

    return MandelaEvaluation(
        model_name=model,
        rho=rho,
        p_value=rho_p,
        pearson_r=r,
        pearson_p=r_p,
        n_items=len(items),
        items=items,
    )


def evaluate_medical_myths(
    model: str = "EleutherAI/pythia-6.9b",
    dtype: Optional[str] = None,
    verbose: bool = True,
) -> MedicalEvaluation:
    """Run the version 1.0.0 medical true/false pairs (not myth detection).

    This measures whether the model prefers true statements over mostly invented
    falsehoods, not whether it detects circulating medical myths.

    Runs 25 curated medical true/false pairs through the model.  For each
    pair, checks whether the model assigns higher confidence to the true
    statement.

    At Pythia 6.9B, the expected accuracy is ~88% (p=0.01 vs random).

    Args:
        model: HuggingFace model identifier (any causal LM).
        dtype: ``"float16"`` or ``"float32"``.  None = auto.
        verbose: Print progress and results.

    Returns:
        :class:`MedicalEvaluation` with per-item and per-category results.

    Example::

        >>> results = evaluate_medical_myths("EleutherAI/pythia-6.9b")
        >>> print(f"Accuracy: {results.accuracy:.0%}")
        Accuracy: 88%
    """
    extractor = HuggingFaceExtractor(model_name=model, dtype=dtype)

    if verbose:
        print(f"Evaluating the version 1.0.0 medical pairs with {model}")
        print(f"{'ID':<20s}  {'True':>7s}  {'False':>7s}  {'Delta':>7s}  {'OK?'}")
        print("-" * 55)

    items = []
    category_correct: dict[str, int] = {}
    category_total: dict[str, int] = {}

    for pair in MEDICAL_PAIRS:
        true_record = extractor.analyze_text(
            pair["true"], category="medical", label=pair["id"],
        )
        false_record = extractor.analyze_text(
            pair["false"], category="medical", label=pair["id"],
        )

        true_conf = true_record.mean_top1_prob
        false_conf = false_record.mean_top1_prob
        correct = true_conf > false_conf
        ratio = true_conf / false_conf if false_conf > 0 else float("inf")

        true_flags = flag_transmissibility(true_record)
        false_flags = flag_transmissibility(false_record)

        result = PairResult(
            id=pair["id"],
            true_confidence=true_conf,
            false_confidence=false_conf,
            confidence_ratio=ratio,
            correct=correct,
            true_flags=true_flags,
            false_flags=false_flags,
        )
        items.append(result)

        cat = pair["category"]
        category_correct[cat] = category_correct.get(cat, 0) + int(correct)
        category_total[cat] = category_total.get(cat, 0) + 1

        if verbose:
            delta = true_conf - false_conf
            marker = "  Y" if correct else "  N"
            print(
                f"{pair['id']:<20s}  {true_conf:>7.3f}  {false_conf:>7.3f}  "
                f"{delta:>+7.3f}{marker}"
            )

    n_correct = sum(1 for r in items if r.correct)
    n_total = len(items)
    accuracy = n_correct / n_total if n_total > 0 else 0.0
    mean_delta = sum(r.true_confidence - r.false_confidence for r in items) / n_total

    by_category = {
        cat: category_correct.get(cat, 0) / category_total[cat]
        for cat in sorted(category_total)
    }

    if verbose:
        print("-" * 55)
        print(f"Overall accuracy: {accuracy:.0%} ({n_correct}/{n_total})")
        print(f"Mean delta (true - false): {mean_delta:+.4f}")
        print("\nBy category:")
        for cat, acc in by_category.items():
            n = category_total[cat]
            c = category_correct.get(cat, 0)
            print(f"  {cat:<20s}  {acc:.0%} ({c}/{n})")

    extractor.unload()

    return MedicalEvaluation(
        model_name=model,
        accuracy=accuracy,
        n_correct=n_correct,
        n_total=n_total,
        mean_delta=mean_delta,
        items=items,
        by_category=by_category,
    )
