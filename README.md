# Yahoo Auctions Japan to CSV: A Minimal Python Starter

Building a price-research or sourcing tool for Japanese listings?

The first thing you need is the data in a file you can open.

This starter does exactly that. One Python script runs the Apify Actor [`datalab-jp/yahoo-auctions-flea-market-scraper`](https://yahoo-v2-links.plus-9.workers.dev/r/py-starter) with Apify's Python client, `apify-client`, and writes the listings to CSV.

It covers two marketplaces in one run:

- Yahoo! Auctions Japan (open and closed auctions)
- Yahoo! Flea Market (formerly PayPay Flea Market)

By default it fetches **sold** listings. That is where most price tools start: what did this item actually sell for?

> Unofficial. Not affiliated with Yahoo! JAPAN or Apify. Written by the Actor's developer with AI assistance.

## Requirements

- Python 3.11+ (required by `apify-client` 3.x)
- An Apify account and API token
- `pip install -r requirements.txt` (installs `apify-client` 3.x)

## Run it

```bash
export APIFY_TOKEN=your_token_here
python yahoo_to_csv.py "ガンプラ" --status sold_out --max-items 50 --out sold.csv
```

Japanese search terms match best.

Need more than one keyword? Pass them all: `python yahoo_to_csv.py "ガンプラ" "ポケモンカード"`.

The token comes from the `APIFY_TOKEN` environment variable. Keep it out of the code, and never commit it.

## What you get

One CSV row per listing, unique by `marketplace + itemId` within a run.

The script keeps a compact set of columns:

| Column | Meaning |
|---|---|
| `marketplace` | `yahoo_auctions` or `yahoo_fleamarket` |
| `itemId`, `url`, `title` | Listing ID, link, title (Japanese) |
| `price`, `priceType`, `currency` | Price in JPY; `current_bid`, `buy_now`, `listed` or `final` |
| `status` | `selling`, `sold` or `ended` (a closed auction with no bid) |
| `conditionCode` | `new`, `like_new`, `good`, `fair` or `poor` |
| `bidCount`, `buyNowPrice`, `endTime`, `endedAt` | Auction figures and times |
| `shippingIncluded`, `shippingFromArea` | Seller-paid Japanese domestic shipping, shipping prefecture |
| `keyword`, `scrapedAt` | The search term and when the row was collected |

Want more? The Actor returns 52 fields per row. Add any of them to `COLUMNS` in `yahoo_to_csv.py`.

The CSV is written as UTF-8 with BOM, so Excel shows Japanese text correctly.

What if a keyword returns nothing? You will know why. After each run, the script prints every keyword's status from the Actor's `SEARCH_REPORT` record.

## Cost

The Actor uses pay-per-event pricing. There is no start fee.

- Listing result: $0.004 on the Apify FREE plan ($0.003 BRONZE, $0.002 SILVER and above)
- Zero results cost nothing

So `--max-items 50` for one keyword costs at most $0.20 on the FREE plan.

The script also sets a hard cap. It passes `max_total_charge_usd` to the run (default `--max-charge-usd 0.50`).

Prices checked on 2026-12-04. See the [Actor page](https://yahoo-v2-links.plus-9.workers.dev/r/py-starter) for current pricing.

## Test without a token

Want to see it work before you spend anything?

`test_offline.py` runs the script against a fake client with sample rows. No token, no network call, no cost:

```bash
python test_offline.py
```

## Notes

- With `apify-client` 3.x, `call()` returns a Run object. Use `run.default_dataset_id`, not `run["defaultDatasetId"]`.
- `status: ended` means a closed auction that received no bid. Filter those rows out if you only want completed sales.
- `shippingIncluded` covers Japanese domestic shipping only. Forwarding, proxy fees and customs are not in the data.
- The Actor is read-only: no login, no bid, no purchase. You are responsible for using the data in line with applicable laws and Yahoo! JAPAN's terms.

## Next steps

- Narrow the search with condition, price range, category or ending-soon filters. The full input is on the Actor's [Apify page](https://yahoo-v2-links.plus-9.workers.dev/r/py-starter).
- Schedule the script daily and merge runs on `marketplace + itemId`.
- Collect daily without duplicates or surprise costs: see the [daily tracking guide](https://yahoo-auctions-japan-guide.plus-9.workers.dev/).
- Ready-made input for used cameras: the [camera listings Task](https://yahoo-v2-links.plus-9.workers.dev/r/py-camera) on Apify.

## License

MIT. See [LICENSE](LICENSE).
