import time

import requests

DEFAULT_URL = "https://fakestoreapi.com/products"
RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


def _fetch_products(url, max_retries=3, timeout=5):
    last_error = None

    for attempt in range(max_retries):
        try:
            response = requests.get(url, timeout=timeout)

            if response.status_code in RETRYABLE_STATUS_CODES:
                last_error = requests.HTTPError(
                    f"HTTP {response.status_code} from {url}",
                    response=response,
                )
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)
                    continue
                raise last_error

            response.raise_for_status()
            return response.json()

        except (requests.Timeout, requests.ConnectionError) as exc:
            last_error = exc
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)
                continue
            raise

    raise last_error


def read_shop_c(url=DEFAULT_URL, max_retries=3, timeout=5):
    results = []
    rejected = []

    raw_products = _fetch_products(url, max_retries=max_retries, timeout=timeout)

    for product in raw_products:
        raw_id = product.get("id")
        item_id = "" if raw_id is None else str(raw_id).strip()
        name = str(product.get("title") or "").strip()
        raw_price = product.get("price")

        if not item_id:
            rejected.append({"shop": "C", "id": "", "name": name, "reason": "id is missing"})
            continue

        if isinstance(raw_price, bool):
            rejected.append({"shop": "C", "id": item_id, "name": name, "reason": "price is missing or not a number"})
            continue

        try:
            price = float(raw_price)
        except (ValueError, TypeError):
            rejected.append({"shop": "C", "id": item_id, "name": name, "reason": "price is missing or not a number"})
            continue

        if price <= 0:
            rejected.append({"shop": "C", "id": item_id, "name": name, "reason": "price must be above zero"})
            continue

        
        in_stock = bool(product.get("in_stock", True))

        results.append({
            "shop": "C",
            "id": item_id,
            "name": name,
            "price": round(price, 2),
            "in_stock": in_stock,
        })

    return results, rejected