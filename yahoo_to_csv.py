"""Yahoo Auctions Japan -> CSV, using the Apify Actor
datalab-jp/yahoo-auctions-flea-market-scraper and Apify's Python client (apify-client).

Usage:
    export APIFY_TOKEN=...            # never hard-code the token
    python yahoo_to_csv.py "ガンプラ" --status sold_out --max-items 50 --out sold.csv
"""

from __future__ import annotations

import argparse
import csv
import os
import sys
from decimal import Decimal
from typing import Any, Iterable

ACTOR_ID = "datalab-jp/yahoo-auctions-flea-market-scraper"

# A compact subset of the Actor's output fields. Add any other field you need.
COLUMNS = [
    "marketplace", "itemId", "title", "price", "priceType", "currency",
    "status", "conditionCode", "bidCount", "buyNowPrice", "endTime",
    "endedAt", "shippingIncluded", "shippingFromArea", "url", "keyword",
    "scrapedAt",
]


def build_input(keywords: list[str], status: str, max_items: int) -> dict[str, Any]:
    return {"keywords": keywords, "status": [status], "maxItems": max_items}


def run_actor(client: Any, run_input: dict[str, Any], max_charge_usd: Decimal) -> tuple[list[dict], dict | None]:
    """Run the Actor and return (items, SEARCH_REPORT)."""
    run = client.actor(ACTOR_ID).call(run_input=run_input, max_total_charge_usd=max_charge_usd)
    if run is None:
        raise RuntimeError("The run did not start.")
    if run.status != "SUCCEEDED":
        print(f"warning: run finished with status {run.status}", file=sys.stderr)
    items = list(client.dataset(run.default_dataset_id).iterate_items())
    record = client.key_value_store(run.default_key_value_store_id).get_record("SEARCH_REPORT")
    return items, (record or {}).get("value")


def write_csv(items: Iterable[dict], path: str) -> int:
    count = 0
    # utf-8-sig so Excel shows Japanese titles correctly
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="ignore")
        writer.writeheader()
        for item in items:
            writer.writerow({k: item.get(k) for k in COLUMNS})
            count += 1
    return count


def main(argv: list[str] | None = None, client: Any = None) -> int:
    p = argparse.ArgumentParser(description="Save Yahoo Auctions Japan / Yahoo Flea Market listings to CSV.")
    p.add_argument("keywords", nargs="+", help="Search terms (Japanese terms match best)")
    p.add_argument("--status", choices=["on_sale", "sold_out"], default="sold_out")
    p.add_argument("--max-items", type=int, default=50, help="Rows per keyword (Actor allows 1-5000)")
    p.add_argument("--max-charge-usd", type=Decimal, default=Decimal("0.50"), help="Spend cap for this run")
    p.add_argument("--out", default="yahoo_listings.csv")
    args = p.parse_args(argv)

    if client is None:
        token = os.environ.get("APIFY_TOKEN")
        if not token:
            print("Set the APIFY_TOKEN environment variable first.", file=sys.stderr)
            return 2
        from apify_client import ApifyClient
        client = ApifyClient(token)

    items, report = run_actor(client, build_input(args.keywords, args.status, args.max_items), args.max_charge_usd)
    n = write_csv(items, args.out)
    print(f"Saved {n} rows to {args.out}")
    # SEARCH_REPORT explains every input, including why a keyword returned nothing.
    for entry in (report or {}).get("inputs", []):
        label = entry.get("keyword") or entry.get("sourceUrl") or entry.get("itemId")
        hint = f" - {entry['hint']}" if entry.get("hint") else ""
        print(f"  {label}: {entry.get('status')}, {entry.get('listingsReturned')} rows{hint}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
