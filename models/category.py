class Category:
    """Рубрика каталога."""

    def __init__(self, record_id: int, name: str) -> None:
        self.id = record_id
        self.name = name

    def __str__(self) -> str:
        return self.name
