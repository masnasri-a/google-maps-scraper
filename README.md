# Google Maps Review Scraper

This application is used to automatically scrape review data from Google Maps using Playwright. The data collected includes reviewer name, rating, date, and comment. The results are saved in JSON format.

## Features
- Scrape all reviews from one or multiple Google Maps URLs
- Collected data: name, rating, date, comment
- Review date is automatically converted to YYYY-MM-DD format
- Duplicate data is automatically removed

## How to Use

### 1. Installation
Make sure Python and pip are installed.

Install Playwright and dependencies:
```bash
pip install playwright
playwright install
```

### 2. Prepare List of URLs
Create a `list_url.json` file containing the Google Maps URLs you want to scrape, for example:
```json
[
  "https://www.google.com/maps/place/Example+Place/@-6.123456,106.123456,17z/data=...",
  "https://www.google.com/maps/place/Another+Place/@-6.654321,106.654321,17z/data=..."
]
```

### 3. Run the Scraper
Run the main script:
```bash
python main.py
```

### 4. Scraping Results
The scraping results will be saved in a JSON file, e.g. `ulasan_ako_media_asia.json`.

## Notes
- Make sure your internet connection is stable.
- To scrape other URLs, edit the `list_url.json` file.
- For large-scale scraping, use headless mode (`headless=True`) for better performance.

## Use Cases
- Collect Google Maps review data for analysis, research, or business purposes.
- Automate review data collection without manual copy-paste.

---

If you have any questions or issues, please contact the developer.

## License
This project is released under the MIT License. You are free to use, modify, and redistribute as needed.

Copyright (c) 2025

See the LICENSE file for full details.
