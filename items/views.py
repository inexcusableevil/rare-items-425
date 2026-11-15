from django.shortcuts import render

from catalog import parse_max_price
from db.sqlite_store import select


def item_list(request):
    return render(request, "items/list.html", {"items": select("items")})


def item_detail(request, pk):
    rows = select("item", id=pk)
    if not rows:
        return render(
            request, "404.html", {"message": "Предмет не найден"}, status=404
        )
    return render(request, "items/detail.html", {"item": rows[0]})


def item_search(request):
    query = request.GET.get("q", "").strip()
    raw_category = request.GET.get("category", "").strip()
    raw_price = request.GET.get("max_price", "").strip()
    categories = select("categories")
    category = next(
        (row["id"] for row in categories if str(row["id"]) == raw_category),
        None,
    )
    price = parse_max_price(raw_price) if raw_price else None
    error = ""
    if raw_category and category is None:
        error = "Выберите категорию из списка."
    elif raw_price and price is None:
        error = "Укажите положительную цену (до 9 цифр)."
    results = [] if error else select(
        "search_items", q=query, category=category, max_price=price
    )
    return render(request, "items/search.html", {
        "items": results, "categories": categories, "q": query,
        "category": category, "max_price": raw_price, "error": error,
    })
