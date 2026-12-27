"""Fraud Prevention API — metrics computed from the dbt-built DuckDB mart."""

from __future__ import annotations

import os
from pathlib import Path

import duckdb
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB_PATH = ROOT / "target" / "fraud_prevention.duckdb"

app = FastAPI(title="Fraud Prevention API", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501"],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)


class FraudMetrics(BaseModel):
    transaction_count: int
    fraud_events: int
    flagged_accounts: int
    avg_risk_score: float
    high_risk_accounts: int
    last_transaction_date: str | None
    model_version: str = "1.0.0"


def _db_path() -> Path:
    return Path(os.environ.get("FRAUD_DB_PATH", DEFAULT_DB_PATH))


def get_metrics() -> FraudMetrics:
    db_path = _db_path()
    if not db_path.exists():
        raise HTTPException(
            status_code=503,
            detail=(
                f"database not found: {db_path}. "
                "Run `dbt build --profiles-dir .` first or set FRAUD_DB_PATH."
            ),
        )
    con = duckdb.connect(str(db_path), read_only=True)
    try:
        row = con.execute(
            """
            select
                (select count(*) from main.stg_transactions) as transaction_count,
                (select count(*) from main.fact_fraud_events) as fraud_events,
                (select count(distinct account_id) from main.fact_fraud_events) as flagged_accounts,
                (select coalesce(round(avg(risk_score), 4), 0) from main.stg_transactions) as avg_risk_score,
                (select count(distinct account_id) from main.stg_transactions where risk_band = 'high') as high_risk_accounts,
                (select cast(max(transaction_date) as varchar) from main.stg_transactions) as last_transaction_date
            """
        ).fetchone()
    finally:
        con.close()
    return FraudMetrics(
        transaction_count=int(row[0]),
        fraud_events=int(row[1]),
        flagged_accounts=int(row[2]),
        avg_risk_score=float(row[3]),
        high_risk_accounts=int(row[4]),
        last_transaction_date=str(row[5]) if row[5] is not None else None,
    )


@app.get("/health")
def health_check() -> dict:
    return {"status": "ok", "service": "fraud-prevention-api"}


@app.get("/metrics", response_model=FraudMetrics)
def metrics() -> FraudMetrics:
    return get_metrics()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
