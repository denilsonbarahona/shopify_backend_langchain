# config.py

import os
from dotenv import load_dotenv
import shopify

load_dotenv(override=True)

SHOPIFY_API_KEY    = os.getenv("SHOPIFY_API_KEY")
SHOPIFY_API_SECRET = os.getenv("SHOPIFY_API_SECRET")
SHOPIFY_API_VERSION = os.getenv("SHOPIFY_API_VERSION", "2025-04")
REDIRECT_URI       = "https://36f2-2803-4600-1110-2c4d-8c2-fbb-b05b-5590.ngrok-free.app/auth/callback" # os.getenv("SHOPIFY_REDIRECT_URI")
OPENAI_API_KEY     = os.getenv("OPENAI_API_KEY")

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
    "read_fulfillments"
]
