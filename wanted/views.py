import re

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import IntegrityError, transaction
from django.db.models import Count, Max, Min, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from items.models import Category, Item
from rarefinder.utils import DataMixin
from .forms import ORDERINGS, RequestFilterForm, SearchRequestForm
from .models import SearchRequest


class SearchRequestListView(LoginRequiredMixin, DataMixin, ListView):
    model = SearchRequest
    template_name = "wanted/list.html"
    context_object_name = "requests"
    title_page = "Активные поисковые запросы"
    extra_context = {"page_description": "Фильтрация и сортировка запросов"}
    allow_empty = True

    def get_queryset(self):
        self.filter_form = RequestFilterForm(self.request.GET or None)
        records = SearchRequest.objects.active().with_details()
        if not self.request.user.has_perm("wanted.view_searchrequest"):
            records = records.filter(user=self.request.user)
        ordering = ORDERINGS["new"]
        if self.filter_form.is_bound:
            if not self.filter_form.is_valid():
                return records.none()
            data = self.filter_form.cleaned_data
            if data["category"]:
                records = records.filter(category=data["category"])
            if data["created_on"]:
                records = records.filter(created_on=data["created_on"])
            if data["q"]:
                records = records.filter(query__iregex=re.escape(data["q"]))
            ordering = ORDERINGS.get(data["ordering"], ordering)
        return records.order_by(*ordering)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(context, form=self.filter_form)


class RequestAccessMixin:
    permission_name = "wanted.view_searchrequest"

    def get_queryset(self):
        records = SearchRequest.objects.with_details()
        if not self.request.user.has_perm(self.permission_name):
            records = records.filter(user=self.request.user)
        return records


class SearchRequestDetailView(LoginRequiredMixin, RequestAccessMixin,
                              DataMixin, DetailView):
    model = SearchRequest
    template_name = "wanted/detail.html"
    context_object_name = "record"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        owner = self.object.user_id == self.request.user.pk
        return self.get_mixin_context(
            context, title=self.object.query,
            can_edit=owner or self.request.user.has_perm(
                "wanted.change_searchrequest"),
            can_cancel=owner or self.request.user.has_perm(
                "wanted.cancel_searchrequest"),
        )

    def get(self, request, *args, **kwargs):
        try:
            return super().get(request, *args, **kwargs)
        except Http404:
            return render(request, "404.html", {
                "message": "Запрос не найден",
            }, status=404)


class SearchRequestFormMixin(DataMixin):
    model = SearchRequest
    form_class = SearchRequestForm
    template_name = "wanted/form.html"
    context_object_name = "record"
    http_method_names = ["get", "post", "head", "options"]

    def form_valid(self, form):
        try:
            with transaction.atomic():
                response = super().form_valid(form)
        except IntegrityError:
            if not form.instance.has_active_duplicate():
                raise
            form.add_error(None, SearchRequest.DUPLICATE_MESSAGE)
            return self.form_invalid(form)
        messages.success(self.request, "Запрос сохранён.")
        return response


class SearchRequestCreateView(LoginRequiredMixin,
                              SearchRequestFormMixin, CreateView):
    title_page = "Новый поисковый запрос"

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        # До is_valid(): проверка дубликатов уже должна знать владельца.
        form.instance.user = self.request.user
        return form

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)


class SearchRequestUpdateView(LoginRequiredMixin, RequestAccessMixin,
                              SearchRequestFormMixin, UpdateView):
    title_page = "Редактирование поискового запроса"

    permission_name = "wanted.change_searchrequest"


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


@require_POST
@login_required
def request_cancel(request, pk):
    records = SearchRequest.objects.all()
    if not request.user.has_perm("wanted.cancel_searchrequest"):
        records = records.filter(user=request.user)
    record = get_object_or_404(records, pk=pk)
    if record.cancel():
        messages.success(request, "Запрос отменён.")
    return redirect(record)
