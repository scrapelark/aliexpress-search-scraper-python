"""Track where products rank for a keyword. Each run adds a snapshot to ranks.csv and prints what moved.

Run it once a day (see the README for cron and Windows Task Scheduler): python rank_tracker.py
"""

import csv
import os
from datetime import datetime, timezone

from aliexpress_search import HERE, run_search, show

KEYWORD = "led strip lights"
MAX_RESULTS = 60  # about the first page of results, $0.12 a run
WATCH = []  # product ids to follow, for example ["1005006437060364"]; empty = show the biggest moves
SHIP_TO = "US"
CURRENCY = "USD"
RANKS_FILE = HERE / "ranks.csv"

COLUMNS = [
    "checkedAt", "keyword", "shipTo", "productId", "rank", "rankWithoutAds", "isAd", "price",
    "priceWithoutNewShopperDeal", "currency", "totalSoldCount", "title",
]


def last_check():
    """The rows of the last run for the same keyword and country, by product id."""
    if not os.path.exists(RANKS_FILE):
        return {}
    with open(RANKS_FILE, newline="", encoding="utf-8-sig") as file:
        rows = [r for r in csv.DictReader(file) if r["keyword"] == KEYWORD and r["shipTo"] == SHIP_TO]
    if not rows:
        return {}
    last = max(r["checkedAt"] for r in rows)
    return {r["productId"]: r for r in rows if r["checkedAt"] == last}


def number(value):
    """A number read back from the CSV ("" = none)."""
    return float(value) if value not in ("", None) else None


def change(pid):
    """One line about a product: its rank now and before, and a change of the price without the deal."""
    old, new = before.get(pid), now.get(pid)
    if new is None:
        return f"not in the top {MAX_RESULTS} now (was #{old['rank']}): {old['title'][:50]}"
    if old is None:
        return f"#{new['rank']}, new in the top {MAX_RESULTS}: {new['title'][:50]}"
    moved = int(old["rank"]) - new["rank"]
    if moved:
        line = f"#{new['rank']} (was #{old['rank']}, {'up' if moved > 0 else 'down'} {abs(moved)})"
    else:
        line = f"#{new['rank']} (same)"
    # New-shopper prices change from visit to visit, so compare the price without the deal.
    old_price, new_price = number(old["priceWithoutNewShopperDeal"]), new["priceWithoutNewShopperDeal"]
    if old_price is not None and new_price is not None and old_price != new_price:
        line += f", price without deal {show(old_price)} -> {show(new_price)}"
    return f"{line}: {new['title'][:50]}"


before = last_check()
products = sorted(
    run_search({"searchQueries": [KEYWORD], "maxResults": MAX_RESULTS, "shipTo": SHIP_TO, "currency": CURRENCY}),
    key=lambda p: p["rank"],
)

# rank counts every card a shopper scrolls past, ads included. rankWithoutAds leaves the ads out.
checked_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")  # UTC
now, organic = {}, 0
for p in products:
    if not p.get("isAd"):
        organic += 1
    now[p["id"]] = {
        "checkedAt": checked_at, "keyword": KEYWORD, "shipTo": SHIP_TO, "productId": p["id"],
        "rank": p["rank"], "rankWithoutAds": "" if p.get("isAd") else organic, "isAd": p.get("isAd"),
        "price": p["price"], "priceWithoutNewShopperDeal": p.get("priceWithoutNewShopperDeal"),
        "currency": p.get("currency"), "totalSoldCount": p.get("totalSoldCount"), "title": p["title"],
    }

new_file = not os.path.exists(RANKS_FILE)
with open(RANKS_FILE, "a", newline="", encoding="utf-8-sig" if new_file else "utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=COLUMNS)
    if new_file:
        writer.writeheader()
    writer.writerows(now.values())
print(f"Added {len(now)} products to {RANKS_FILE.name} ({checked_at} UTC).")

if not before:
    print("This is the first check for this keyword and country. Run it again tomorrow to see what moved.")
    raise SystemExit


if WATCH:
    for pid in WATCH:
        print(change(pid) if pid in now or pid in before else f"{pid}: not in the top {MAX_RESULTS} on either check")
else:
    both = [pid for pid in now if pid in before]
    moves = sorted(both, key=lambda pid: abs(int(before[pid]["rank"]) - now[pid]["rank"]), reverse=True)
    print("Biggest moves since the last check:")
    for pid in [pid for pid in moves if int(before[pid]["rank"]) != now[pid]["rank"]][:10]:
        print("  " + change(pid))
    print(f"New in the top {MAX_RESULTS}: {sum(pid not in before for pid in now)}."
          f" Dropped out: {sum(pid not in now for pid in before)}.")
