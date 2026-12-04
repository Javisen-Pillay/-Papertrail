from pathlib import Path
import random
import pandas as pd
import numpy as np

random.seed(42)
rng = np.random.default_rng(42)

companies = [
    "Nova Technologies",
    "Maple Consulting",
    "Atlas Solutions",
    "Horizon Systems",
    "Vertex Digital",
    "Pacific Services",
    "Summit Group",
    "Oakwood Industries",
]

services = [
    "software development",
    "technical support",
    "business consulting",
    "data analysis",
    "website maintenance",
    "cloud services",
]

templates = {
    "invoice": [
        "Invoice {number}. Bill to {company}. "
        "Services: {service}. Total due: ${amount}. "
        "Payment required within 30 days.",

        "Billing statement for {company}. "
        "Invoice reference {number}. "
        "Outstanding balance ${amount} for {service}.",

        "{company} requests payment of ${amount} "
        "for completed {service}. "
        "Invoice number {number}.",
    ],

    "receipt": [
        "Receipt {number}. Payment received from "
        "{company}. Amount paid: ${amount}. "
        "Thank you for your purchase.",

        "Transaction confirmation {number}. "
        "{company} paid ${amount}. "
        "Payment method: credit card.",

        "Purchase receipt for {service}. "
        "Customer: {company}. "
        "Total paid: ${amount}. Transaction complete.",
    ],

    "contract": [
        "Service agreement between {company} "
        "and the client for {service}. "
        "Both parties accept the terms and conditions.",

        "Contract reference {number}. "
        "{company} agrees to provide {service} "
        "for an agreed fee of ${amount}.",

        "This agreement establishes the obligations "
        "of {company} regarding {service}. "
        "Termination requires written notice.",
    ],

    "report": [
        "Quarterly performance report for {company}. "
        "Revenue reached ${amount}. "
        "Operational efficiency improved this quarter.",

        "Business analysis report for {company}. "
        "Key findings include improved productivity "
        "and increased customer satisfaction.",

        "Annual report: {company}. "
        "Financial results and operational metrics "
        "indicate positive business growth.",
    ],

    "letter": [
        "Dear {company}, we are writing regarding "
        "your recent request for {service}. "
        "Kind regards, the management team.",

        "To whom it may concern, please accept "
        "this formal correspondence regarding "
        "{company}. Yours sincerely.",

        "Dear representative of {company}, "
        "thank you for your recent communication. "
        "We look forward to your response.",
    ],
}

records = []

for label, examples in templates.items():
    for _ in range(200):
        template_id = random.randrange(len(examples))

        text = examples[template_id].format(
            company=random.choice(companies),
            service=random.choice(services),
            number=int(rng.integers(1000, 9999)),
            amount=int(rng.integers(100, 50000)),
        )

        records.append({
            "text": text,
            "label": label,
            "template_id": f"{label}_{template_id}",
        })

df = pd.DataFrame(records)

df = df.sample(
    frac=1,
    random_state=42
).reset_index(drop=True)

Path("data/raw").mkdir(parents=True, exist_ok=True)

df.to_csv("data/raw/documents.csv", index=False)

print("Dataset created successfully!")
print(f"Total documents: {len(df)}")
print("\nCategory distribution:")
print(df["label"].value_counts())
