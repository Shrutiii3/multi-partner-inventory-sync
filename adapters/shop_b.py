import json


def read_shop_b(path):
    results = []
    rejected = []
    with open(path) as file:
        for item in json.load(file):
            product = item["product"]
            item_id = str(product.get("id") or "").strip()
            name = product["title"].strip()
            paise = product.get("cost_paise")

            if not item_id:
                rejected.append({"shop": "B", "id": "", "name": name, "reason": "id is missing"})
                continue

            if isinstance(paise, bool) or not isinstance(paise, int):
                rejected.append({"shop": "B", "id": item_id, "name": name, "reason": "price is missing or not a number"})
                continue

            if paise <= 0:
                rejected.append({"shop": "B", "id": item_id, "name": name, "reason": "price must be above zero"})
                continue

            in_stock = bool(product.get("available", True))

            results.append({
                "shop": "B",
                "id": item_id,
                "name": name,
                "price": paise / 100,
                "in_stock": in_stock,
            })
    return results, rejected