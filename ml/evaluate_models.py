import json
import time
from pathlib import Path

import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)

from backend.services.classifier import classify_text


MODELS = {
    "scikit-learn": "TF-IDF + Logistic Regression",
    "optimized": "Optimized Logistic Regression",
    "pytorch": "PyTorch Neural Network",
    "transformer": "DistilBERT + LoRA"
}

LABELS = [
    "contract",
    "invoice",
    "letter",
    "receipt",
    "report"
]


def main():
    dataset = pd.read_csv("data/processed/test.csv")

    texts = dataset["text"].tolist()
    actual = dataset["label"].tolist()

    results = []

    print(f"Test documents: {len(dataset)}")
    print(dataset["label"].value_counts())

    for model_id, model_name in MODELS.items():

        print("\n" + "=" * 60)
        print(f"Evaluating: {model_name}")
        print("=" * 60)

        # Warm up the model before measuring inference time.
        classify_text(texts[0], model_id)

        start = time.perf_counter()

        predictions = [
            classify_text(text, model_id)["category"]
            for text in texts
        ]

        elapsed = time.perf_counter() - start

        metrics = {
            "id": model_id,
            "model": model_name,
            "evaluation_split": "test",
            "test_samples": len(texts),
            "accuracy": accuracy_score(actual, predictions),
            "precision": precision_score(
                actual, predictions,
                average="macro",
                zero_division=0
            ),
            "recall": recall_score(
                actual, predictions,
                average="macro",
                zero_division=0
            ),
            "f1_score": f1_score(
                actual, predictions,
                average="macro",
                zero_division=0
            ),
            "inference_time_seconds": round(elapsed, 4),
            "average_inference_ms": round(
                elapsed / len(texts) * 1000, 4
            ),
            "labels": LABELS,
            "confusion_matrix": confusion_matrix(
                actual,
                predictions,
                labels=LABELS
            ).tolist()
        }

        results.append(metrics)

        print(classification_report(
            actual,
            predictions,
            labels=LABELS,
            zero_division=0
        ))

        print("Confusion matrix:")
        print(metrics["confusion_matrix"])

    output = Path("models/test_metrics.json")

    output.write_text(
        json.dumps(results, indent=2)
    )

    summary = pd.DataFrame(results)

    columns = [
        "model",
        "accuracy",
        "precision",
        "recall",
        "f1_score",
        "average_inference_ms"
    ]

    print("\nFINAL TEST RESULTS")
    print(summary[columns].round(4).to_string(index=False))

    print(f"\nResults saved to {output}")


if __name__ == "__main__":
    main()
