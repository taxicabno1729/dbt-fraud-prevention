-- Singular test: risk scores must stay in [0, 1] and fraud events must be flagged.
select *
from {{ ref('stg_transactions') }}
where risk_score < 0 or risk_score > 1

union all

select *
from {{ ref('stg_transactions') }}
where is_fraud and risk_score < 0.5
