from datetime import date

from catalog import find_by_id, next_id


def create_request(
    requests: list[dict],
    query: str,
    user_id: int,
    category_id: int | None,
    max_price: int | None,
) -> dict:
    """Добавляет активный запрос с датой создания."""
    if not query.strip():
        raise ValueError("Введите название или его часть.")
    if max_price is not None and max_price <= 0:
        raise ValueError("Максимальная цена должна быть положительной.")
    request = {
        "id": next_id(requests), "query": query.strip(), "user_id": user_id,
        "category_id": category_id, "max_price": max_price,
        "created_on": date.today().isoformat(), "status": "active",
    }
    requests.append(request)
    return request


def cancel_request(requests: list[dict], request_id: int) -> None:
    """Отменяет запрос, сохраняя его в истории."""
    request = find_by_id(requests, request_id)
    if request["status"] != "active":
        raise ValueError("Запрос уже отменён.")
    request["status"] = "cancelled"
