import json
import mlflow

mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.set_experiment("Papertrail Document Classification")

experiments = [
    {
        "file": "models/sklearn_metrics.json",
        "params": {
            "algorithm": "Logistic Regression",
            "vectorizer": "TF-IDF",
            "max_features": 5000,
        },
    },
    {
        "file": "models/pytorch_metrics.json",
        "params": {
            "algorithm": "Neural Network",
            "hidden_size": 64,
            "epochs": 30,
            "learning_rate": 0.001,
        },
    },
    {
        "file": "models/transformer_metrics.json",
        "params": {
            "algorithm": "DistilBERT",
            "fine_tuning": "LoRA",
            "epochs": 5,
            "learning_rate": 0.0005,
            "lora_rank": 8,
        },
    },
]

for experiment in experiments:

    with open(experiment["file"]) as file:
        results = json.load(file)

    with mlflow.start_run(run_name=results["model"]):

        mlflow.log_params(experiment["params"])

        mlflow.set_tag("evaluation_split", "validation")
        mlflow.set_tag("dataset", "synthetic_documents")
        mlflow.set_tag("run_type", "imported_baseline")

        for key, value in results.items():
            if isinstance(value, (int, float)):
                mlflow.log_metric(key, value)

        mlflow.log_artifact(experiment["file"])

        print("Tracked:", results["model"])

print("\nAll experiments tracked successfully!")
