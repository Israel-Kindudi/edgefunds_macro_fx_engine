import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

# ----------------------------
# Config
# ----------------------------
INDICATORS = {
    "gdp-growth-rate": "GDP Growth Rate",
    "inflation-rate": "Inflation Rate",
    "interest-rate": "Interest Rate",
    "unemployment-rate": "Unemployment Rate",
    "balance-of-trade": "Balance of Trade"
}

COUNTRIES = [
    "united-states", "japan", "euro-area", "united-kingdom",
    "australia", "canada", "switzerland", "china", "india",
    "brazil", "mexico", "south-korea", "singapore", "south-africa",
    "turkey", "saudi-arabia", "argentina", "indonesia"
]

OUTPUT_CSV = "data/processed/macro_snapshot.csv"
BASE_URL = "https://tradingeconomics.com/country-list/{indicator}"

# ----------------------------
# Selenium Setup
# ----------------------------
chrome_options = Options()
chrome_options.add_argument("--headless")
chrome_options.add_argument("--disable-gpu")
chrome_options.add_argument("--no-sandbox")
driver = webdriver.Chrome(options=chrome_options)
wait = WebDriverWait(driver, 15)

all_data = []

# ----------------------------
# Scraper Loop
# ----------------------------
for indicator_slug, indicator_name in INDICATORS.items():
    print(f"\nScraping {indicator_name}...")
    url = BASE_URL.format(indicator=indicator_slug)
    driver.get(url)
    time.sleep(2)  # give JS time to start rendering

    try:
        # Wait until at least one row exists
        rows = wait.until(
            lambda d: d.find_elements(By.CSS_SELECTOR, "table.table tr")
        )
        if not rows:
            print(f"No rows found for {indicator_name}")
            continue
    except:
        print(f"Failed to load table for {indicator_name}")
        continue

    for row in rows[1:]:  # skip header
        try:
            cols = row.find_elements(By.TAG_NAME, "td")
            if len(cols) < 3:
                continue  # skip malformed rows

            country_name = cols[0].text.strip()
            country_slug = country_name.lower().replace(" ", "-")
            if country_slug not in COUNTRIES:
                continue

            last = cols[1].text.strip().replace("%", "").replace(",", "")
            prev = cols[2].text.strip().replace("%", "").replace(",", "")
            last = float(last) if last else None
            prev = float(prev) if prev else last

            all_data.append({
                "Country": country_name,
                "Indicator": indicator_name,
                "Value": last,
                "Previous": prev
            })
        except Exception as e:
            print(f"Error parsing row: {e}")

# ----------------------------
# Save CSV
# ----------------------------
df = pd.DataFrame(all_data)
df.to_csv(OUTPUT_CSV, index=False)
print(f"\n✅ Data saved to {OUTPUT_CSV}")

driver.quit()
