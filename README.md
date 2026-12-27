# dbt Fraud Prevention

A small dbt project for fraud-prevention analytics with a FastAPI `/metrics`
endpoint. It runs **credential-free on DuckDB** from a synthetic seed fixture so
the models, data tests and API can be executed locally and in CI.

> The data in `seeds/raw_transactions.csv` is a small **synthetic fixture**
> (10 transactions, 5 accounts, 4 days). It is not real card or account data.

## Features

- Staging + mart models for transactions, fraud-flagged events and account summaries
- Data-quality tests via dbt schema tests and a singular risk-score test
- FastAPI `/metrics` endpoint that queries the dbt-built DuckDB mart (no hardcoded numbers)
- `pytest` suite that runs `dbt build` and checks the API responses

## Project Structure

```
dbt-fraud-prevention/
├── dbt_project.yml
├── profiles.yml            # local DuckDB profile (no credentials)
├── profiles.yml.example    # DuckDB example + commented warehouse template
├── requirements.txt
├── models/
│   ├── stg/stg_transactions.sql
│   ├── mart/fact_fraud_events.sql
│   ├── mart/dim_accounts.sql
│   └── schema.yml
├── seeds/raw_transactions.csv
├── tests/
│   ├── assert_risk_score_rules.sql
│   └── test_fraud_pipeline.py
├── api/main.py             # FastAPI /health + /metrics
└── Dockerfile
```

## Getting Started

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

dbt build --profiles-dir . --project-dir .   # seeds + models + 16 schema tests + 1 singular test
pytest -q                                     # runs dbt build + API checks
```

`dbt build` writes `target/fraud_prevention.duckdb` (gitignored). The API reads
that file (override with `FRAUD_DB_PATH`).

### Run the FastAPI metrics endpoint

```bash
uvicorn api.main:app --host 0.0.0.0 --port 8000
# GET http://localhost:8000/health
# GET http://localhost:8000/metrics
```

To use a real warehouse, replace the `profiles.yml` output with your adapter
(e.g. Snowflake) and load real data into the source tables.

## Data Model

| Layer | Models | Description |
|-------|--------|-------------|
| Staging | `stg_transactions` | Clean transactions with `risk_band` (low/medium/high) |
| Mart | `fact_fraud_events` | Transactions flagged `is_fraud` |
| Mart | `dim_accounts` | Per-account activity, total amount and fraud counts |

## License

Apache-2.0 — see [LICENSE](LICENSE). Copyright notice in [NOTICE](NOTICE).
