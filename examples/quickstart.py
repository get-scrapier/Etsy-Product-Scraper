"""Etsy Product Scraper: quickstart.

    export SCRAPIER_API_KEY=sk_live_...
    python examples/quickstart.py
"""
from scrapier_etsy_product import EtsyProduct

listing_id = "REPLACE_ME"

client = EtsyProduct()  # reads SCRAPIER_API_KEY

item = client.product(listing_id)
# nested here, unlike the search endpoint
print(item["title"], item["price"]["current"],
      item["available_quantity"], item["favorites"])
