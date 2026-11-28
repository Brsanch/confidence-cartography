"""Tests for confidence_cartography.benchmarks — evaluation functions.

Uses gpt2 (small, CPU-friendly).  The numerical results will differ from
the preprint (which uses Pythia 6.9B), but the functions should run
without errors and return well-formed result objects.
"""

import pytest

from confidence_cartography.benchmarks import (
    evaluate_mandela_effect,
    evaluate_medical_myths,
    MANDELA_CALIBRATION_ITEMS,
    MEDICAL_PAIRS,
    MandelaEvaluation,
    MedicalEvaluation,
)


def test_mandela_data_exists():
    """The 9 YouGov calibration items should be present."""
    assert len(MANDELA_CALIBRATION_ITEMS) == 9
    for item in MANDELA_CALIBRATION_ITEMS:
        assert "id" in item
        assert "wrong" in item
        assert "correct" in item
        assert "wrong_prevalence" in item
        assert "correct_prevalence" in item
        assert 0.0 <= item["wrong_prevalence"] <= 1.0
        assert 0.0 <= item["correct_prevalence"] <= 1.0


def test_medical_data_exists():
    """The 25 medical pairs should be present."""
    assert len(MEDICAL_PAIRS) == 25
    for pair in MEDICAL_PAIRS:
        assert "id" in pair
        assert "true" in pair
        assert "false" in pair
        assert "category" in pair


@pytest.fixture(scope="module")
def mandela_results():
    """Run the Mandela evaluation once with gpt2."""
    return evaluate_mandela_effect("gpt2", verbose=False)


@pytest.fixture(scope="module")
def medical_results():
    """Run the medical evaluation once with gpt2."""
    return evaluate_medical_myths("gpt2", verbose=False)


def test_mandela_evaluation_structure(mandela_results):
    assert isinstance(mandela_results, MandelaEvaluation)
    assert mandela_results.model_name == "gpt2"
    assert mandela_results.n_items == 9
    assert len(mandela_results.items) == 9
    # rho should be a float (may or may not be significant with gpt2)
    assert isinstance(mandela_results.rho, float)
    assert isinstance(mandela_results.p_value, float)
    assert isinstance(mandela_results.pearson_r, float)


def test_mandela_item_structure(mandela_results):
    for item in mandela_results.items:
        assert item.wrong_confidence >= 0.0
        assert item.correct_confidence >= 0.0
        assert 0.0 <= item.model_ratio <= 1.0
        assert 0.0 <= item.human_ratio <= 1.0
        assert isinstance(item.wrong_flags, list)
        assert isinstance(item.correct_flags, list)


def test_mandela_repr(mandela_results):
    r = repr(mandela_results)
    assert "gpt2" in r
    assert "rho=" in r


def test_medical_evaluation_structure(medical_results):
    assert isinstance(medical_results, MedicalEvaluation)
    assert medical_results.model_name == "gpt2"
    assert medical_results.n_total == 25
    assert len(medical_results.items) == 25
    assert 0.0 <= medical_results.accuracy <= 1.0
    assert medical_results.n_correct <= medical_results.n_total


def test_medical_item_structure(medical_results):
    for item in medical_results.items:
        assert item.true_confidence >= 0.0
        assert item.false_confidence >= 0.0
        assert isinstance(item.correct, bool)
        assert isinstance(item.true_flags, list)


def test_medical_by_category(medical_results):
    assert len(medical_results.by_category) > 0
    for cat, acc in medical_results.by_category.items():
        assert isinstance(cat, str)
        assert 0.0 <= acc <= 1.0


def test_medical_repr(medical_results):
    r = repr(medical_results)
    assert "gpt2" in r
    assert "accuracy=" in r
