-- Mart: fraud-flagged events (one row per transaction marked is_fraud).
select
    transaction_id,
    account_id,
    amount,
    transaction_date,
    risk_score,
    risk_band
from {{ ref('stg_transactions') }}
where is_fraud = true
