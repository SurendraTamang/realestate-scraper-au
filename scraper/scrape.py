"""Run a prebuilt MrScraper AI scraper and normalize the result into listings.

The AI scraper handles rendering + anti-bot server-side and returns structured
JSON, so there's no HTML parsing here. Configure which scraper via SCRAPER_ID.

Run: python scraper/scrape.py   (needs MRSCRAPER_TOKEN + SCRAPER_ID + TARGET_URL)
"""
import json
import os
import re
import sys
from pathlib import Path

import httpx

API = "https://api.app.mrscraper.com/api/v1/scrapers-ai-rerun"
DATA = Path(__file__).resolve().parent.parent / "data"


def fetch_records(scraper_id: str, url: str, token: str, timeout: int = 300) -> dict:
    """Trigger the AI scraper and return the raw API response JSON."""
    r = httpx.post(
        API,
        headers={"accept": "application/json", "x-api-token": token,
                 "content-type": "application/json"},
        json={"scraperId": scraper_id, "url": url, "maxRetry": 3,
              "maxPages": 1, "timeout": timeout},
        timeout=timeout + 30,
    )
    r.raise_for_status()
    return r.json()


def _suburb(address):
    """'60/414 Pitt Street, Haymarket' -> 'Haymarket'."""
    if not address or "," not in address:
        return None
    tail = address.split(",")[-1].strip()
    return re.sub(r"\s+[A-Z]{2,3}\s*\d{0,4}$", "", tail).strip() or None


def extract_listings(api_json: dict) -> list[dict]:
    """Normalize the AI scraper payload into our flat listing schema."""
    payload = api_json.get("data", {}).get("data", {})
    rows = payload.get("properties_for_sale") or []
    out = []
    for r in rows:
        addr = r.get("address")
        out.append({
            "price": r.get("price") or r.get("price_guide"),  # REA hides most prices
            "address": addr,
            "suburb": _suburb(addr),
            "beds": r.get("bedrooms"),
            "baths": r.get("bathrooms"),
            "parking": r.get("car_spaces"),
            "property_type": r.get("property_type"),
            "url": r.get("link"),
        })
    return out


def main():
    token = os.environ.get("MRSCRAPER_TOKEN")
    sid = os.environ.get("SCRAPER_ID")
    url = os.environ.get("TARGET_URL")
    if not all([token, sid, url]):
        sys.exit("Set MRSCRAPER_TOKEN, SCRAPER_ID and TARGET_URL (see .env.example).")
    listings = extract_listings(fetch_records(sid, url, token))
    DATA.mkdir(exist_ok=True)
    (DATA / "listings.json").write_text(json.dumps(listings, indent=2))
    print(f"Wrote {len(listings)} listings -> data/listings.json")


if __name__ == "__main__":
    main()
