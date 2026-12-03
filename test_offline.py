"""Offline check: runs yahoo_to_csv.main() against a fake client. No token, no network, no cost."""
import csv
import os
import tempfile
from types import SimpleNamespace

import yahoo_to_csv

SAMPLE = [
    {"marketplace": "yahoo_auctions", "itemId": "x100", "title": "MG ガンダム", "price": 4200,
     "priceType": "final", "currency": "JPY", "status": "sold", "conditionCode": "good",
     "bidCount": 7, "endedAt": "2026-12-01T12:00:00.000Z", "url": "https://auctions.yahoo.co.jp/jp/auction/x100",
     "keyword": "ガンプラ", "extraField": "ignored"},
    {"marketplace": "yahoo_fleamarket", "itemId": "z200", "title": "HG ザク", "price": 900,
     "priceType": "final", "currency": "JPY", "status": "sold", "keyword": "ガンプラ"},
]


class FakeClient:
    def __init__(self):
        self.calls = []

    def actor(self, actor_id):
        def call(run_input, max_total_charge_usd):
            self.calls.append((actor_id, run_input, max_total_charge_usd))
            return SimpleNamespace(status="SUCCEEDED", default_dataset_id="ds1", default_key_value_store_id="kv1")
        return SimpleNamespace(call=call)

    def dataset(self, dataset_id):
        return SimpleNamespace(iterate_items=lambda: iter(SAMPLE))

    def key_value_store(self, store_id):
        report = {"inputs": [{"keyword": "ガンプラ", "status": "ok", "listingsReturned": 2, "hint": None}]}
        return SimpleNamespace(get_record=lambda key: {"key": key, "value": report})


def test_main_writes_csv():
    client = FakeClient()
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "out.csv")
        assert yahoo_to_csv.main(["ガンプラ", "--max-items", "2", "--out", out], client=client) == 0
        actor_id, run_input, cap = client.calls[0]
        assert actor_id == "datalab-jp/yahoo-auctions-flea-market-scraper"
        assert run_input == {"keywords": ["ガンプラ"], "status": ["sold_out"], "maxItems": 2}
        assert str(cap) == "0.50"
        with open(out, encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        assert [r["itemId"] for r in rows] == ["x100", "z200"]
        assert rows[0]["title"] == "MG ガンダム" and rows[0]["bidCount"] == "7"
        assert "extraField" not in rows[0]
        assert list(rows[0].keys()) == yahoo_to_csv.COLUMNS


def test_missing_token(monkeypatch=None):
    saved = os.environ.pop("APIFY_TOKEN", None)
    try:
        assert yahoo_to_csv.main(["ガンプラ"]) == 2
    finally:
        if saved is not None:
            os.environ["APIFY_TOKEN"] = saved


if __name__ == "__main__":
    test_main_writes_csv()
    test_missing_token()
    print("offline tests passed")
