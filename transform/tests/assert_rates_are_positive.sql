-- Fails if any exchange rate is zero or negative (impossible in real life).
select *
from {{ ref('stg_exchange_rates') }}
where rate <= 0