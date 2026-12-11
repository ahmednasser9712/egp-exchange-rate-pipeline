select * 
from {{ref('fct_egp_rates')}}
where (foreign_currency = 'USD' and prev_egp_per_unit not between 10 and 200
or abs (daily_change_pct) > 20 