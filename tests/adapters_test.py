import json

from adapters.shop_a import read_shop_a
from adapters.shop_b import read_shop_b
from unittest.mock import MagicMock, patch

from adapters.shop_c import read_shop_c


def test_shop_a_keeps_good_items_and_rejects_bad_ones(tmp_path):
    path = tmp_path / "a.csv"
    path.write_text(
        "id,item,price,in_stock\n"
        "A-01,Roll,120,true\n"
        "A-02,Dosa,,true\n"
        "A-03,Coffee,abc,true\n"
        "A-04,Lassi,-50,false\n"
        ",No ID,40,true\n"
    )

    items, rejected = read_shop_a(path)

    assert items == [{"shop": "A", "id": "A-01", "name": "Roll", "price": 120.0, "in_stock": True}]
    assert [r["name"] for r in rejected] == ["Dosa", "Coffee", "Lassi", "No ID"]
    assert rejected[-1]["reason"] == "id is missing"


def test_shop_b_converts_paise_and_availability(tmp_path):
    path = tmp_path / "b.json"
    path.write_text(json.dumps([
        {"product": {"id": "B-01", "title": "Momos", "cost_paise": 12050, "available": False}}
    ]))

    items, rejected = read_shop_b(path)

    assert items == [{"shop": "B", "id": "B-01", "name": "Momos", "price": 120.5, "in_stock": False}]
    assert rejected == []


def test_shop_b_rejects_missing_price_and_id(tmp_path):
    path = tmp_path / "b.json"
    path.write_text(json.dumps([
        {"product": {"id": "B-03", "title": "Thukpa"}},
        {"product": {"title": "Nameless ID", "cost_paise": 5000}},
    ]))

    items, rejected = read_shop_b(path)

    assert items == []
    assert rejected[0]["reason"] == "price is missing or not a number"
    assert rejected[1]["reason"] == "id is missing"

def test_shop_c_parses_valid_and_rejects_bad_items():
    mock_response = MagicMock(status_code=200)
    mock_response.json.return_value = [
        {"id": 1, "title": "Cotton T-Shirt", "price": 19.99},
        {"id": 2, "title": "Broken Price Item", "price": -10},
        {"title": "Missing ID Item", "price": 25.0},
    ]

    with patch("adapters.shop_c.requests.get", return_value=mock_response):
        items, rejected = read_shop_c("https://example.com/products")

    assert items == [{"shop": "C", "id": "1", "name": "Cotton T-Shirt", "price": 19.99, "in_stock": True}]
    assert [r["name"] for r in rejected] == ["Broken Price Item", "Missing ID Item"]
    assert rejected[0]["reason"] == "price must be above zero"
    assert rejected[1]["reason"] == "id is missing"


def test_shop_c_retries_on_429_and_succeeds():
    rate_limited = MagicMock(status_code=429)
    success = MagicMock(status_code=200)
    success.json.return_value = [{"id": 10, "title": "Backpack", "price": 49.5}]

    with (
        patch("adapters.shop_c.requests.get", side_effect=[rate_limited, success]) as mock_get,
        patch("adapters.shop_c.time.sleep") as mock_sleep,
    ):
        items, rejected = read_shop_c("https://example.com/products")

    assert mock_get.call_count == 2
    mock_sleep.assert_called_once_with(1)
    assert items == [{"shop": "C", "id": "10", "name": "Backpack", "price": 49.5, "in_stock": True}]
    assert rejected == []