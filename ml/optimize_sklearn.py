import json
import time

import pandas as pd
import optuna
import joblib
import mlflow

from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
)

train = pd.read_csv("data/processed/train.csv")
validation = pd.read_csv("data/processed/validation.csv")

mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.set_experiment("Papertrail Hyperparameter Optimization")


def build_model(params):

    return Pipeline([
        ("tfidf", TfidfVectorizer(
            max_features=params["max_features"],
            ngram_range=(1, params["ngram_max"]),
            sublinear_tf=True,
        )),
        ("classifier", LogisticRegression(
            C=params["C"],
            max_iter=1000,
            class_weight="balanced",
            random_state=42,
        )),
    ])


def objective(trial):

    params = {
        "C": trial.suggest_float(
            "C", 0.01, 100, log=True
        ),
        "max_features": trial.suggest_categorical(
            "max_features", [1000, 3000, 5000]
        ),
        "ngram_max": trial.suggest_int(
            "ngram_max", 1, 2
        ),
    }

    model = build_model(params)

    with mlflow.start_run(
        run_name=f"Trial {trial.number}"
    ):

        mlflow.log_params(params)

        model.fit(train["text"], train["label"])

        predictions = model.predict(validation["text"])

        score = f1_score(
            validation["label"],
            predictions,
            average="macro",
            zero_division=0,
        )

        mlflow.log_metric("f1_score", score)

        mlflow.log_metric(
            "accuracy",
            accuracy_score(
                validation["label"], predictions
            ),
        )

    return score


study = optuna.create_study(
    direction="maximize",
    sampler=optuna.samplers.TPESampler(seed=42),
)

study.optimize(objective, n_trials=15)

print("\n=== OPTIMIZATION RESULTS ===")
print("Best parameters:", study.best_params)
print("Best validation F1:", study.best_value)

model = build_model(study.best_params)

start = time.perf_counter()
model.fit(train["text"], train["label"])
training_time = time.perf_counter() - start

predictions = model.predict(validation["text"])

metrics = {
    "model": "Optimized Logistic Regression",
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

joblib.dump(
    model, "models/optimized_sklearn_model.joblib"
)

with open("models/optimized_metrics.json", "w") as file:
    json.dump(metrics, file, indent=2)

with open("models/best_parameters.json", "w") as file:
    json.dump(study.best_params, file, indent=2)

print("\nOptimized model saved successfully!")
