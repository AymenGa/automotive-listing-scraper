import undetected_chromedriver as uc
from bs4 import BeautifulSoup
import pandas as pd
import time
import json
import re

states = {
    "Alabama": "35004",
    "Alaska": "99501",
    "Arizona": "85001",
    "Arkansas": "72201",
    "California": "90001",
    "Colorado": "80201",
    "Connecticut": "06101",
    "Delaware": "19901",
    "Florida": "33101",
    "Georgia": "30301",
    "Hawaii": "96801",
    "Idaho": "83701",
    "Illinois": "60601",
    "Indiana": "46201",
    "Iowa": "50301",
    "Kansas": "66101",
    "Kentucky": "40201",
    "Louisiana": "70112",
    "Maine": "04101",
    "Maryland": "21201",
    "Massachusetts": "02108",
    "Michigan": "48201",
    "Minnesota": "55401",
    "Mississippi": "39201",
    "Missouri": "63101",
    "Montana": "59601",
    "Nebraska": "68501",
    "Nevada": "89101",
    "New Hampshire": "03101",
    "New Jersey": "07101",
    "New Mexico": "87101",
    "New York": "10001",
    "North Carolina": "27601",
    "North Dakota": "58501",
    "Ohio": "43201",
    "Oklahoma": "73101",
    "Oregon": "97201",
    "Pennsylvania": "17101",
    "Rhode Island": "02901",
    "South Carolina": "29201",
    "South Dakota": "57501",
    "Tennessee": "37201",
    "Texas": "75201",
    "Utah": "84101",
    "Vermont": "05401",
    "Virginia": "23218",
    "Washington": "98101",
    "West Virginia": "25301",
    "Wisconsin": "53201",
    "Wyoming": "82001"
}

def get_car_details(driver, car_url):
    try:
        driver.get(car_url)
        time.sleep(2)
        soup = BeautifulSoup(driver.page_source, 'html.parser')

        exterior_color = 'N/A'
        interior_color = 'N/A'
        carfax = 'N/A'

        # ── Colors ──
        features_section = soup.find('section', id='features-and-specs')
        if features_section:
            entries = features_section.find_all('li', {'data-qa': 'basics-entry'})
            for entry in entries:
                text = entry.text.strip()
                if 'exterior color' in text.lower():
                    exterior_color = text.lower().replace('exterior color', '').strip().title()
                elif 'interior color' in text.lower():
                    interior_color = text.lower().replace('interior color', '').strip().title()

        # ── Carfax ──
        history_section = soup.find('section', id='vehicle_history_report')
        if history_section:
            spans = history_section.find_all('span')
            items = [s.text.strip() for s in spans
                     if s.text.strip()
                     and 'autocheck' not in s.text.lower()
                     and 'get the' not in s.text.lower()]
            if items:
                carfax = ' | '.join(items)
        else:
            carfax = 'Not available'

        return exterior_color, interior_color, carfax

    except Exception as e:
        print(f"  Error: {e}")
        return 'N/A', 'N/A', 'N/A'


driver = uc.Chrome()
all_data = []

# ── STEP 1: Scrape all listing cards ──
for state, zipcode in list(states.items())[:1]:
    print(f"\nScraping {state}...")
    state_listings = []
    page = 1

    while len(state_listings) < 50:
        url = f"https://www.cars.com/shopping/results/?stock_type=used&zip={zipcode}&maximum_distance=9999&sort=distance&page={page}"
        driver.get(url)
        time.sleep(3)

        soup = BeautifulSoup(driver.page_source, 'html.parser')
        cards = soup.find_all('spark-card')

        if not cards:
            print(f"  No more cards on page {page}, stopping {state}")
            break

        for card in cards:
            if len(state_listings) >= 50:
                break

            vehicle_json = card.get('data-vehicle-details')
            if not vehicle_json:
                continue

            vehicle = json.loads(vehicle_json)

            year = vehicle.get('year', 'N/A')
            make = vehicle.get('make', 'N/A')
            model = vehicle.get('model', 'N/A')
            mileage = vehicle.get('mileage', 'N/A')

            # Location from footer
            location = 'N/A'
            footer = card.find('div', slot='footer')
            if footer:
                span = footer.find('span')
                if span:
                    location = span.text.strip()
                    location = re.sub(r'\s*\(\d+[\d,]*\s*mi\)', '', location).strip()

            # Car URL for step 2
            url_tag = card.find('a', {'data-card-link': ''})
            car_url =  url_tag['href'] if url_tag else 'N/A'
            print(f"  URL: {car_url}")

            state_listings.append([state, year, make, model, mileage, location, car_url])

        print(f"  Page {page}: {len(state_listings)}/50 listings collected")
        page += 1

        if page > 10:
            print(f"  Reached page limit for {state}")
            break

    all_data.extend(state_listings)
    print(f"  ✅ {state} done! {len(state_listings)} listings")

print(f"\n✅ Step 1 complete! Total: {len(all_data)} listings")

# ── STEP 2: Visit each car page for color + carfax ──
print("\nStarting Step 2: extracting color and carfax...")

final_data = []
for i, row in enumerate(all_data):
    state, year, make, model, mileage, location, car_url = row
    print(f"  [{i+1}/{len(all_data)}] {year} {make} {model}...")

    if car_url != 'N/A':
        exterior_color, interior_color, carfax = get_car_details(driver, car_url)
    else:
        exterior_color, interior_color, carfax = 'N/A', 'N/A', 'N/A'

    final_data.append([state, year, make, model, mileage, location, exterior_color, interior_color, carfax])

driver.quit()

# ── STEP 3: Export to Excel ──
df = pd.DataFrame(final_data, columns=['State', 'Year', 'Make', 'Model', 'Mileage', 'Location', 'Exterior Color', 'Interior Color', 'Carfax'])
df.to_excel('cars_data.xlsx', index=False)

print(f"\n✅ Done! {len(df)} listings saved to cars_data.xlsx")
print(df.head(10))