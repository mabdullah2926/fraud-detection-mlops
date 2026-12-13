import time
import joblib
import numpy as np
from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from pydantic import BaseModel, Field

MODEL_PATH = "model.joblib"

app = FastAPI(
    title="Real-Time Fraud Detection API",
    version="1.0.0",
    description="Random Forest fraud prediction service with Prometheus metrics",
)

REQUEST_COUNT = Counter(
    "fraud_api_requests_total",
    "Total fraud prediction requests",
    ["prediction_label"],
)
REQUEST_LATENCY = Histogram(
    "fraud_api_request_latency_seconds",
    "Latency of fraud prediction requests in seconds",
)


class TransactionRequest(BaseModel):
    amount: float = Field(..., ge=0, description="Transaction amount")
    hour: int = Field(..., ge=0, le=23, description="Hour of day (0-23)")
    tx_count_1h: int = Field(..., ge=0, description="Transactions in past 1 hour")
    distance_from_home: float = Field(..., ge=0, description="Distance from home")
    foreign_tx: int = Field(..., ge=0, le=1, description="Foreign transaction flag (0 or 1)")


try:
    model = joblib.load(MODEL_PATH)
except Exception as exc:
    raise RuntimeError(f"Failed to load model from {MODEL_PATH}: {exc}") from exc


@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": model is not None}


@app.post("/predict")
def predict_fraud(tx: TransactionRequest):
    start_time = time.perf_counter()
    try:
        features = np.array(
            [[tx.amount, tx.hour, tx.tx_count_1h, tx.distance_from_home, tx.foreign_tx]],
            dtype=float,
        )
        pred = int(model.predict(features)[0])
        proba = float(model.predict_proba(features)[0][1])
        label = "Fraudulent" if pred == 1 else "Legitimate"

        REQUEST_COUNT.labels(prediction_label=label).inc()
        REQUEST_LATENCY.observe(time.perf_counter() - start_time)

        return {
            "is_fraud": pred,
            "prediction": label,
            "fraud_probability": round(proba, 4),
        }
    except Exception as exc:
        REQUEST_LATENCY.observe(time.perf_counter() - start_time)
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.get("/metrics")
def metrics():
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)
