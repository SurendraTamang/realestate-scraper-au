"""Turn data/listings.json into a small market report (JSON + markdown).

Run: python pipeline/analyze.py
"""
import json
import re
from collections import Counter
from pathlib import Path
from statistics import median

DATA = Path(__file__).resolve().parent.parent / "data"


def parse_price(text):
    """Messy listing price -> int dollars, or None.

    '$750,000' -> 750000 · '1.4-1.45m' -> 1400000 (range low) · '750k' -> 750000
    · 'Contact agent'/'Under offer' -> None
    """
    if not text:
        return None
    t = str(text).lower().replace(",", "")
    m = re.search(r"(\d+(?:\.\d+)?)\s*([mk])?", t)
    if not m:
        return None
    val = float(m.group(1))
    suffix = m.group(2)
    if suffix == "m":
        val *= 1_000_000
    elif suffix == "k":
        val *= 1_000
    elif val < 10_000:
        # ponytail: bare guide numbers ("1.4", "1.45") are millions in AU listings
        val *= 1_000_000
    return int(val)


def analyze(listings: list[dict]) -> dict:
    priced = [(l, parse_price(l.get("price"))) for l in listings]
    prices = [p for _, p in priced if p is not None]

    by_suburb = {}
    for l, p in priced:
        if p is not None and l.get("suburb"):
            by_suburb.setdefault(l["suburb"], []).append(p)

    cheapest = sorted(
        ({"address": l.get("address"), "price": p} for l, p in priced if p is not None),
        key=lambda x: x["price"],
    )[:5]

    return {
        "count": len(listings),
        "priced_count": len(prices),
        "median_price": int(median(prices)) if prices else None,
        "min_price": min(prices) if prices else None,
        "max_price": max(prices) if prices else None,
        "beds_distribution": dict(sorted(Counter(
            l.get("beds") for l in listings if l.get("beds") is not None).items())),
        "median_price_by_suburb": {
            s: int(median(ps)) for s, ps in sorted(by_suburb.items())},
        "cheapest_5": cheapest,
    }


def _money(n):
    return f"${n:,}" if n is not None else "n/a"


def to_markdown(r: dict) -> str:
    lines = [
        "# Property market snapshot",
        "",
        f"- Listings: **{r['count']}** ({r['priced_count']} with a price)",
        f"- Median: **{_money(r['median_price'])}**  ·  "
        f"Range: {_money(r['min_price'])} – {_money(r['max_price'])}",
        "",
        "## Median price by suburb",
        "",
        "| Suburb | Median |",
        "| --- | --- |",
    ]
    lines += [f"| {s} | {_money(p)} |" for s, p in r["median_price_by_suburb"].items()]
    lines += ["", "## Cheapest 5", "", "| Address | Price |", "| --- | --- |"]
    lines += [f"| {c['address']} | {_money(c['price'])} |" for c in r["cheapest_5"]]
    return "\n".join(lines) + "\n"


def main():
    listings = json.loads((DATA / "listings.json").read_text())
    report = analyze(listings)
    (DATA / "report.json").write_text(json.dumps(report, indent=2))
    (DATA / "summary.md").write_text(to_markdown(report))
    print(f"Analyzed {report['count']} listings -> data/report.json + data/summary.md")


if __name__ == "__main__":
    main()
