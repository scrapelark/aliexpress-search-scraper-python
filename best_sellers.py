"""Product research: the best sellers for a few keywords, ranked by their exact order count.

Run: python best_sellers.py
"""

from aliexpress_search import run_search, save_csv, show

KEYWORDS = ["dog toys", "cat bed", "pet water fountain"]
MAX_RESULTS = 50  # products with a price per keyword, $0.002 each
MIN_ORDERS = 500  # only products that already sell
MAX_PRICE = None  # for example 20, in CURRENCY
SHIP_FROM = None  # "US" = only products sent from a US warehouse (fast delivery to US customers)
SHIP_TO = "US"
CURRENCY = "USD"

COLUMNS = [
    "totalSoldCount", "price", "originalPrice", "priceWithoutNewShopperDeal", "newShopperDeal", "currency", "rating",
    "shipFrom", "deliveryDaysMin", "deliveryDaysMax", "isChoice", "keywords", "title", "productUrl",
]

run_input = {
    "searchQueries": KEYWORDS,
    "maxResults": MAX_RESULTS,
    "sort": "orders",  # most orders first
    "minOrders": MIN_ORDERS,
    "shipTo": SHIP_TO,
    "currency": CURRENCY,
}
if MAX_PRICE is not None:
    run_input["maxPrice"] = MAX_PRICE
if SHIP_FROM:
    run_input["shipFrom"] = SHIP_FROM

# The same product can come up for several keywords: keep it once and list its keywords.
best = {}
for p in run_search(run_input):
    product = best.setdefault(p["id"], {**p, "keywords": []})
    if p["searchQuery"] not in product["keywords"]:
        product["keywords"].append(p["searchQuery"])
for product in best.values():
    product["keywords"] = ", ".join(product["keywords"])

# The search sorts each keyword by orders; totalSoldCount is the exact number, so sort on it across keywords.
ranked = sorted(best.values(), key=lambda p: p.get("totalSoldCount") or 0, reverse=True)

print(f"{'Orders':>8} {'Price':>8} {'Crossed-out':>11} {'Without deal':>12} {'Stars':>5}  From  Title")
for p in ranked[:20]:
    print(
        f"{show(p.get('totalSoldCount')):>8} {show(p['price']):>8} {show(p.get('originalPrice')):>11}"
        f" {show(p.get('priceWithoutNewShopperDeal')):>12}"
        f" {show(p.get('rating'), 1):>5}  {p.get('shipFrom') or '?':<4}  {p['title'][:50]}"
    )

save_csv("best_sellers.csv", ranked, COLUMNS)
