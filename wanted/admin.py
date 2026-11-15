from django.contrib import admin

from rarefinder.admin import CatalogAdmin

from .models import SearchRequest


class SearchRequestInline(admin.TabularInline):
    model = SearchRequest
    fields = ("query", "created_on", "max_price", "status")
    readonly_fields = fields
    extra = 0
    show_change_link = True
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(SearchRequest)
class SearchRequestAdmin(CatalogAdmin):
    list_display = (
        "query", "user", "category", "max_price", "created_on", "status",
    )
    list_filter = ("status", "category", "created_on")
    list_select_related = ("user", "category")
    search_fields = ("query", "user__name", "user__email", "category__name")
    autocomplete_fields = ("user", "category")
    ordering = ("-created_on", "-pk")
    date_hierarchy = "created_on"
    list_per_page = 20
