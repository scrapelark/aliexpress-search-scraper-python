"""Search AliExpress for one keyword (or one search link) and save the products to results.csv.

Run: python search.py
"""

from aliexpress_search import run_search, save_csv, show

KEYWORD = "wireless earbuds"
# Or paste an AliExpress search link instead; it keeps its own filters and sort. For example:
# SEARCH_URL = "https://www.aliexpress.com/w/wholesale-wireless-earbuds.html?sortType=total_tranpro_desc"
SEARCH_URL = None
MAX_RESULTS = 20  # products with a price, $0.002 each
SHIP_TO = "US"  # prices, filters and delivery marks are for this country
CURRENCY = "USD"

COLUMNS = [
    "rank", "price", "originalPrice", "priceWithoutNewShopperDeal", "newShopperDeal", "currency", "totalSoldCount",
    "rating", "shipFrom", "deliveryDaysMin", "deliveryDaysMax", "isChoice", "isAd", "title", "productUrl",
]

run_input = {"maxResults": MAX_RESULTS, "shipTo": SHIP_TO, "currency": CURRENCY}
if SEARCH_URL:
    run_input["searchUrls"] = [{"url": SEARCH_URL}]
else:
    run_input["searchQueries"] = [KEYWORD]

products = sorted(run_search(run_input), key=lambda p: p["rank"])

# "Crossed-out" is the price before the discount. "Without deal" is the price without the new-shopper deal: what a
# repeat buyer likely pays; "?" when the card marks the deal but does not show the saving.
print(f"{'Rank':>4} {'Price':>8} {'Crossed-out':>11} {'Without deal':>12} {'Orders':>7} {'Stars':>5}  From  Title")
for p in products:
    print(
        f"{p['rank']:>4} {show(p['price']):>8} {show(p.get('originalPrice')):>11}"
        f" {show(p.get('priceWithoutNewShopperDeal')):>12}"
        f" {show(p.get('totalSoldCount')):>7} {show(p.get('rating'), 1):>5}"
        f"  {p.get('shipFrom') or '?':<4}  {p['title'][:50]}"
    )

save_csv("results.csv", products, COLUMNS)
