import json
from pathlib import Path
from tempfile import NamedTemporaryFile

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
