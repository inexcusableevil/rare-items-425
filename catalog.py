from typing import TypeVar

from models.category import Category
from models.item import Item
from models.search_request import SearchRequest
from models.user import User

Record = TypeVar("Record", Category, Item, SearchRequest, User)


def parse_max_price(value: str) -> int | None:
    """Преобразует корректный бюджет в число."""
    if not value.isdecimal() or len(value) > 9 or int(value) <= 0:
        return None
    return int(value)


def search_items(
    items: list[Item],
    query: str,
    category: Category | None = None,
    max_price: int | None = None,
) -> list[Item]:
    """Возвращает совпадения в порядке возрастания цены."""
    matches = [
        item for item in items if item.matches(query, category, max_price)
    ]
    return sorted(matches, key=lambda item: (item.price, item.id))


def find_by_id(records: list[Record], record_id: int) -> Record:
    """Находит запись по номеру или сообщает об ошибке ввода."""
    for record in records:
        if record.id == record_id:
            return record
    raise ValueError(f"Запись №{record_id} не найдена.")


def next_id(records: list[Record]) -> int:
    """Выдаёт следующий номер записи в коллекции."""
    return max((record.id for record in records), default=0) + 1


def add_item(
    items: list[Item], title: str, description: str, price: int,
    category: Category,
) -> Item:
    """Создаёт позицию каталога."""
    item = Item(next_id(items), title, description, price, category)
    items.append(item)
    return item
