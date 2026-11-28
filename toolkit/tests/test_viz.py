"""Tests for confidence_cartography.viz — plotting and HTML generation.

Requires the [viz] extra (matplotlib, seaborn).
"""

import pytest

from confidence_cartography import HuggingFaceExtractor

# Try importing viz - skip all tests if matplotlib not available
try:
    from confidence_cartography.viz import (
        plot_confidence_landscape,
        plot_confidence_heatmap,
        generate_confidence_html,
        generate_sentence_confidence_html,
        fig_to_base64,
    )
    import matplotlib
    matplotlib.use("Agg")  # Non-interactive backend for testing
    HAS_VIZ = True
except ImportError:
    HAS_VIZ = False

pytestmark = pytest.mark.skipif(not HAS_VIZ, reason="viz extras not installed")


@pytest.fixture(scope="module")
def extractor():
    ext = HuggingFaceExtractor(model_name="gpt2")
    yield ext
    ext.unload()


@pytest.fixture(scope="module")
def sample_record(extractor):
    return extractor.analyze_text("The sky is blue and the grass is green.")


def test_plot_confidence_landscape(sample_record):
    import matplotlib.pyplot as plt
    fig, ax = plot_confidence_landscape(sample_record)
    assert fig is not None
    assert ax is not None
    plt.close(fig)


def test_plot_confidence_heatmap(sample_record):
    """plot_confidence_heatmap takes a list of records."""
    import matplotlib.pyplot as plt
    fig, ax = plot_confidence_heatmap([sample_record])
    assert fig is not None
    plt.close(fig)


def test_generate_confidence_html(sample_record):
    html = generate_confidence_html(sample_record)
    assert isinstance(html, str)
    assert "<span" in html
    assert "background-color" in html or "background" in html


def test_generate_sentence_confidence_html():
    sentences = [
        {"sentence": "This is confident.", "mean_confidence": 0.9, "flag": None},
        {"sentence": "This is uncertain.", "mean_confidence": 0.2, "flag": "low_model_confidence"},
    ]
    html = generate_sentence_confidence_html(sentences)
    assert isinstance(html, str)
    assert "This is confident." in html
    assert "This is uncertain." in html


def test_fig_to_base64(sample_record):
    import matplotlib.pyplot as plt
    fig, _ = plot_confidence_landscape(sample_record)
    b64 = fig_to_base64(fig)
    assert isinstance(b64, str)
    assert len(b64) > 100  # Should be a non-trivial base64 string
    plt.close(fig)
