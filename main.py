import requests

from adapters.shop_a import read_shop_a
from adapters.shop_b import read_shop_b
from adapters.shop_c import read_shop_c
from db import save_catalog

if __name__ == "__main__":
    items_a, rejected_a = read_shop_a("data/shop_a.csv")
    items_b, rejected_b = read_shop_b("data/shop_b.json")

    try:
        items_c, rejected_c = read_shop_c()
    except requests.RequestException as exc:
        print(f"Shop C sync failed after retries: {exc}")
        items_c, rejected_c = [], []

    save_catalog(
        items_a + items_b + items_c,
        rejected_a + rejected_b + rejected_c,
    )