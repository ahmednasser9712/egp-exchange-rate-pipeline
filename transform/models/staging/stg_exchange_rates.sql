-- One row per (date, base currency, target currency) instead of one JSON blob per day.
with source as (
    select rate_date, base_currency, payload, ingested_at
    from {{ source('raw', 'exchange_rates') }}      -- dbt fills in the real table name here
),

unpacked as (
    select
        s.rate_date,
        s.base_currency,
        r.key            as target_currency,         -- e.g. 'EGP'
        r.value::numeric as rate,                    -- text -> number
        s.ingested_at
    from source s,
         lateral jsonb_each_text(s.payload -> 'rates') as r(key, value)
         -- jsonb_each_text turns {"EGP": 53.9, "EUR": 0.85, ...} into one row per pair
)

select * from unpacked  