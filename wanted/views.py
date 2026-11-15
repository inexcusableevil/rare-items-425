import re
from datetime import date

from django.core.paginator import Paginator
from django.db.models import Count, Max, Min, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, render

from items.models import Category, Item
from users.models import User

from .models import SearchRequest

ORDERINGS = {
    "new": ("-created_on", "-pk"),
    "old": ("created_on", "pk"),
    "user": ("user__name", "-created_on", "-pk"),
}


def filter_requests(records, *, user, category, status, created_on, query):
    if user:
        records = records.filter(user__pk=user)
    if category:
        records = records.filter(category__pk=category)
    if status == SearchRequest.Status.ACTIVE:
        records = records.active()
    elif status:
        records = records.filter(status=status)
    if created_on:
        records = records.filter(created_on=created_on)
    if query:
        records = records.filter(query__iregex=re.escape(query))
    return records


def request_list(request):
    filters = {
        key: request.GET.get(key, "").strip()
        for key in ("user", "category", "status", "created_on",
                    "q", "ordering")
    }
    users = list(User.objects.all())
    categories = list(Category.objects.all())
    allowed_values = {
        "user": {str(user.pk) for user in users},
        "category": {str(category.pk) for category in categories},
        "status": dict(SearchRequest.Status.choices),
        "ordering": ORDERINGS,
    }
    error = ""
    for key, allowed in allowed_values.items():
        if filters[key] and filters[key] not in allowed:
            error = "В фильтрах выбрано неизвестное значение."
    created_on = None
    if filters["created_on"]:
        try:
            created_on = date.fromisoformat(filters["created_on"])
        except ValueError:
            error = "Укажите дату в формате ГГГГ-ММ-ДД."
    if len(filters["q"]) > 200:
        error = "Введите поисковую фразу до 200 символов."

    records = SearchRequest.objects.with_details()
    if error:
        records = records.none()
    else:
        records = filter_requests(
            records, user=filters["user"], category=filters["category"],
            status=filters["status"], created_on=created_on,
            query=filters["q"],
        )
    ordering = ORDERINGS.get(filters["ordering"], ORDERINGS["new"])
    records = records.order_by(*ordering)
    page = Paginator(records, 5).get_page(request.GET.get("page"))
    return render(request, "wanted/list.html", {
        "requests": page.object_list, "page_obj": page, "filters": filters,
        "users": users, "categories": categories, "error": error,
    })


def request_detail(request, pk):
    try:
        record = get_object_or_404(
            SearchRequest.objects.with_details(), pk=pk
        )
    except Http404:
        return render(
            request, "404.html", {"message": "Запрос не найден"}, status=404
        )
    return render(request, "wanted/detail.html", {"record": record})


def statistics(request):
    catalog = Item.objects.aggregate(
        total=Count("pk"), minimum=Min("price"), maximum=Max("price"),
        budget=Count("pk", filter=Q(is_budget=True)),
    )
    records = SearchRequest.objects.all()
    categories = Category.objects.annotate(total=Count("items")).order_by(
        "-total", "name"
    )
    statuses = records.values("status").annotate(total=Count("pk")).order_by(
        "status"
    )
    return render(request, "wanted/statistics.html", {
        "totals": {"items": catalog["total"], "requests": records.count()},
        "active_total": records.active().count(),
        "categories": categories, "statuses": statuses, "prices": catalog,
    })
