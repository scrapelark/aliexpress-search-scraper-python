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
- **Price, crossed-out price** (`originalPrice`) **and the price without the new-shopper deal**
  (`priceWithoutNewShopperDeal`), see [below](#aliexpress-shows-new-shopper-prices)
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

A real run (3 December 2026), first 8 of 20 rows:

```
Searching AliExpress: 1 search(es), up to 20 products, at most $0.04
Got 20 products.

Rank    Price Crossed-out Without deal  Orders Stars  From  Title
   1    18.79       57.55        57.55     463   4.9  US    2026 New Air 3【 Pro 】 Bluetooth Wireless Earbuds,
   2     3.74       33.73        33.73     634   4.9  US    SK26 Bluetooth 5.4 Wireless Earphones Small Earbud
   3     5.80       30.74        30.74     102   4.9  US    2026 New Open-ear Bone Conduction Headphones Built
   4     8.99       30.37            ?   25346   4.6  CN    Wireless Bluetooth Headphones Lenovo LP75 Sports W
   5     6.09       36.49        36.49      46   4.9  US    INSONIXN SK55 Mini Invisible Wireless Bluetooth Ea
   6    15.30       51.95        51.95    6840   4.9  US    2026 New Air 3【 Pro 】 Bluetooth Wireless Earbuds,
   7     1.09       15.42        15.42    1926   4.9  CN    TWS True Wireless Stereo Headset Touch Contro With
   8    15.39       31.74            ?   14351   4.7  CN    Wireless Bluetooth Headset Lenovo XT80 Wireless He
...
Saved 20 rows to .../aliexpress-search-scraper-python/results.csv
```

The products go to `results.csv`. "Crossed-out" is the price before the discount. "Without deal" is the price plus
the new-shopper saving on the card; `?` means the card marks a new-shopper deal but does not show the saving. Where a card
shows it, price + saving was the crossed-out price on every card we checked (176 of 176, 3 Dec 2026). So take it as the
highest price: other shoppers can be shown a lower one. Without a deal it is just a sale for everyone: in the full run,
rank 14 costs $5.95 for everyone, not $11.90.

## 2. Best sellers: `best_sellers.py`

Product research for several keywords at once: sorted by orders, only products with 500 or more orders. Products that
come up for more than one keyword are kept once, then everything is ranked by the exact order count. It prints the top
20 and saves all of them to `best_sellers.csv`. At most $0.30 (3 keywords x 50 products).

A real run (3 December 2026, "dog toys", "cat bed" and "pet water fountain"), first 8 of 150:

```
  Orders    Price Crossed-out Without deal Stars  From  Title
   58006     2.65        5.82         2.65   4.9  CN    Dog Toy Rolling Ball Cat Rechargeable Interactive
   36702     1.09        9.86            ?   4.6  CN    Dog Cooling Mat Summer Pet Cold Bed Extra Large Fo
   35908     0.33        4.89            ?   4.9  CN    Yellow Duck Dog Plush Toy Bite Resistant Corn Velv
   25745     0.33        3.11            ?   4.9  CN    Cross-border pet dog leakage toy balls, teething p
   23221     1.09        4.97         4.97   4.6  CN    New Dog Interactive Ball Toy,Automatic Rolling Dog
   21932     0.33        5.12            ?   4.8  CN    Dog sleeping with a dog hug duck toys to relieve b
   21127     0.33        5.36            ?   4.9  CN    Indestructible Pet Toys for Aggressive Chewers Cat
   20856     1.86        4.07         1.86   4.9  CN    Interactive Cat Dog Toy Set with Colorful Flying D
...
```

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
$27.34"). That is not what you pay on a second order. In 7 test searches on 3 Dec 2026 (US, UK, Canada and Australia),
72% of 650 cards were new-shopper deals. `newShopperDeal` marks them, and `priceWithoutNewShopperDeal` adds the
saving back, which gives the crossed-out price (empty when the card does not show the saving). For the price other
shoppers are shown, send the product to the
[details scraper](https://apify.com/scrapelark/aliexpress-product-details). The full story, with numbers:
[Most AliExpress prices you scrape are new-shopper deals](https://dev.to/scrapelark/most-aliexpress-prices-you-scrape-are-new-shopper-deals-2ipn).

## Next: every variant and shipping option

A search card has one price. For every variant (color, size) with its own price and stock, and every shipping option
for your country, send the `productUrl` values to the
[AliExpress Product Details Scraper](https://apify.com/scrapelark/aliexpress-product-details) ($3 per 1,000 products):

```python
import os
from decimal import Decimal

from apify_client import ApifyClient

from aliexpress_search import run_search

products = run_search({"searchQueries": ["wireless earbuds"], "maxResults": 5, "shipTo": "US", "currency": "USD"})

client = ApifyClient(os.environ["APIFY_TOKEN"])
run = client.actor("scrapelark/aliexpress-product-details").call(
    run_input={"productUrls": [{"url": p["productUrl"]} for p in products], "shipTo": "US", "currency": "USD"},
    max_total_charge_usd=Decimal("0.02"),  # 5 products at $0.003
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
