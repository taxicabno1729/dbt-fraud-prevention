# dbt Fraud Prevention

dbt project for fraud prevention analytics using public datasets (e.g., Kaggle Credit Card Fraud Detection, synthetic AML transactions).

## Features

- Incremental models for raw transactions, flagged accounts, risk scores
- Data quality tests via dbt tests (schema, uniqueness, referential integrity)
- FastAPI `/metrics` endpoint exposing fraud detection metrics
- dbt docs for documentation generation

## Project Structure

```
dbt-fraud-prevention/
├── dbt_project.yml         # Project configuration
├── profiles.yml.example    # Profile template
├── README.md               # This file
├── requirements.txt        # Python dependencies
├── models/
│   ├── stg/                # Staging models (raw → clean)
│   ├── mart/               # Mart/analytics models
│   └── schema.yml          # Model schema definitions + tests
├── analyses/               # Ad-hoc SQL analyses
├── macros/                 # Custom dbt macros
├── tests/                  # Generic tests
├── snapshots/              # Slowly changing dimensions
├── api/
│   └── main.py             # FastAPI /metrics endpoint
└── docker/
    └── Dockerfile          # Container build
```

## Getting Started

### Prerequisites

- Python 3.10+
- dbt-core >= 1.8
- dbt-snowflake / dbt-bigquery / dbt-postgres >= 1.8
- Warehouse credentials (Snowflake, BigQuery, or Postgres)

### Install

```bash
pip install -r requirements.txt
```

### Configure

```bash
cp profiles.yml.example ~/.dbt/profiles.yml
# Edit ~/.dbt/profiles.yml with your warehouse credentials
```

### Run dbt

```bash
dbt debug           # Validate connection
dbt build           # Run models + tests
dbt docs generate   # Generate documentation
dbt docs serve      # Serve docs locally
```

### Run FastAPI metrics endpoint

```bash
cd api && uvicorn main:app --host 0.0.0.0 --port 8000
# GET http://localhost:8000/metrics
```

## Data Model

| Layer | Models | Description |
|-------|--------|-------------|
| Staging | `stg_transactions` | Raw transaction data with derived features |
| Mart | `fact_fraud_events`, `dim_accounts` | Aggregated fraud analytics |

## Lessons Learned

- Incremental models with partition keys (e.g., `transaction_date`) prevent double-counting and speed up runs.
- dbt tests (schema, uniqueness, referential integrity) catch data quality issues before production deployment.
- Exposing metrics via FastAPI enables real-time monitoring dashboards for fraud teams.
- dbt docs provides a single source of truth for data consumers and auditors.

## License

MIT