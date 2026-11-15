import json
from datetime import date
from pathlib import Path
from tempfile import NamedTemporaryFile

from catalog import find_by_id
from models.category import Category
from models.item import Item
from models.search_request import SearchRequest
from models.user import User

DATA_DIR = Path(__file__).resolve().parent / "data"


def load_records(name: str, directory: Path = DATA_DIR) -> list[dict]:
    """Загружает список записей из JSON."""
    with (directory / f"{name}.json").open(encoding="utf-8") as source:
        records = json.load(source)
    if not isinstance(records, list) or not all(
        isinstance(record, dict) for record in records
    ):
        raise ValueError(f"{name}.json должен содержать список записей.")
    return records


def save_records(
    name: str, records: list[dict], directory: Path = DATA_DIR
) -> None:
    """Записывает JSON и заменяет файл только после успешной записи."""
    target = directory / f"{name}.json"
    with NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=directory, delete=False
    ) as output:
        temporary = Path(output.name)
        try:
            json.dump(records, output, ensure_ascii=False, indent=2)
            output.write("\n")
            output.close()
            temporary.replace(target)
        finally:
            temporary.unlink(missing_ok=True)


def load_catalog(
    directory: Path = DATA_DIR,
) -> tuple[list[Category], list[User], list[Item], list[SearchRequest]]:
    """Восстанавливает объекты и связи между ними из четырёх JSON-файлов."""
    categories = [
        Category(row["id"], row["name"])
        for row in load_records("categories", directory)
    ]
    users = [
        User(row["id"], row["name"], row["email"])
        for row in load_records("users", directory)
    ]
    items = [
        Item(
            row["id"], row["title"], row["description"], row["price"],
            find_by_id(categories, row["category_id"]),
        )
        for row in load_records("items", directory)
    ]
    requests = [
        SearchRequest(
            row["id"], row["query"], find_by_id(users, row["user_id"]),
            find_by_id(categories, row["category_id"])
            if row["category_id"] is not None else None,
            row["max_price"], date.fromisoformat(row["created_on"]),
            row["status"],
        )
        for row in load_records("requests", directory)
    ]
    return categories, users, items, requests
