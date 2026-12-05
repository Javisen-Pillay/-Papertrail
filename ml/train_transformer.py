from pathlib import Path
import json
import time

import numpy as np
import pandas as pd
import torch

from datasets import Dataset
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
    TrainingArguments,
    Trainer,
    DataCollatorWithPadding,
    set_seed,
)

from peft import LoraConfig, TaskType, get_peft_model

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
)

set_seed(42)

MODEL_NAME = "distilbert/distilbert-base-uncased"

train = pd.read_csv("data/processed/train.csv")
validation = pd.read_csv("data/processed/validation.csv")

labels = sorted(train["label"].unique())

label2id = {
    label: i for i, label in enumerate(labels)
}

id2label = {
    i: label for label, i in label2id.items()
}

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)


def prepare_dataset(df):

    df = df[["text", "label"]].copy()
    df["labels"] = df["label"].map(label2id)
    df = df.drop(columns=["label"])

    dataset = Dataset.from_pandas(
        df, preserve_index=False
    )

    return dataset.map(
        lambda batch: tokenizer(
            batch["text"],
            truncation=True,
            max_length=128,
        ),
        batched=True,
        remove_columns=["text"],
    )


train_dataset = prepare_dataset(train)
val_dataset = prepare_dataset(validation)

model = AutoModelForSequenceClassification.from_pretrained(
    MODEL_NAME,
    num_labels=len(labels),
    label2id=label2id,
    id2label=id2label,
)

lora_config = LoraConfig(
    task_type=TaskType.SEQ_CLS,
    r=8,
    lora_alpha=16,
    lora_dropout=0.1,
    target_modules=["q_lin", "v_lin"],
    bias="none",
)

model = get_peft_model(model, lora_config)

model.print_trainable_parameters()


def compute_metrics(eval_prediction):

    logits, actual = eval_prediction

    predicted = np.argmax(logits, axis=-1)

    return {
        "accuracy": accuracy_score(actual, predicted),
        "precision": precision_score(
            actual, predicted,
            average="macro", zero_division=0
        ),
        "recall": recall_score(
            actual, predicted,
            average="macro", zero_division=0
        ),
        "f1_score": f1_score(
            actual, predicted,
            average="macro", zero_division=0
        ),
    }


training_args = TrainingArguments(
    output_dir="models/transformer_checkpoints",
    num_train_epochs=3,
    per_device_train_batch_size=8,
    per_device_eval_batch_size=8,
    learning_rate=5e-4,
    weight_decay=0.01,
    eval_strategy="epoch",
    save_strategy="no",
    logging_steps=100,
    report_to="none",
    dataloader_pin_memory=False,
    seed=42,
)

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=val_dataset,
    data_collator=DataCollatorWithPadding(tokenizer),
    compute_metrics=compute_metrics,
)

print("Training device:", training_args.device)
print("Starting LoRA fine-tuning...")

start = time.perf_counter()

trainer.train()

training_time = time.perf_counter() - start

results = trainer.evaluate()

metrics = {
    "model": "DistilBERT + LoRA",
    "evaluation_split": "validation",
    "accuracy": float(results["eval_accuracy"]),
    "precision": float(results["eval_precision"]),
    "recall": float(results["eval_recall"]),
    "f1_score": float(results["eval_f1_score"]),
    "training_time_seconds": round(training_time, 4),
}

Path("models").mkdir(exist_ok=True)

model.save_pretrained("models/transformer")
tokenizer.save_pretrained("models/transformer")

with open("models/transformer_metrics.json", "w") as file:
    json.dump(metrics, file, indent=2)

print("\n=== MODEL PERFORMANCE ===")

for key, value in metrics.items():
    print(f"{key}: {value}")

print("\nTransformer model saved successfully!")
