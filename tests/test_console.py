import pytest

from catalog import add_item, parse_max_price, search_items
from models.category import Category
from models.user import User
from search_requests import cancel_request, create_request
from storage import load_catalog, load_records, save_records


def test_search_respects_category_budget_and_case():
    items = []
    books = Category(1, "Книги")
    first = add_item(items, "Атлас неба", "", 7500, books)
    add_item(items, "Атлас минералов", "", 9300, books)
    add_item(items, "Часы", "Серия Атлас", 7000, Category(2, "Часы"))
    assert search_items(items, "АТЛАС", books, 7500) == [first]


def test_search_orders_matches_by_price():
    items = []
    books = Category(1, "Книги")
    expensive = add_item(items, "Атлас неба", "", 7500, books)
    cheap = add_item(items, "Атлас минералов", "", 6500, books)
    assert search_items(items, "атлас") == [cheap, expensive]


def test_invalid_price():
    assert parse_max_price("0") is None
    assert parse_max_price("семь") is None
    assert parse_max_price("7500") == 7500


def test_request_can_be_cancelled_only_once():
    requests = []
    user = User(1, "Анна", "anna@example.test")
    created = create_request(requests, " Атлас ", user, None, None)
    assert created.query == "Атлас"
    cancel_request(requests, created.id)
    assert created.status == "cancelled"
    with pytest.raises(ValueError, match="уже отменён"):
        cancel_request(requests, created.id)


def test_requests_can_be_saved_and_loaded(tmp_path):
    requests = []
    user = User(1, "Анна", "anna@example.test")
    create_request(requests, "Атлас", user, Category(2, "Часы"), 7000)
    rows = [request.to_record() for request in requests]
    save_records("requests", rows, tmp_path)
    assert load_records("requests", tmp_path) == rows


def test_json_restores_related_objects():
    categories, users, items, requests = load_catalog()
    assert items[0].category is categories[0]
    assert requests[0].user is users[0]
    assert requests[0].matches(items[0])
    assert requests[3].category is None
