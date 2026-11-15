from datetime import date

from catalog import find_by_id, next_id
from models.category import Category
from models.search_request import SearchRequest
from models.user import User


def create_request(
    requests: list[SearchRequest], query: str, user: User,
    category: Category | None, max_price: int | None,
) -> SearchRequest:
    """Добавляет активный запрос с датой создания."""
    request = SearchRequest(
        next_id(requests), query, user, category, max_price, date.today()
    )
    requests.append(request)
    return request


def cancel_request(
    requests: list[SearchRequest], request_id: int
) -> None:
    """Отменяет найденный запрос."""
    find_by_id(requests, request_id).cancel()
