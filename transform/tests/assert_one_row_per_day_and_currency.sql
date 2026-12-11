select rate_date, foreign_currency, count(*) as n
from {{ ref('fct_egp_rates') }}
group by rate_date, foreign_currency
having count(*) > 1