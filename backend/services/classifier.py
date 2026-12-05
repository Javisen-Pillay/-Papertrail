from functools import lru_cache

import joblib

LABELS = [
    "contract",
    "invoice",
    "letter",
    "receipt",
    "report",
]

AVAILABLE_MODELS = {
    "scikit-learn": "TF-IDF + Logistic Regression",
    "optimized": "Optimized Logistic Regression",
    "pytorch": "PyTorch Neural Network",
    "transformer": "DistilBERT + LoRA",
}


@lru_cache(maxsize=4)
def load_model(name):

    if name == "scikit-learn":
        return joblib.load(
            "models/sklearn_model.joblib"
        )

    if name == "optimized":
        return joblib.load(
            "models/optimized_sklearn_model.joblib"
        )

    if name == "pytorch":

        import torch
        from ml.neural_network import DocumentClassifier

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

        return model, vectorizer, encoder

    if name == "transformer":

        from transformers import (
            AutoTokenizer,
            AutoModelForSequenceClassification,
        )

        from peft import PeftModel

        tokenizer = AutoTokenizer.from_pretrained(
            "models/transformer"
        )

        base_model = (
            AutoModelForSequenceClassification
            .from_pretrained(
                "distilbert/distilbert-base-uncased",
                num_labels=len(LABELS),
                id2label=dict(enumerate(LABELS)),
                label2id={
                    label: i
                    for i, label in enumerate(LABELS)
                },
            )
        )

        model = PeftModel.from_pretrained(
            base_model,
            "models/transformer",
        )

        model.eval()

        return model, tokenizer

    raise ValueError("Unknown model")


def classify_text(text, name="scikit-learn"):

    loaded = load_model(name)

    if name in ["scikit-learn", "optimized"]:

        probabilities = loaded.predict_proba(
            [text]
        )[0]

        labels = loaded.classes_

    elif name == "pytorch":

        import torch

        model, vectorizer, encoder = loaded

        features = torch.tensor(
            vectorizer.transform([text]).toarray(),
            dtype=torch.float32,
        )

        with torch.no_grad():
            probabilities = torch.softmax(
                model(features), dim=1
            )[0].numpy()

        labels = encoder.classes_

    else:

        import torch

        model, tokenizer = loaded

        inputs = tokenizer(
            text,
            truncation=True,
            max_length=128,
            return_tensors="pt",
        )

        with torch.no_grad():
            probabilities = torch.softmax(
                model(**inputs).logits,
                dim=1,
            )[0].numpy()

        labels = LABELS

    scores = {
        str(label): float(probability)
        for label, probability in zip(
            labels, probabilities
        )
    }

    category = max(scores, key=scores.get)

    return {
        "category": category,
        "confidence": scores[category],
        "probabilities": scores,
        "model": name,
    }
