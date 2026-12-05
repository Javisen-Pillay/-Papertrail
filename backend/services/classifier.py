from functools import lru_cache
import joblib


@lru_cache(maxsize=1)
def load_model():

    return joblib.load(
        "models/sklearn_model.joblib"
    )


def classify_text(text):

    model = load_model()

    prediction = model.predict([text])[0]

    probabilities = model.predict_proba(
        [text]
    )[0]

    return {
        "category": str(prediction),
        "confidence": float(max(probabilities)),
        "probabilities": {
            str(label): float(probability)
            for label, probability in zip(
                model.classes_,
                probabilities,
            )
        },
        "model": "scikit-learn",
    }
