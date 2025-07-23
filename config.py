# config.py

import os
from dotenv import load_dotenv
import shopify

load_dotenv(override=True)

SHOPIFY_API_KEY    = os.getenv("SHOPIFY_API_KEY")
SHOPIFY_API_SECRET = os.getenv("SHOPIFY_API_SECRET")
SHOPIFY_API_VERSION = os.getenv("SHOPIFY_API_VERSION", "2025-04")
REDIRECT_URI       = os.getenv("SHOPIFY_REDIRECT_URI")
OPENAI_API_KEY     = os.getenv("OPENAI_API_KEY")
GOOGLE_API_KEY     = os.getenv("GOOGLE_API_KEY")

shopify.Session.setup(
    api_key=SHOPIFY_API_KEY,
    secret=SHOPIFY_API_SECRET
)

SHOPIFY_SCOPES = [
    "read_products",
    "write_products",
    "read_orders",
    "write_orders",
    "read_customers",
    "read_fulfillments",
    "read_checkouts",
    "unauthenticated_read_checkouts",
    "unauthenticated_write_checkouts",
    "unauthenticated_read_product_listings",
    "unauthenticated_read_product_inventory"
]