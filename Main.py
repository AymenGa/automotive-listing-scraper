import undetected_chromedriver as uc
from bs4 import BeautifulSoup
import pandas as pd
import time
import json
import re

driver = uc.Chrome()
driver.get("https://www.cars.com/shopping/results/?stock_type=used&zip=10001&maximum_distance=9999&sort=best_match_desc&page=1")
time.sleep(5)

soup = BeautifulSoup(driver.page_source, 'html.parser')
cards = soup.find_all('spark-card')

print(f"Found {len(cards)} cars")

data = []

for card in cards:
    # Get all data from JSON
    vehicle_json = card.get('data-vehicle-details')
    if not vehicle_json:
        continue
    
    vehicle = json.loads(vehicle_json)
    
    year = vehicle.get('year', 'N/A')
    make = vehicle.get('make', 'N/A')
    model = vehicle.get('model', 'N/A')
    mileage = vehicle.get('mileage', 'N/A')

    # Location from footer specifically
# Location from footer specifically
    location = 'N/A'
    footer = card.find('div', slot='footer')
    if footer:
        span = footer.find('span')
        if span:
            location = span.text.strip()
            # Remove distance "(398 mi)"
            location = re.sub(r'\s*\(\d+[\d,]*\s*mi\)', '', location).strip()

    # Color from image alt
    img_tag = card.find('img')
    color = 'N/A'
    if img_tag and img_tag.get('alt'):
        alt = img_tag['alt']
        match = re.match(r'^(.*?)\s+\d{4}', alt)
        if match:
            color = match.group(1).strip()

    data.append([year, make, model, mileage, location, color])

df = pd.DataFrame(data, columns=['Year', 'Make', 'Model', 'Mileage', 'Location', 'Color'])
print(df)

driver.quit()