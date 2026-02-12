import requests
import pandas as pd
import os

DATA_PATH = "data/processed"
os.makedirs(DATA_PATH, exist_ok=True)

API_URL = "https://api.tradingeconomics.com/country/{country}?c=guest:guest&format=json"

def fetch_country_data(country_slug):
    # Convert slug to TE format
    country_api = country_slug.replace("-", "%20")

    url = API_URL.format(country=country_api)

    r = requests.get(url)
    if r.status_code != 200:
        print(f"Failed to fetch {country_slug}")
        return None

    data = r.json()
    if not data:
        print(f"No data for {country_slug}")
        return None

    df = pd.DataFrame(data)

    # Keep only relevant columns
df = df[["Category", "LatestValue", "PreviousValue", "LastUpdate"]]

# Rename columns for consistency
df.rename(columns={
    "Category": "Indicator",
    "LatestValue": "Value",
    "PreviousValue": "Previous",
    "LastUpdate": "Date"
}, inplace=True)

    return df

def scrape_all_countries(countries):
    all_data = []
    for country in countries:
        print(f"Fetching {country}...")
        df = fetch_country_data(country)
        if df is not None:
            all_data.append(df)

    if not all_data:
        raise ValueError("No country data fetched")

    df_all = pd.concat(all_data, ignore_index=True)

    df_all.to_csv(os.path.join(DATA_PATH, "forex_indicators_raw.csv"), index=False)

    return df_all

def load_country_data(country_slug):
    file_path = os.path.join(DATA_PATH, "forex_indicators_raw.csv")

    if not os.path.exists(file_path):
        raise ValueError(
            "Data file not found. Run scrape_all_countries() manually first."
        )

    df = pd.read_csv(file_path, parse_dates=["Date"])

    df_country = df[df["Country"] == country_slug]

    if df_country.empty:
        raise ValueError(f"Country {country_slug} not found in data")

    df_pivot = df_country.pivot_table(
        index="Date",
        columns="Indicator",
        values="Value"
    )

    return df_pivot.sort_index()

