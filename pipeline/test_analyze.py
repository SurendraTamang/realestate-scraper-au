import json
from pathlib import Path

from analyze import analyze, parse_price

SAMPLE = Path(__file__).resolve().parent.parent / "data" / "sample_listings.json"


def test_parse_price():
    assert parse_price("Offers over $750,000") == 750000
    assert parse_price("$1,200,000") == 1200000
    assert parse_price("1.4-1.45m") == 1400000
    assert parse_price("1.45m") == 1450000
    assert parse_price("750k") == 750000
    assert parse_price("Contact agent") is None
    assert parse_price("Under offer") is None
    assert parse_price(None) is None


def test_analyze():
    r = analyze(json.loads(SAMPLE.read_text()))
    assert r["count"] == 3
    assert r["priced_count"] == 2
    assert r["median_price"] == 975000
    assert r["median_price_by_suburb"] == {"Brighton": 1200000, "Richmond": 750000}
    assert r["cheapest_5"][0]["price"] == 750000
