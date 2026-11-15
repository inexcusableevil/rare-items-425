from django.contrib import admin

from rarefinder.admin import CatalogAdmin
from wanted.admin import SearchRequestInline

from .models import Category, Item


class ItemInline(admin.TabularInline):
    model = Item
    fields = ("title", "price")
    readonly_fields = fields
    extra = 0
    show_change_link = True
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Category)
class CategoryAdmin(CatalogAdmin):
    list_display = ("name",)
    search_fields = ("name",)
    inlines = (ItemInline, SearchRequestInline)
    ordering = ("name",)
    list_per_page = 20


@admin.register(Item)
class ItemAdmin(CatalogAdmin):
    list_display = ("title", "category", "price", "is_budget")
    list_filter = ("category", "is_budget")
    list_select_related = ("category",)
    search_fields = ("title", "description", "category__name")
    autocomplete_fields = ("category",)
    prepopulated_fields = {"slug": ("title",)}
    ordering = ("price", "pk")
    list_per_page = 20
