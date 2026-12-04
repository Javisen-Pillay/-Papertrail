import torch
import joblib

from neural_network import DocumentClassifier

checkpoint = torch.load(
    "models/pytorch_model.pt",
    map_location="cpu",
    weights_only=True,
)

model = DocumentClassifier(
    checkpoint["input_size"],
    checkpoint["num_classes"],
)

model.load_state_dict(
    checkpoint["model_state_dict"]
)

model.eval()

vectorizer = joblib.load(
    "models/pytorch_vectorizer.joblib"
)

encoder = joblib.load(
    "models/pytorch_encoder.joblib"
)

documents = [
    "Please remit payment of $850 for invoice INV-2027.",
    "Thank you for shopping with us. Your payment was successful.",
    "The parties agree to the following contractual obligations.",
    "Sales increased by 15 percent during the previous quarter.",
    "Dear customer, we appreciate your continued support. Sincerely, management.",
]

features = torch.tensor(
    vectorizer.transform(documents).toarray(),
    dtype=torch.float32,
)

with torch.no_grad():
    probabilities = torch.softmax(
        model(features), dim=1
    )

    confidence, predictions = probabilities.max(dim=1)

labels = encoder.inverse_transform(
    predictions.numpy()
)

for document, label, score in zip(
    documents, labels, confidence
):
    print("\nDocument:", document)
    print("Prediction:", label)
    print(f"Confidence: {score.item():.2%}")
