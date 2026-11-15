from copy import copy

from catalog import add_item, find_by_id, parse_max_price, search_items
from models.category import Category
from models.item import Item
from models.user import User
from search_requests import cancel_request, create_request
from storage import load_catalog, save_records


def input_price(required: bool = False) -> int | None:
    """Читает обязательную или необязательную цену."""
    value = input("Цена в рублях: ").strip()
    if not value and not required:
        return None
    price = parse_max_price(value)
    if price is None:
        raise ValueError("Введите положительную цену (до 9 цифр).")
    return price


def choose_id(
    records: list[Category] | list[User], optional: bool = False
) -> int | None:
    """Показывает справочник и читает номер выбранной записи."""
    for record in records:
        print(f"{record.id}. {record.name}")
    prompt = "Номер (Enter — любая категория): " if optional else "Номер: "
    raw_id = input(prompt).strip()
    if optional and not raw_id:
        return None
    return find_by_id(records, int(raw_id)).id


def show_items(items: list[Item]) -> None:
    """Выводит позиции каталога."""
    if not items:
        print("Подходящих предметов нет.")
    for item in items:
        print(item)


def main() -> None:
    """Запускает консольное меню."""
    try:
        categories, users, items, requests = load_catalog()
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Ошибка загрузки данных: {error}")
        return

    while True:
        print("\n1. Каталог  2. Найти предмет  3. Добавить предмет")
        print("4. Сохранить запрос  5. История  6. Отменить  0. Выход")
        try:
            choice = input("Действие: ").strip()
            if choice == "0":
                return
            if choice == "1":
                show_items(search_items(items, ""))
            elif choice == "2":
                query = input("Поисковая фраза: ").strip()
                category_id = choose_id(categories, optional=True)
                category = (
                    find_by_id(categories, category_id) if category_id
                    else None
                )
                print("Укажите максимальную цену или нажмите Enter.")
                results = search_items(items, query, category, input_price())
                show_items(results)
            elif choice == "3":
                title = input("Название: ")
                description = input("Описание: ")
                price = input_price(required=True)
                category = find_by_id(categories, choose_id(categories))
                updated = items.copy()
                add_item(updated, title, description, price, category)
                save_records("items", [item.to_record() for item in updated])
                items = updated
                print("Предмет добавлен.")
            elif choice == "4":
                query = input("Что вы ищете? ")
                user = find_by_id(users, choose_id(users))
                category_id = choose_id(categories, optional=True)
                category = (
                    find_by_id(categories, category_id) if category_id
                    else None
                )
                print("Укажите максимальную цену или нажмите Enter.")
                updated = requests.copy()
                saved = create_request(
                    updated, query, user, category, input_price()
                )
                save_records(
                    "requests", [record.to_record() for record in updated]
                )
                requests = updated
                print(f"Запрос №{saved.id} сохранён.")
            elif choice == "5":
                if not requests:
                    print("Сохранённых запросов нет.")
                for record in requests:
                    print(record)
            elif choice == "6":
                updated = [copy(record) for record in requests]
                cancel_request(updated, int(input("Номер запроса: ")))
                save_records(
                    "requests", [record.to_record() for record in updated]
                )
                requests = updated
                print("Запрос отменён.")
            else:
                print("Выберите действие из меню.")
        except (OSError, ValueError) as error:
            print(f"Ошибка: {error}")
        except (EOFError, KeyboardInterrupt):
            print()
            return


if __name__ == "__main__":
    main()
