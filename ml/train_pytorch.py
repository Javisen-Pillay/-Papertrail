from pathlib import Path
import json
import time

import pandas as pd
import joblib
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import LabelEncoder
from sklearn.utils.class_weight import compute_class_weight
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
)

from neural_network import DocumentClassifier

torch.manual_seed(42)

train = pd.read_csv("data/processed/train.csv")
validation = pd.read_csv("data/processed/validation.csv")

vectorizer = TfidfVectorizer(
    max_features=5000,
    ngram_range=(1, 2),
    sublinear_tf=True,
)

X_train = vectorizer.fit_transform(train["text"])
X_val = vectorizer.transform(validation["text"])

encoder = LabelEncoder()

y_train = encoder.fit_transform(train["label"])
y_val = encoder.transform(validation["label"])

X_train = torch.tensor(
    X_train.toarray(), dtype=torch.float32
)

X_val = torch.tensor(
    X_val.toarray(), dtype=torch.float32
)

y_train = torch.tensor(y_train, dtype=torch.long)
y_val = torch.tensor(y_val, dtype=torch.long)

dataset = TensorDataset(X_train, y_train)

loader = DataLoader(
    dataset,
    batch_size=32,
    shuffle=True,
)

model = DocumentClassifier(
    input_size=X_train.shape[1],
    num_classes=len(encoder.classes_),
)

weights = compute_class_weight(
    class_weight="balanced",
    classes=encoder.transform(encoder.classes_),
    y=y_train.numpy(),
)

criterion = nn.CrossEntropyLoss(
    weight=torch.tensor(weights, dtype=torch.float32)
)

optimizer = torch.optim.Adam(
    model.parameters(),
    lr=0.001,
)

epochs = 30
history = []

print("Training PyTorch neural network...")

start = time.perf_counter()

for epoch in range(epochs):

    model.train()
    total_loss = 0

    for features, labels in loader:

        optimizer.zero_grad()

        outputs = model(features)

        loss = criterion(outputs, labels)

        loss.backward()

        optimizer.step()

        total_loss += loss.item()

    average_loss = total_loss / len(loader)

    history.append({
        "epoch": epoch + 1,
        "loss": average_loss,
    })

    if (epoch + 1) % 5 == 0:
        print(
            f"Epoch {epoch + 1}/{epochs} "
            f"- Loss: {average_loss:.4f}"
        )

training_time = time.perf_counter() - start

model.eval()

with torch.no_grad():
    outputs = model(X_val)
    predictions = outputs.argmax(dim=1).numpy()

metrics = {
    "model": "PyTorch Neural Network",
    "evaluation_split": "validation",
    "accuracy": float(
        accuracy_score(y_val.numpy(), predictions)
    ),
    "precision": float(
        precision_score(
            y_val.numpy(), predictions,
            average="macro", zero_division=0
        )
    ),
    "recall": float(
        recall_score(
            y_val.numpy(), predictions,
            average="macro", zero_division=0
        )
    ),
    "f1_score": float(
        f1_score(
            y_val.numpy(), predictions,
            average="macro", zero_division=0
        )
    ),
    "training_time_seconds": round(training_time, 4),
}

print("\n=== MODEL PERFORMANCE ===")

for key, value in metrics.items():
    print(f"{key}: {value}")

print("\n=== CLASSIFICATION REPORT ===")

print(classification_report(
    y_val.numpy(),
    predictions,
    labels=list(range(len(encoder.classes_))),
    target_names=encoder.classes_,
    zero_division=0,
))

Path("models").mkdir(exist_ok=True)

torch.save({
    "model_state_dict": model.state_dict(),
    "input_size": X_train.shape[1],
    "num_classes": len(encoder.classes_),
}, "models/pytorch_model.pt")

joblib.dump(
    vectorizer, "models/pytorch_vectorizer.joblib"
)

joblib.dump(
    encoder, "models/pytorch_encoder.joblib"
)

with open("models/pytorch_metrics.json", "w") as file:
    json.dump(metrics, file, indent=2)

with open("models/pytorch_history.json", "w") as file:
    json.dump(history, file, indent=2)

print("\nPyTorch model saved successfully!")
