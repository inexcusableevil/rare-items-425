import re

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import DatabaseError
from django.db.models import Q
from django.http import Http404
from django.shortcuts import redirect, render
from django.views.generic import DetailView

from rarefinder.utils import DataMixin
from django.views.decorators.http import require_http_methods

from .forms import ItemCreateForm, ItemSearchForm
from .models import Item


def item_list(request):
    items = Item.objects.select_related("category").all()
    return render(request, "items/list.html", {"items": items})


class ItemDetailView(DataMixin, DetailView):
    model = Item
    template_name = "items/detail.html"
    context_object_name = "item"

    def get_queryset(self):
        return Item.objects.select_related("category")

    def get(self, request, *args, **kwargs):
        try:
            self.object = self.get_object()
        except Http404:
            return render(request, "404.html", {
                "message": "Предмет не найден",
            }, status=404)
        if "pk" in kwargs:
            return redirect(self.object, permanent=True)
        return self.render_to_response(self.get_context_data())

    def get_context_data(self, **kwargs):
        return self.get_mixin_context(
            super().get_context_data(**kwargs), title=self.object.title,
        )


def item_search(request):
    form = ItemSearchForm(request.GET or None)
    items = Item.objects.select_related("category").order_by("price", "pk")
    if form.is_bound:
        if form.is_valid():
            query = form.cleaned_data["q"]
            category = form.cleaned_data["category"]
            price = form.cleaned_data["max_price"]
            if query:
                # Use a literal, Unicode-aware match for Cyrillic in SQLite.
                pattern = re.escape(query)
                items = items.filter(
                    Q(title__iregex=pattern) | Q(description__iregex=pattern)
                )
            if category is not None:
                items = items.filter(category=category)
            if price is not None:
                items = items.filter(price__lte=price)
        else:
            items = items.none()
    return render(request, "items/search.html", {"items": items, "form": form})


@login_required
@require_http_methods(["GET", "POST"])
def item_create(request):
    if request.method == "POST":
        form = ItemCreateForm(request.POST, request.FILES)
        if form.is_valid():
            item = form.save(commit=False)
            image = form.cleaned_data["image"]
            if image:
                item.image.save(image.name, image, save=False)
            try:
                item.save()
            except DatabaseError:
                if image:
                    item.image.delete(save=False)
                raise
            messages.success(request, "Предмет добавлен в каталог.")
            return redirect(item)
    else:
        form = ItemCreateForm()
    return render(request, "items/form.html", {"form": form})
