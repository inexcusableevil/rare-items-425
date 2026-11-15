from models.category import Category


class Item:
    """Предмет из каталога."""

    def __init__(
        self, record_id: int, title: str, description: str,
        price: int, category: Category,
    ) -> None:
        if not title.strip() or price <= 0:
            raise ValueError("Нужны название предмета и положительная цена.")
        self.id = record_id
        self.title = title.strip()
        self.description = description.strip()
        self.price = price
        self.category = category

    def __str__(self) -> str:
        return f"{self.id}. {self.title} · {self.category} · {self.price} ₽"

    def matches(
        self, query: str, category: Category | None, max_price: int | None
    ) -> bool:
        """Проверяет предмет по фразе, категории и бюджету."""
        text = f"{self.title} {self.description}".casefold()
        return (
            query.casefold() in text
            and (category is None or category.id == self.category.id)
            and (max_price is None or self.price <= max_price)
        )

    def to_record(self) -> dict:
        return {
            "id": self.id, "title": self.title,
            "description": self.description, "price": self.price,
            "category_id": self.category.id,
        }
