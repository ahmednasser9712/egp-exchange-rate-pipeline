-- Our base is USD, so EGP per EUR is a *cross rate*: (EGP per USD) / (EUR per USD).
with usd_rates as (
    select
        rate_date,
        max(rate) filter (where target_currency = 'EGP') as usd_to_egp,
        max(rate) filter (where target_currency = 'EUR') as usd_to_eur,
        max(rate) filter (where target_currency = 'SAR') as usd_to_sar
    from {{ ref('stg_exchange_rates') }}             -- ref() = depend on another model
    where base_currency = 'USD'
    group by rate_date
),

egp_per_unit as (
    select rate_date, 'USD' as foreign_currency, usd_to_egp                as egp_per_unit from usd_rates
    union all
    select rate_date, 'EUR',                     usd_to_egp / usd_to_eur                   from usd_rates
    union all
    select rate_date, 'SAR',                     usd_to_egp / usd_to_sar                   from usd_rates
),

with_prev as (
    select
        *,
        lag(egp_per_unit) over (
            partition by foreign_currency order by rate_date
        ) as prev_egp_per_unit                       -- yesterday's value, same currency
    from egp_per_unit
)

select
    rate_date,
    foreign_currency,
    round(egp_per_unit, 4)                                           as egp_per_unit,
    round(egp_per_unit - prev_egp_per_unit, 4)                       as daily_change,
    round((egp_per_unit - prev_egp_per_unit)
          / nullif(prev_egp_per_unit, 0) * 100, 4)                   as daily_change_pct
from with_prev