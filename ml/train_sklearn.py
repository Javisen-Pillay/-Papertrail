from pathlib import Path
import json
import time

import pandas as pd
import joblib

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix,
)

train = pd.read_csv("data/processed/train.csv")
validation = pd.read_csv("data/processed/validation.csv")

model = Pipeline([
    ("tfidf", TfidfVectorizer(
        ngram_range=(1, 2),
        max_features=5000,
        sublinear_tf=True,
    )),
    ("classifier", LogisticRegression(
        max_iter=1000,
        class_weight="balanced",
        random_state=42,
    )),
])

print("Training Scikit-learn model...")

start = time.perf_counter()

model.fit(train["text"], train["label"])

training_time = time.perf_counter() - start

predictions = model.predict(validation["text"])

metrics = {
    "model": "TF-IDF + Logistic Regression",
    "evaluation_split": "validation",
    "accuracy": float(accuracy_score(
        validation["label"], predictions
    )),
    "precision": float(precision_score(
        validation["label"], predictions,
        average="macro", zero_division=0
    )),
    "recall": float(recall_score(
        validation["label"], predictions,
        average="macro", zero_division=0
    )),
    "f1_score": float(f1_score(
        validation["label"], predictions,
        average="macro", zero_division=0
    )),
    "training_time_seconds": round(training_time, 4),
}

print("\n=== MODEL PERFORMANCE ===")

for key, value in metrics.items():
    print(f"{key}: {value}")

print("\n=== CLASSIFICATION REPORT ===")
print(classification_report(
    validation["label"], predictions,
    zero_division=0
))

print("\n=== CONFUSION MATRIX ===")
print(confusion_matrix(
    validation["label"], predictions,
    labels=model.classes_
))

Path("models").mkdir(exist_ok=True)

joblib.dump(model, "models/sklearn_model.joblib")

with open("models/sklearn_metrics.json", "w") as file:
    json.dump(metrics, file, indent=2)

print("\nModel and metrics saved successfully!")
