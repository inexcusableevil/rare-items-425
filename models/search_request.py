from datetime import date

from models.category import Category
from models.item import Item
from models.user import User


class SearchRequest:
    """Поисковый запрос коллекционера."""

    def __init__(
        self, record_id: int, query: str, user: User,
        category: Category | None, max_price: int | None,
        created_on: date, status: str = "active",
    ) -> None:
        if not query.strip():
            raise ValueError("Введите название или его часть.")
        if max_price is not None and max_price <= 0:
            raise ValueError("Максимальная цена должна быть положительной.")
        if status not in {"active", "cancelled"}:
            raise ValueError("Неизвестный статус запроса.")
        self.id = record_id
        self.query = query.strip()
        self.user = user
        self.category = category
        self.max_price = max_price
        self.created_on = created_on
        self.status = status

    def __str__(self) -> str:
        status = "активен" if self.status == "active" else "отменён"
        return (
            f"{self.id}. {self.query} · {self.user}"
            f" · {self.created_on} · {status}"
        )

    def cancel(self) -> None:
        """Отменяет активный запрос."""
        if self.status != "active":
            raise ValueError("Запрос уже отменён.")
        self.status = "cancelled"

    def matches(self, item: Item) -> bool:
        """Проверяет, удовлетворяет ли предмет условиям запроса."""
        return item.matches(self.query, self.category, self.max_price)

    def to_record(self) -> dict:
        return {
            "id": self.id, "query": self.query, "user_id": self.user.id,
            "category_id": self.category.id if self.category else None,
            "max_price": self.max_price,
            "created_on": self.created_on.isoformat(), "status": self.status,
        }
