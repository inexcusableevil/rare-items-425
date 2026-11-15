from django.shortcuts import render

from catalog import find_by_id, search_items
from storage import load_catalog


def item_list(request):
    _, _, items, _ = load_catalog()
    context = {"items": search_items(items, "")}
    return render(request, "items/list.html", context)


def item_detail(request, pk):
    _, _, items, _ = load_catalog()
    try:
        item = find_by_id(items, pk)
    except ValueError:
        return render(
            request, "404.html", {"message": "Предмет не найден"}, status=404
        )
    return render(request, "items/detail.html", {"item": item})
