import re

from django.contrib import messages
from django.core.paginator import Paginator
from django.db import IntegrityError
from django.db.models import Count, Max, Min, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_POST

from items.models import Category, Item

from .forms import ORDERINGS, RequestFilterForm, SearchRequestForm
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


@require_http_methods(["GET", "POST"])
def request_create(request):
    return request_form(request)


@require_http_methods(["GET", "POST"])
def request_edit(request, pk):
    record = get_object_or_404(SearchRequest.objects.with_details(), pk=pk)
    return request_form(request, record)


def request_form(request, record=None):
    data = request.POST if request.method == "POST" else None
    form = SearchRequestForm(data, instance=record)
    if request.method == "POST" and form.is_valid():
        try:
            entry = form.save(commit=False)
            if record is None:
                entry.save()
            else:
                entry.save(update_fields=("query", "category", "max_price"))
        except IntegrityError:
            if not form.instance.has_active_duplicate():
                raise
            form.add_error(None, SearchRequest.DUPLICATE_MESSAGE)
        else:
            messages.success(request, "Запрос сохранён.")
            return redirect("wanted:detail", pk=entry.pk)
    context = {"form": form, "record": record}
    return render(request, "wanted/form.html", context)


@require_POST
def request_cancel(request, pk):
    record = get_object_or_404(SearchRequest, pk=pk)
    cancelled = SearchRequest.objects.active().filter(pk=record.pk).update(
        status=SearchRequest.Status.CANCELLED
    )
    if cancelled:
        messages.success(request, "Запрос отменён.")
    return redirect("wanted:detail", pk=record.pk)
