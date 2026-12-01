"""Shared helpers: run the AliExpress Search Scraper on Apify and save its rows to CSV.

Actor: https://apify.com/scrapelark/aliexpress-search-scraper
"""

import csv
import os
import sys
from datetime import timedelta
from decimal import Decimal
from pathlib import Path

from apify_client import ApifyClient

ACTOR_ID = "scrapelark/aliexpress-search-scraper"
# CSV files go next to the scripts, also when cron or Task Scheduler starts them from another folder.
HERE = Path(__file__).resolve().parent

# $2.00 per 1,000 products with a price, from the actor's Pricing tab.
# "FREE with any purchase" welcome-gift cards are free.
PRICE_PER_PRODUCT_USD = Decimal("0.002")


def run_search(run_input):
    """Run the actor once and return the products that have a price."""
    token = os.environ.get("APIFY_TOKEN")
    if not token:
        sys.exit("APIFY_TOKEN is not set. See Setup in the README.")

    searches = len(run_input.get("searchQueries", [])) + len(run_input.get("searchUrls", []))
    products = searches * run_input["maxResults"]
    cost = PRICE_PER_PRODUCT_USD * products
    print(f"Searching AliExpress: {searches} search(es), up to {products} products, at most ${cost:.2f}")

    client = ApifyClient(token)
    run = client.actor(ACTOR_ID).call(
        run_input=run_input,
        # A safety cap on top of maxResults: room for one more product and the run's start fee, so the run
        # ends as "finished", not "stopped at your spending limit". It never returns more than maxResults.
        max_total_charge_usd=cost + PRICE_PER_PRODUCT_USD + Decimal("0.001"),
        run_timeout=timedelta(minutes=10),
        logger=None,  # don't copy the actor's own log into this terminal
    )
    if run is None or run.status != "SUCCEEDED":
        status = run.status if run is not None else "not started"
        sys.exit(f"The run did not finish ({status}). Open it in Apify Console > Runs to see why.")

    rows = list(client.dataset(run.default_dataset_id).iterate_items())
    for row in rows:
        if row.get("status") == "failed":
            print(f"This search failed, run it again later: {row.get('searchQuery') or row.get('searchUrl')}")

    # Keep the products with a price: leave out failed searches and "FREE with any purchase" gift cards.
    found = [row for row in rows if row.get("status") == "ok" and row.get("price") is not None]
    print(f"Got {len(found)} products.\n")
    return found


def save_csv(name, rows, columns):
    """Save rows to a CSV file that Excel and Google Sheets open with the right characters."""
    path = HERE / name
    with open(path, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    print(f"\nSaved {len(rows)} rows to {path}")


def show(value, digits=2):
    """A number for the terminal, or "?" when the card does not show it."""
    if value is None:
        return "?"
    if isinstance(value, float):
        return f"{value:.{digits}f}"
    return str(value)
