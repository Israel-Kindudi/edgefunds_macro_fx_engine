from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import pandas as pd
import time
import os

DATA_PATH = "data/processed"
os.makedirs(DATA_PATH, exist_ok=True)

# Macro indicators
INDICATORS = {
    "gdp-growth-rate": "GDP Growth Rate",
    "inflation-rate": "Inflation Rate",
    "interest-rate": "Interest Rate",
    "unemployment-rate": "Unemployment Rate",
    "balance-of-trade": "Balance of Trade"
}

# Headless Chrome setup
options = Options()
options.headless = True
options.add_argument("--disable-gpu")
options.add_argument("--no-sandbox")
driver = webdriver.Chrome(options=options)

def scrape_indicator(slug, indicator_name):
    url = f"https://tradingeconomics.com/country-list/{slug}"
    print(f"Scraping {indicator_name}...")

    driver.get(url)
    time.sleep(3)  # wait for JS to render table

    # find all table rows
    rows = driver.find_elements(By.CSS_SELECTOR, "tbody tr")
    data = []

    for row in rows:
        cols = row.find_elements(By.TAG_NAME, "td")
        if len(cols) >= 4:
            country = cols[0].text.strip()
            
            # Current value
            value_text = cols[1].text.strip().replace("%", "").replace(",", "")
            try:
                value = float(value_text)
            except:
                continue

            # Previous value (new)
            prev_text = cols[2].text.strip().replace("%", "").replace(",", "")
            try:
                prev_value = float(prev_text)
            except:
                prev_value = value  # fallback to current value if missing

            date = cols[3].text.strip()
            
            data.append([country, indicator_name, value, prev_value, date])

    df = pd.DataFrame(data, columns=["Country", "Indicator", "Value", "Previous", "Date"])
    print(f"{indicator_name}: {len(df)} rows")
    return df

def scrape_all():
    all_data = []
    for slug, name in INDICATORS.items():
        df = scrape_indicator(slug, name)
        if df is not None:
            all_data.append(df)
        time.sleep(1)  # light throttle

    if not all_data:
        print("No data scraped.")
        return

    final_df = pd.concat(all_data, ignore_index=True)
    file_path = os.path.join(DATA_PATH, "macro_snapshot.csv")
    final_df.to_csv(file_path, index=False)
    print(f"\nSaved CSV to {file_path}")
    print(f"Total rows: {len(final_df)}")
    return final_df

if __name__ == "__main__":
    scrape_all()
    driver.quit()
