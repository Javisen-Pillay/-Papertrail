import torch

from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
)

from peft import PeftModel

MODEL_NAME = "distilbert/distilbert-base-uncased"
MODEL_PATH = "models/transformer"

labels = [
    "contract",
    "invoice",
    "letter",
    "receipt",
    "report",
]

label2id = {
    label: i for i, label in enumerate(labels)
}

id2label = {
    i: label for i, label in enumerate(labels)
}

tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)

base_model = AutoModelForSequenceClassification.from_pretrained(
    MODEL_NAME,
    num_labels=len(labels),
    label2id=label2id,
    id2label=id2label,
)

model = PeftModel.from_pretrained(
    base_model,
    MODEL_PATH,
)

model.eval()

documents = [
    "Please remit payment of $850 for invoice INV-2027.",
    "Thank you for shopping with us. Your payment was successful.",
    "The parties agree to the following contractual obligations.",
    "Sales increased by 15 percent during the previous quarter.",
    "Dear customer, we appreciate your continued support. Sincerely, management.",
]

inputs = tokenizer(
    documents,
    padding=True,
    truncation=True,
    max_length=128,
    return_tensors="pt",
)

with torch.no_grad():
    outputs = model(**inputs)

    probabilities = torch.softmax(
        outputs.logits, dim=1
    )

    confidence, predictions = probabilities.max(dim=1)

for document, prediction, score in zip(
    documents, predictions, confidence
):
    label = id2label[prediction.item()]

    print("\nDocument:", document)
    print("Prediction:", label)
    print(f"Confidence: {score.item():.2%}")
