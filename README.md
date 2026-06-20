# Property Listings: scrape → analyze

A tiny two-stage pipeline for learning web scraping and basic data engineering.

1. **`scraper/`** — run a prebuilt [MrScraper](https://mrscraper.com/) AI scraper
   (it renders JS-heavy, anti-bot pages and extracts fields server-side) and
   normalize the structured JSON into flat listing rows.
2. **`pipeline/`** — turn those rows into a small market report: median price,
   median by suburb, beds distribution, cheapest listings.

Everything is JSON in / JSON out. No database, no scheduler — just the two steps.

## Setup
```bash
pip install -r requirements.txt
cp .env.example .env   # add your MrScraper token, a scraper UUID, and a target URL
```
Create the AI scraper once in the MrScraper dashboard (point it at a search-results
page, let it auto-detect fields), then put its UUID in `SCRAPER_ID`.

## Run
```bash
python scraper/scrape.py    # -> data/listings.json
python pipeline/analyze.py  # -> data/report.json + data/summary.md
```

## Test
```bash
pytest                      # runs on a committed API-response fixture, no network
```

## Notes
- `SCRAPER_ID` + `TARGET_URL` are read from env — point them at any portal you've
  built a scraper for. Respect each site's Terms of Service and `robots.txt`.
- The AI scraper extracts fields server-side, so field names depend on how you
  configured it. `extract_listings()` in `scraper/scrape.py` maps that payload to
  the flat schema the pipeline expects — adjust the key mapping there if your
  scraper emits different field names.
