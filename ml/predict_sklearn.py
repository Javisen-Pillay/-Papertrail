import joblib

model = joblib.load("models/sklearn_model.joblib")

documents = [
    "Please remit payment of $850 for invoice INV-2027.",
    "Thank you for shopping with us. Your payment was successful.",
    "The parties agree to the following contractual obligations.",
    "Sales increased by 15 percent during the previous quarter.",
    "Dear customer, we appreciate your continued support. Sincerely, management.",
]

for document in documents:
    prediction = model.predict([document])[0]
    probabilities = model.predict_proba([document])[0]
    confidence = max(probabilities)

    print("\nDocument:", document)
    print("Prediction:", prediction)
    print(f"Confidence: {confidence:.2%}")
