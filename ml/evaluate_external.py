from pathlib import Path

import joblib
import pandas as pd

from sklearn.metrics import accuracy_score, f1_score
from backend.services.document_extractor import extract_document

expected = {
    "01": "invoice",
    "02": "receipt",
    "03": "contract",
    "04": "letter",
    "05": "report",
    "06": "invoice",
    "07": "receipt",
    "08": "contract",
    "09": "letter",
    "10": "report",
}

models = {
    "Baseline V1": "../papertrail-v1-backup/models/sklearn_model.joblib",
    "Optimized V1": "../papertrail-v1-backup/models/optimized_sklearn_model.joblib",
    "Baseline V2": "models/sklearn_model.joblib",
    "Optimized V2": "models/optimized_sklearn_model.joblib",
}

documents = []

for path in sorted(Path("external_tests").rglob("*")):
    if not path.is_file():
        continue

    prefix = path.name[:2]

    if prefix not in expected:
        continue

    print(f"Extracting {path.name}...")

    try:
        text = extract_document(path)

        documents.append({
            "filename": path.name,
            "expected": expected[prefix],
            "text": text,
        })

    except Exception as exc:
        print(f"Extraction failed: {path.name}: {type(exc).__name__}")

if len(documents) != 10:
    raise RuntimeError(
        f"Expected 10 documents, extracted {len(documents)}"
    )

results = []

for name, model_path in models.items():

    model = joblib.load(model_path)

    texts = [doc["text"] for doc in documents]
    labels = [doc["expected"] for doc in documents]

    predictions = model.predict(texts)
    probabilities = model.predict_proba(texts)

    print(f"\n=== {name} ===")

    for doc, prediction, probability in zip(
        documents, predictions, probabilities
    ):
        correct = prediction == doc["expected"]

        results.append({
            "model": name,
            "filename": doc["filename"],
            "expected": doc["expected"],
            "predicted": prediction,
            "confidence": round(float(max(probability)), 4),
            "correct": correct,
        })

        print(
            f"{doc['filename']:30} "
            f"Expected: {doc['expected']:10} "
            f"Predicted: {prediction:10} "
            f"{'PASS' if correct else 'FAIL'}"
        )

    print(f"Accuracy: {accuracy_score(labels, predictions):.2%}")
    print(f"Macro F1: {f1_score(labels, predictions, average='macro', zero_division=0):.4f}")

pd.DataFrame(results).to_csv(
    "models/external_test_results.csv",
    index=False
)

print("\nExternal evaluation completed.")
