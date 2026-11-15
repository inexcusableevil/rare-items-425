from datetime import date


def parse_max_price(value):
    if not value.isdecimal() or int(value) <= 0:
        return None
    return int(value)


def matches_item(query, category, max_price, title, item_category, price):
    return (
        query.casefold() in title.casefold()
        and (not category or category.casefold() == item_category.casefold())
        and price <= max_price
    )


def show_result(username, title, is_match):
    print(f"Запрос пользователя {username}, дата: {date.today():%d.%m.%Y}")
    if is_match:
        print(f"Подходящий предмет: {title}")
    else:
        print("Предмет не подходит под указанные условия.")


if __name__ == "__main__":
    username = "Коллекционер"
    title = "Атлас звёздного неба 1960 года"
    item_category = "Книги"
    price = 7500
    print(f"Предмет для проверки: {title} ({item_category}, {price} ₽)")
    query = input("Название или его часть: ").strip()
    category = input("Категория (можно оставить пустой): ").strip()
    price_text = input("Максимальная цена, ₽: ").strip()
    max_price = parse_max_price(price_text)

    if not query:
        print("Введите название или его часть.")
    elif max_price is None:
        print("Введите максимальную цену целым положительным числом.")
    else:
        is_match = matches_item(
            query, category, max_price, title, item_category, price
        )
        show_result(username, title, is_match)
