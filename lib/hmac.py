import hmac, hashlib
from urllib.parse import urlencode

def verify_hmac(params: dict, secret: str) -> bool:
    h = params.pop("hmac", "")
    sorted_items = sorted(params.items())
    message = urlencode(sorted_items, doseq=True)
    digest = hmac.new(secret.encode(), message.encode(), hashlib.sha256).hexdigest()
    return hmac.compare_digest(digest, h)
