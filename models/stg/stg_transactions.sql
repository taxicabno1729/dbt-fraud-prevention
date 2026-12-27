-- Staging model: clean raw transaction rows with risk bands.
select
    transaction_id,
    account_id,
    cast(amount as double) as amount,
    cast(transaction_date as date) as transaction_date,
    cast(risk_score as double) as risk_score,
    cast(is_fraud as boolean) as is_fraud,
    case
        when cast(risk_score as double) >= {{ var('high_risk_threshold') }} then 'high'
        when cast(risk_score as double) >= {{ var('fraud_threshold') }} then 'medium'
        else 'low'
    end as risk_band
from {{ ref('raw_transactions') }}
where transaction_id is not null
