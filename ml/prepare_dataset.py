from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

df = pd.read_csv("data/raw/documents.csv")

df = df.dropna(subset=["text", "label", "template_id"])
df["text"] = df["text"].str.strip()
df = df[df["text"] != ""]
df = df.drop_duplicates(subset=["text"]).copy()

splits = {
    "train": [],
    "validation": [],
    "test": [],
}

for label, group in df.groupby("label"):

    templates = sorted(group["template_id"].unique())

    train_ids, remaining_ids = train_test_split(
        templates,
        test_size=0.30,
        random_state=42
    )

    val_ids, test_ids = train_test_split(
        remaining_ids,
        test_size=0.50,
        random_state=42
    )

    splits["train"].append(
        group[group["template_id"].isin(train_ids)]
    )

    splits["validation"].append(
        group[group["template_id"].isin(val_ids)]
    )

    splits["test"].append(
        group[group["template_id"].isin(test_ids)]
    )

splits = {
    name: pd.concat(parts).sample(
        frac=1,
        random_state=42
    ).reset_index(drop=True)
    for name, parts in splits.items()
}

for a, b in [
    ("train", "validation"),
    ("train", "test"),
    ("validation", "test"),
]:
    assert not (
        set(splits[a]["template_id"])
        & set(splits[b]["template_id"])
    )

    assert not (
        set(splits[a]["text"])
        & set(splits[b]["text"])
    )

Path("data/processed").mkdir(parents=True, exist_ok=True)

for name, split in splits.items():
    split.to_csv(
        f"data/processed/{name}.csv",
        index=False
    )

    print(f"\n{name}: {len(split)} documents")
    print("Templates:", split["template_id"].nunique())
    print(split["label"].value_counts())

print("\nDataset preparation completed!")
