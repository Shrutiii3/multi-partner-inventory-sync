import csv


def read_shop_a(path):
    results = []
    rejected = []
    with open(path, newline="") as file:
        for row in csv.DictReader(file):
            item_id = (row.get("id") or "").strip()
            name = (row.get("item") or "").strip()

            if not item_id:
                rejected.append({"shop": "A", "id": "", "name": name, "reason": "id is missing"})
                continue

            try:
                price = float(row["price"])
            except (ValueError, TypeError):
                rejected.append({"shop": "A", "id": item_id, "name": name, "reason": "price is missing or not a number"})
                continue

            if price <= 0:
                rejected.append({"shop": "A", "id": item_id, "name": name, "reason": "price must be above zero"})
                continue

            in_stock = (row.get("in_stock") or "true").strip().lower() == "true"

            results.append({
                "shop": "A",
                "id": item_id,
                "name": name,
                "price": price,
                "in_stock": in_stock,
            })
    return results, rejected