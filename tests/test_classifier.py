import pytest

from backend.services.classifier import classify_text


LABELS = {
    "invoice",
    "receipt",
    "contract",
    "report",
    "letter"
}


@pytest.mark.parametrize(
    "model",
    ["scikit-learn", "optimized", "pytorch", "transformer"]
)
def test_classification_output(model):
    result = classify_text(
        "Invoice 123. Total amount due is $500.",
        model
    )

    assert result["category"] in LABELS
    assert result["model"] == model
    assert 0 <= result["confidence"] <= 1

    probabilities = result["probabilities"]

    assert set(probabilities.keys()) == LABELS

    assert all(
        0 <= value <= 1
        for value in probabilities.values()
    )

    assert sum(probabilities.values()) == pytest.approx(
        1.0, abs=0.0001
    )

    assert result["confidence"] == pytest.approx(
        max(probabilities.values())
    )

    assert result["category"] == max(
        probabilities,
        key=probabilities.get
    )


@pytest.mark.parametrize(
    "text,expected",
    [
        (
            "Invoice 123. Bill to customer. Total due $500. "
            "Payment required within 30 days.",
            "invoice"
        ),
        (
            "Receipt 456. Payment received. Amount paid $200. "
            "Thank you for your purchase.",
            "receipt"
        )
    ]
)
def test_sklearn_sample_predictions(text, expected):
    result = classify_text(text, "scikit-learn")

    assert result["category"] == expected
