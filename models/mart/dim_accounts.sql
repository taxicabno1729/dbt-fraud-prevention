-- Mart: account dimension with activity and fraud summaries.
select
    account_id,
    min(transaction_date) as first_seen_date,
    max(transaction_date) as last_seen_date,
    count(*) as tx_count,
    round(sum(amount), 2) as total_amount,
    round(avg(risk_score), 4) as avg_risk_score,
    round(max(risk_score), 4) as max_risk_score,
    sum(case when is_fraud then 1 else 0 end) as fraud_tx_count
from {{ ref('stg_transactions') }}
group by account_id
