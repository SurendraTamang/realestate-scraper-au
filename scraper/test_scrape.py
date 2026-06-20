import json
from pathlib import Path

from scrape import extract_listings, _suburb

FIXTURE = Path(__file__).resolve().parent.parent / "data" / "sample_api_response.json"


def test_extract_listings():
    rows = extract_listings(json.loads(FIXTURE.read_text()))
    assert len(rows) == 3
    first = rows[0]
    assert first["address"] == "4001/2 Cunningham Street, Haymarket"
    assert first["suburb"] == "Haymarket"
    assert first["beds"] == 3 and first["baths"] == 3 and first["parking"] == 3
    assert first["property_type"] == "Apartment"
    assert first["url"].startswith("/property")
    # price falls back to price_guide when no explicit price
    assert rows[1]["price"] == "1.4-1.45m"


def test_suburb():
    assert _suburb("60/414 Pitt Street, Haymarket") == "Haymarket"
    assert _suburb("12 Smith St, Richmond VIC 3121") == "Richmond"
    assert _suburb("no comma here") is None
