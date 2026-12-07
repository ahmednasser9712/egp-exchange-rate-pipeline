import json 
from datetime import datetime, timezone
from pathlib import Path
import requests 
import logging


# THE ELT METHOD 

# the api address base  placeholder we fill it later 
api_url = "https://open.er-api.com/v6/latest/{base}"

# the base currncy that we measure al other currency against 
base_currency = "USD"

#where raw files are saved
BRONZE_DIR = Path("data/bronze/exchange_rates")

# configure logg format   (TIME , LEVEL , MASSAGE)
logging.basicConfig(level=logging.INFO , format="%(asctime)s , %(levelname)s , %(message)s")

log = logging.getLogger(__name__)


# function to capture the currency it only takes str like "USD OR EUR " and return dict like 
# {"USD" : 53 , "EUR": 62}   

# extract the data
def fetch_rates(base:str) -> dict : 
    # call the api and fail loudly if any thing gone wrong 
    responses= requests.get(api_url.format(base= base) , timeout=30  )
    # sends the format and swaps base for the in the url exx : usd ,
    # if the server doesnt reply within 30sec raise an error 
    responses.raise_for_status()
    # converts the json file the server returns into dict
    payload = responses.json()

    if payload.get("result") !="success":
        raise ValueError(f"API RETURNED AN ERROR: {payload}")

    return payload








# load the data 

def save_data(payload : dict  , base:str) -> Path : 
    # takes the dataload and the currency and return the path of the saved file
    rate_date = datetime.fromtimestamp(
        payload["time_last_update_unix"], tz=timezone.utc
    ).date()

    BRONZE_DIR.mkdir(parents=True , exist_ok=True)
    Path_file = BRONZE_DIR / f"{base}_{rate_date}.json"
    # Result example: data/bronze/exchange_rates/USD_2026-12-07.json

    Path_file.write_text(json.dumps(payload , indent=2) , encoding="utf-8")
    # write_text writes it to the file, overwriting if the file already exists
    # That's why running the script twice on the same day doesn't create two files

    return Path






def main() -> None : 

    log.info("Fetching %s rates .... " , base_currency)
    #Extract the data
    payload = fetch_rates(base_currency)
    #load the data into bronze 
    path=save_data(payload , base_currency)

    # success  massage with file location
    log.info("saved raw data to %s " ,path)



if __name__ == "__main__":
    main()









