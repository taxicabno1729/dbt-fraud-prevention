"""End-to-end tests: run `dbt build`, check marts and the FastAPI /metrics endpoint."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import duckdb
import pytest
from fastapi.testclient import TestClient

from api.main import app

ROOT = Path(__file__).resolve().parents[1]


def _dbt_executable() -> str:
    candidate = Path(sys.executable).parent / "dbt"
    if candidate.exists():
        return str(candidate)
    found = shutil.which("dbt")
    if not found:
        pytest.skip("dbt executable not installed")
    return found


@pytest.fixture(scope="module")
def built_db():
    """Run dbt build (seeds, models and data tests) into the project target."""
    proc = subprocess.run(
        [
            _dbt_executable(),
            "build",
            "--profiles-dir",
            str(ROOT),
            "--project-dir",
            str(ROOT),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, (proc.stdout + proc.stderr)[-3000:]
    db_path = ROOT / "target" / "fraud_prevention.duckdb"
    assert db_path.exists()
    return db_path


@pytest.fixture()
def client(built_db, monkeypatch):
    monkeypatch.setenv("FRAUD_DB_PATH", str(built_db))
    return TestClient(app)


def test_dbt_build_expected_row_counts(built_db):
    con = duckdb.connect(str(built_db), read_only=True)
    try:
        assert con.execute("select count(*) from main.stg_transactions").fetchone()[0] == 10
        assert con.execute("select count(*) from main.fact_fraud_events").fetchone()[0] == 3
        assert con.execute("select count(*) from main.dim_accounts").fetchone()[0] == 5
    finally:
        con.close()


def test_risk_band_assignment(built_db):
    con = duckdb.connect(str(built_db), read_only=True)
    try:
        rows = dict(
            con.execute(
                "select transaction_id, risk_band from main.stg_transactions"
            ).fetchall()
        )
    finally:
        con.close()
    assert rows["TX002"] == "high"
    assert rows["TX005"] == "high"
    assert rows["TX007"] == "high"
    assert rows["TX004"] == "medium"
    assert rows["TX009"] == "low"


def test_dim_accounts_aggregates(built_db):
    con = duckdb.connect(str(built_db), read_only=True)
    try:
        row = con.execute(
            "select tx_count, total_amount, fraud_tx_count from main.dim_accounts "
            "where account_id = 'ACC002'"
        ).fetchone()
    finally:
        con.close()
    assert row == (2, 12300.0, 2)


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_metrics_computed_from_duckdb(client):
    resp = client.get("/metrics")
    assert resp.status_code == 200
    body = resp.json()
    assert body["transaction_count"] == 10
    assert body["fraud_events"] == 3
    assert body["flagged_accounts"] == 2
    assert body["avg_risk_score"] == pytest.approx(0.424)
    assert body["high_risk_accounts"] == 2
    assert body["last_transaction_date"] == "2026-03-04"


def test_metrics_returns_503_when_db_missing(monkeypatch):
    monkeypatch.setenv("FRAUD_DB_PATH", "/tmp/does-not-exist-fraud.duckdb")
    resp = TestClient(app).get("/metrics")
    assert resp.status_code == 503
    assert "database not found" in resp.json()["detail"]
