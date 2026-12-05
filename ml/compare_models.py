import json
import pandas as pd

files = [
    "models/sklearn_metrics.json",
    "models/pytorch_metrics.json",
    "models/transformer_metrics.json",
    "models/optimized_metrics.json",
]

results = []

for path in files:
    with open(path) as file:
        results.append(json.load(file))

df = pd.DataFrame(results)

columns = [
    "model",
    "accuracy",
    "precision",
    "recall",
    "f1_score",
    "training_time_seconds",
]

print("\n=== MODEL COMPARISON ===\n")

print(
    df[columns].round(4).to_string(index=False)
)

best = df.loc[df["f1_score"].idxmax()]

print("\nBest validation F1 model:", best["model"])
