import re

from django.core.paginator import Paginator
from django.db.models import Count, Max, Min, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, render

from items.models import Category, Item

from .forms import ORDERINGS, RequestFilterForm
from .models import SearchRequest


def filter_requests(records, *, user, category, status, created_on, query):
    if user:
        records = records.filter(user__pk=user.pk)
    if category:
        records = records.filter(category__pk=category.pk)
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
    form = RequestFilterForm(request.GET or None)
    records = SearchRequest.objects.with_details()
    ordering = ORDERINGS["new"]
    if form.is_bound:
        if form.is_valid():
            filters = form.cleaned_data
            records = filter_requests(
                records, user=filters["user"], category=filters["category"],
                status=filters["status"], created_on=filters["created_on"],
                query=filters["q"],
            )
            ordering = ORDERINGS.get(filters["ordering"], ordering)
        else:
            records = records.none()

    page = Paginator(records.order_by(*ordering), 5).get_page(
        request.GET.get("page")
    )
    return render(request, "wanted/list.html", {
        "requests": page.object_list, "page_obj": page, "form": form,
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
