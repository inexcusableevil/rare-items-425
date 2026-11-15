import pytest

from catalog import add_item, parse_max_price, search_items
from search_requests import cancel_request, create_request
from storage import load_records, save_records


def test_search_respects_category_budget_and_case():
    items = []
    first = add_item(items, "Атлас неба", "", 7500, 1)
    add_item(items, "Атлас минералов", "", 9300, 1)
    add_item(items, "Часы", "Серия Атлас", 7000, 2)
    assert search_items(items, "АТЛАС", 1, 7500) == [first]


def test_search_orders_matches_by_price():
    items = []
    expensive = add_item(items, "Атлас неба", "", 7500, 1)
    cheap = add_item(items, "Атлас минералов", "", 6500, 1)
    assert search_items(items, "атлас") == [cheap, expensive]


def test_invalid_price():
    assert parse_max_price("0") is None
    assert parse_max_price("семь") is None
    assert parse_max_price("7500") == 7500


def test_request_can_be_cancelled_only_once():
    requests = []
    created = create_request(requests, " Атлас ", 1, None, None)
    assert created["query"] == "Атлас"
    cancel_request(requests, created["id"])
    assert created["status"] == "cancelled"
    with pytest.raises(ValueError, match="уже отменён"):
        cancel_request(requests, created["id"])


def test_requests_can_be_saved_and_loaded(tmp_path):
    requests = []
    create_request(requests, "Атлас", 1, 2, 7000)
    save_records("requests", requests, tmp_path)
    assert load_records("requests", tmp_path) == requests
