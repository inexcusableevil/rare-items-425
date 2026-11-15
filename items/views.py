import re

from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from catalog import parse_max_price

from .models import Category, Item


def item_list(request):
    items = Item.objects.select_related("category").all()
    return render(request, "items/list.html", {"items": items})


def item_detail(request, pk=None, slug=None):
    lookup = {"pk": pk} if pk is not None else {"slug": slug}
    try:
        item = get_object_or_404(
            Item.objects.select_related("category"), **lookup
        )
    except Http404:
        return render(
            request, "404.html", {"message": "Предмет не найден"}, status=404
        )
    if pk is not None:
        return redirect(item, permanent=True)
    return render(request, "items/detail.html", {"item": item})


def item_search(request):
    query = request.GET.get("q", "").strip()
    raw_category = request.GET.get("category", "").strip()
    raw_price = request.GET.get("max_price", "").strip()
    categories = list(Category.objects.all())
    category = next(
        (entry.pk for entry in categories if str(entry.pk) == raw_category),
        None,
    )
    price = parse_max_price(raw_price) if raw_price else None
    error = ""
    if len(query) > 200:
        error = "Введите поисковую фразу до 200 символов."
    elif raw_category and category is None:
        error = "Выберите категорию из списка."
    elif raw_price and price is None:
        error = "Укажите положительную цену (до 9 цифр)."

    items = Item.objects.select_related("category").order_by("price", "pk")
    if query:
        # SQLite's LIKE does not ignore case for Cyrillic. Match a literal
        # substring through Django's Unicode-aware SQLite REGEXP instead.
        pattern = re.escape(query)
        items = items.filter(
            Q(title__iregex=pattern) | Q(description__iregex=pattern)
        )
    if category is not None:
        items = items.filter(category__pk=category)
    if price is not None:
        items = items.filter(price__lte=price)
    return render(request, "items/search.html", {
        "items": items.none() if error else items,
        "categories": categories, "q": query, "category": category,
        "max_price": raw_price, "error": error,
    })
