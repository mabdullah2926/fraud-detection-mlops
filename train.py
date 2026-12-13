import joblib
import mlflow
import mlflow.sklearn
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split


def generate_fraud_data(n_samples: int = 5000, random_state: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(random_state)
    amount = rng.exponential(scale=85.0, size=n_samples)
    hour = rng.integers(0, 24, size=n_samples)
    tx_count_1h = rng.poisson(lam=1.8, size=n_samples)
    distance_from_home = rng.exponential(scale=12.0, size=n_samples)
    foreign_tx = rng.binomial(n=1, p=0.12, size=n_samples)

    risk_score = (
        0.015 * amount
        + 0.45 * tx_count_1h
        + 0.03 * distance_from_home
        + 1.35 * foreign_tx
        + np.where((hour < 5) | (hour > 22), 1.1, 0.0)
        + rng.normal(0, 1.0, size=n_samples)
    )
    is_fraud = (risk_score > 6.2).astype(int)

    return pd.DataFrame(
        {
            "amount": amount,
            "hour": hour,
            "tx_count_1h": tx_count_1h,
            "distance_from_home": distance_from_home,
            "foreign_tx": foreign_tx,
            "is_fraud": is_fraud,
        }
    )


def main():
    mlflow.set_tracking_uri("sqlite:///mlflow.db")
    mlflow.set_experiment("fraud-detection-rf")

    df = generate_fraud_data()
    X = df.drop(columns=["is_fraud"])
    y = df["is_fraud"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    n_estimators = 120
    max_depth = 10

    with mlflow.start_run(run_name="rf_fraud_baseline"):
        model = RandomForestClassifier(
            n_estimators=n_estimators,
            max_depth=max_depth,
            random_state=42,
            class_weight="balanced",
        )
        model.fit(X_train, y_train)

        preds = model.predict(X_test)
        acc = accuracy_score(y_test, preds)
        prec = precision_score(y_test, preds, zero_division=0)
        rec = recall_score(y_test, preds, zero_division=0)
        f1 = f1_score(y_test, preds, zero_division=0)

        mlflow.log_param("n_estimators", n_estimators)
        mlflow.log_param("max_depth", max_depth)
        mlflow.log_param("model_type", "RandomForestClassifier")

        mlflow.log_metric("accuracy", acc)
        mlflow.log_metric("precision", prec)
        mlflow.log_metric("recall", rec)
        mlflow.log_metric("f1_score", f1)

        mlflow.sklearn.log_model(
            sk_model=model,
            name="fraud_rf_model",
            registered_model_name="FraudDetectionRFModel",
            serialization_format="pickle",
        )

        joblib.dump(model, "model.joblib")
        print(
            f"Training complete | Accuracy: {acc:.4f} | Precision: {prec:.4f} | "
            f"Recall: {rec:.4f} | F1: {f1:.4f}"
        )


if __name__ == "__main__":
    main()
