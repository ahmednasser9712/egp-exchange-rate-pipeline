# FX Pipeline

A data engineering project that tracks EGP exchange rates (vs USD, EUR, SAR).

## Architecture
API -> raw JSON (bronze) -> Postgres `raw` schema -> dbt staging -> dbt marts

## Stack
Python, Docker, PostgreSQL, dbt

## How to run
1. `docker compose up -d`
2. `python src/ingestion/api_extractor.py`
3. `python src/ingestion/load_to_postgres.py`
4. `cd transform && dbt run`

## Data source
Exchange rates by [ExchangeRate-API](https://www.exchangerate-api.com).