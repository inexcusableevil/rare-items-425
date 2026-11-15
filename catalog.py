def parse_max_price(value: str) -> int | None:
    """Преобразует корректный бюджет в число."""
    if not value.isdecimal() or len(value) > 9 or int(value) <= 0:
        return None
    return int(value)


def matches_item(
    query: str, category: int | None, max_price: int | None, item: dict
) -> bool:
    """Проверяет предмет по фразе, категории и бюджету."""
    text = f"{item['title']} {item['description']}".casefold()
    return (
        query.casefold() in text
        and (category is None or category == item["category_id"])
        and (max_price is None or item["price"] <= max_price)
    )


def search_items(
    items: list[dict],
    query: str,
    category: int | None = None,
    max_price: int | None = None,
) -> list[dict]:
    """Возвращает совпадения в порядке возрастания цены."""
    matches = [
        item
        for item in items
        if matches_item(query, category, max_price, item)
    ]
    return sorted(matches, key=lambda item: (item["price"], item["id"]))


def find_by_id(records: list[dict], record_id: int) -> dict:
    """Находит запись по номеру или сообщает об ошибке ввода."""
    for record in records:
        if record["id"] == record_id:
            return record
    raise ValueError(f"Запись №{record_id} не найдена.")


def next_id(records: list[dict]) -> int:
    """Выдаёт следующий номер записи в коллекции."""
    return max((record["id"] for record in records), default=0) + 1


def add_item(
    items: list[dict], title: str, description: str, price: int,
    category_id: int,
) -> dict:
    """Создаёт позицию каталога."""
    if not title.strip() or price <= 0:
        raise ValueError("Нужны название предмета и положительная цена.")
    item = {
        "id": next_id(items), "title": title.strip(),
        "description": description.strip(), "price": price,
        "category_id": category_id,
    }
    items.append(item)
    return item
