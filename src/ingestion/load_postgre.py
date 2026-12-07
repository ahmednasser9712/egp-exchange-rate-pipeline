import json
import logging 
import os 
from pathlib import Path

import psycopg2   # postgres driver for python 
from psycopg2.extras import Json   # wraps a dict so postgres stores it as jsonb
from dotenv import load_dotenv


load_dotenv()


BRONZE_DIR = Path("data/bronze/exchange_rates")

logging.basicConfig(level=logging.INFO , format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)


DDL = """
CREATE SCHEMA IF NOT EXISTS raw;
CREATE TABLE IF NOT EXISTS raw.exchange_rates(
    rate_date     DATE        NOT NULL,
    base_currency  TEXT        NOT NULL,
    payload        JSONB       NOT NULL,
    ingested_at    TIMESTAMPTZ NOT NULL  DEFAULT NOW(),
    PRIMARY KEY (rate_date, base_currency)   
);

"""
# UPSERT i made it cause when the same data is loaded the update it rather than duplicate it 
UPSERT="""
INSERT INTO raw.exchange_rates (rate_date ,base_currency  , payload)
VALUES (%s, %s, %s )
ON CONFLICT (rate_date ,base_currency)
DO UPDATE SET payload = EXCLUDED.payload, ingested_at = now();
"""


def get_connected():
    """Open a connection Using values form .env (never hardcode credentials). """
    return psycopg2.connect(
        host=os.environ["POSTGRES_HOST"],
        port=os.environ["POSTGRES_PORT"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        dbname=os.environ["POSTGRES_DB"],
    )

def main() -> None :
    files = sorted(BRONZE_DIR.glob("*.json"))
    # match all files that end in json 
    if not files :
        raise FileExistsError(f" NO RAW DATA FOUND IN {BRONZE_DIR}")
    # if folder is empty stop  raise error rather than succeding loading empty files (fail loudly) 

    conn=get_connected()
    try:
        with conn:
            with  conn.cursor() as cur : 
                    cur.execute(DDL)
                    for f in files : 
                        base, rate_date = f.stem.split("_")
                        payload = json.loads(f.read_text(encoding="utf-8"))
                        cur.execute(UPSERT, (rate_date, base, Json(payload)))
                        log.info("Loaded %s", f.name)

    finally:
        conn.close()    # alaways close even  if something fails


if __name__ == "__main__":
    main()
