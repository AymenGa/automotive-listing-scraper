# 🚗 Automotive Listing Scraper

A Python automation tool that extracts car listing data from automotive websites nationwide.

## Features
- Extracts Year, Make, Model, Mileage, Location, Exterior Color, Interior Color, Vehicle History
- Covers all 50 US states
- 2,500+ listings per run
- Exports professionally formatted Excel file with summary sheet

## Tech Stack
- Python
- Selenium / undetected-chromedriver
- BeautifulSoup4
- Pandas
- OpenPyXL

## Setup
pip install -r requirements.txt

## Usage
python main.py

## Output
Clean Excel file with two sheets:
- **Listings** → all 2,500 rows sorted by state
- **Summary** → total count and breakdown per state

| State | Year | Make | Model | Mileage | Location | Exterior Color | Interior Color | Carfax |