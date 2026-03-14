# 🚗 Automotive Listing Scraper

A Python automation tool that extracts car listing data from automotive websites nationwide.

## Features
- Extracts Year, Make, Model, Mileage, Location, Color
- Covers all 50 US states
- 2,500+ listings per run
- Exports clean Excel file ready for analysis

## Tech Stack
- Python
- Selenium / undetected-chromedriver
- BeautifulSoup4
- Pandas

## Setup
pip install -r requirements.txt

## Usage
python main.py

## Output
Clean Excel file with columns:
| Year | Make | Model | Mileage | Location | Color |