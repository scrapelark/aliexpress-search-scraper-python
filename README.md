# How to Scrape AliExpress Search Results in Python

Three small Python scripts that get AliExpress search results with the
[AliExpress Search Scraper](https://apify.com/scrapelark/aliexpress-search-scraper) on Apify: price, the price without
the new-shopper deal, exact order count, rating, ship-from country, delivery days and rank for every product, saved to
CSV. No browser, no HTML parsing and no AliExpress login.

**Cost:** $2 per 1,000 products with a price. Every script prints the most its run can cost and sets that as a hard
cap. Apify's free plan includes $5 of usage every month.

![AliExpress search results in Apify Console](images/results.png)

## What you get for each product

- **Exact order count** (`totalSoldCount`): `38030`, not "30K+ sold"
- **Price, and the price without the new-shopper deal** (`priceWithoutNewShopperDeal`), see
  [below](#aliexpress-shows-new-shopper-prices)
- **Rank:** the position a shopper scrolls to (`rank`), and whether the card is an ad (`isAd`)
- **Delivery:** ship-from country (`shipFrom`: `CN`, `US`, ...), delivery days, Choice products (`isChoice`)
- Rating, title, image and product link (`productUrl`)
- 39 ship-to countries and 28 currencies

Two real rows are in [`sample-output.json`](./sample-output.json).

## Requirements

- Python 3.11 or newer
- An [Apify account](https://console.apify.com/sign-up) (the free plan works)
- Your Apify API token from [Console > Settings > API & Integrations](https://console.apify.com/settings/integrations)

## Setup

macOS or Linux:

```bash
git clone https://github.com/scrapelark/aliexpress-search-scraper-python.git
cd aliexpress-search-scraper-python
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
export APIFY_TOKEN=your_token
```

Windows (PowerShell):

```powershell
git clone https://github.com/scrapelark/aliexpress-search-scraper-python.git
cd aliexpress-search-scraper-python
py -3 --version            # needs 3.11 or newer
py -3 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
$env:APIFY_TOKEN = "your_token"
```

The token stays set until you close the terminal. Run the scripts with `.venv/bin/python` (macOS, Linux) or
`.venv\Scripts\python` (Windows). Each script has its settings at the top; change them there.

## 1. Search: `search.py`

One keyword, 20 products, shipped to the US and priced in USD. You can paste an AliExpress search link into
`SEARCH_URL` instead; the link keeps its own filters and sort. At most $0.04.

```bash
.venv/bin/python search.py
```

A real run (December 2026), first 8 of 20 rows:

```
Searching AliExpress: 1 search(es), up to 20 products, at most $0.04
Got 20 products.

Rank    Price Without deal  Orders Stars  From  Title
   1     1.09            ?    1884   4.9  CN    TWS True Wireless Stereo Headset Touch Contro With
   2     5.59         5.59   38030   4.9  CN    HTC NE79 TWS Bluetooth 6.0 Earbuds AI Translation
   3     5.95         5.95     407   4.9  CN    New TWS Bluetooth Earphone Wireless Earbuds Blueto
   4    23.59        23.59    8751   4.7  CN    Wireless Earbuds Open-Ear Sports Baseus Eli 2i Fit
   5     5.19         5.19   13131   4.9  CN    Sports Wireless Earphones BT Over Ear Buds with Ea
   6     2.53            ?   18697   4.9  US    Bluetooth TWS Gaming Earphones Low Latency Wireles
   7    17.75            ?     461   4.9  US    2026 New Air 3【 Pro 】 Bluetooth Wireless Earbuds,
   8    10.59        10.59   25346   4.6  CN    Wireless Bluetooth Headphones Lenovo LP75 Sports W
...
Saved 20 rows to .../aliexpress-search-scraper-python/results.csv
```

The products go to `results.csv`. "Without deal" is the price without the new-shopper deal; `?` means the card shows a
new-shopper badge but no amount.

## 2. Best sellers: `best_sellers.py`

Product research for several keywords at once: sorted by orders, only products with 500 or more orders. Products that
come up for more than one keyword are kept once, then everything is ranked by the exact order count. It prints the top
20 and saves all of them to `best_sellers.csv`. At most $0.30 (3 keywords x 50 products).

- `SHIP_FROM = "US"`: only products sent from a US warehouse, for fast delivery to US customers
- `MAX_PRICE = 20`: only products up to that price

## 3. Rank tracker: `rank_tracker.py`

Where do products rank for your keyword, and what moved since yesterday? Each run adds the top 60 products (about the
first page) to `ranks.csv`: time, product id, rank, rank without ads, price, price without the deal and orders. From the
second run on it prints the biggest moves, or only the products you list in `WATCH`. It compares the price without the
deal, because new-shopper prices change from one visit to the next. $0.12 a run, about $3.60 a month if you run it
every day.

Run it every day at 8:00:

- **macOS or Linux** (`crontab -e`):
  ```
  0 8 * * * APIFY_TOKEN=your_token /path/to/aliexpress-search-scraper-python/.venv/bin/python /path/to/aliexpress-search-scraper-python/rank_tracker.py >> /path/to/aliexpress-search-scraper-python/rank_tracker.log 2>&1
  ```
- **Windows:** save the token once with `setx APIFY_TOKEN "your_token"`, open a new terminal, then:
  ```powershell
  schtasks /create /tn "AliExpress rank tracker" /sc daily /st 08:00 /tr "C:\path\to\aliexpress-search-scraper-python\.venv\Scripts\python.exe C:\path\to\aliexpress-search-scraper-python\rank_tracker.py"
  ```

The CSV files are saved next to the scripts, so this works from any folder. No computer on all day? Schedule the actor
itself in [Apify Console > Schedules](https://console.apify.com/schedules) and read the results there.

## AliExpress shows new-shopper prices

AliExpress treats a logged-out visitor as a new shopper, and many products show a first-order deal ("New shoppers save
$27.34"). That is not what you pay on a second order. In our test of 600 search cards on 1 Dec 2026, 61% were
new-shopper deals. `newShopperDeal` marks them, and `priceWithoutNewShopperDeal` gives the price a repeat buyer likely
pays. Use it for margins and price history. The full story, with numbers:
[Most AliExpress prices you scrape are new-shopper deals](https://dev.to/scrapelark/most-aliexpress-prices-you-scrape-are-new-shopper-deals-2ipn).

## Next: every variant and shipping option

A search card has one price. For every variant (color, size) with its own price and stock, and every shipping option
for your country, send the `productUrl` values to the
[AliExpress Product Details Scraper](https://apify.com/scrapelark/aliexpress-product-details) ($7 per 1,000 products):

```python
import os
from decimal import Decimal

from apify_client import ApifyClient

from aliexpress_search import run_search

products = run_search({"searchQueries": ["wireless earbuds"], "maxResults": 5, "shipTo": "US", "currency": "USD"})

client = ApifyClient(os.environ["APIFY_TOKEN"])
run = client.actor("scrapelark/aliexpress-product-details").call(
    run_input={"productUrls": [{"url": p["productUrl"]} for p in products], "shipTo": "US", "currency": "USD"},
    max_total_charge_usd=Decimal("0.04"),  # 5 products at $0.007
)
for product in client.dataset(run.default_dataset_id).iterate_items():
    if product["status"] == "ok":
        variants, shipping = product.get("skus") or [], product.get("shipping") or []
        print(len(variants), "variants,", len(shipping), "shipping options:", product["title"][:50])
```

A Node.js example of search, then details:
[how-to-scrape-aliexpress-product-details-in-nodejs](https://github.com/scrapelark/how-to-scrape-aliexpress-product-details-in-nodejs).

## Notes

- "FREE with any purchase" gift cards have no price. They are free and the scripts leave them out.
- Excel shows long product ids like `1005006437060364` as rounded numbers. Use the `productUrl` column, open the file
  in Google Sheets, or import it in Excel with Data > From Text/CSV and set `productId` to Text.
- If a search fails (it can happen when AliExpress is busy), the script says so; run it again later. Failed searches
  are free.
- Not affiliated with AliExpress or Alibaba. We (ScrapeLark) built the actors, and they are paid per result. The links
  have no affiliate codes.

## Links

- [AliExpress Search Scraper](https://apify.com/scrapelark/aliexpress-search-scraper) on Apify
- [AliExpress Product Details Scraper](https://apify.com/scrapelark/aliexpress-product-details) on Apify
- [Apify Python client docs](https://docs.apify.com/api/client/python/)

Questions or a missing field? Open an issue here or on the actor's Issues tab.

## License

MIT
