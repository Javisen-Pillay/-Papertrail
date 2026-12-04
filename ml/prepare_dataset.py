from pathlib import Path
import pandas as pd

df = pd.read_csv("data/raw/documents.csv")

print("Original documents:", len(df))
print("Missing values:", df.isnull().sum().sum())
print("Duplicate documents:", df.duplicated(subset=["text"]).sum())

df = df.dropna(subset=["text", "label", "template_id"])
df = df.drop_duplicates(subset=["text"]).copy()

df["text"] = df["text"].str.strip()
df = df[df["text"] != ""]

train = df[df["template_id"].str.endswith("_0")]
validation = df[df["template_id"].str.endswith("_1")]
test = df[df["template_id"].str.endswith("_2")]

assert not set(train["template_id"]) & set(test["template_id"])
assert not set(train["template_id"]) & set(validation["template_id"])
assert not set(validation["template_id"]) & set(test["template_id"])

Path("data/processed").mkdir(parents=True, exist_ok=True)

for name, split in [
    ("train", train),
    ("validation", validation),
    ("test", test),
]:
    split.to_csv(f"data/processed/{name}.csv", index=False)
    print(f"\n{name}: {len(split)} documents")
    print(split["label"].value_counts())

print("\nDataset preparation completed!")
