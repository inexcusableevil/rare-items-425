class User:
    """Автор поискового запроса."""

    def __init__(self, record_id: int, name: str, email: str) -> None:
        self.id = record_id
        self.name = name
        self.email = email

    def __str__(self) -> str:
        return self.name
