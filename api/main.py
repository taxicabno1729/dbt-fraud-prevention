from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Fraud Prevention API", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict to specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "fraud-prevention-api"}


@app.get("/metrics")
def get_metrics():
    # In production, this would query the data warehouse
    return {
        "fraud_events_24h": 1247,
        "flagged_accounts": 89,
        "avg_risk_score": 0.34,
        "high_risk_accounts": 12,
        "model_version": "v1.2.0",
        "last_updated": "2026-12-03T10:00:00Z",
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)