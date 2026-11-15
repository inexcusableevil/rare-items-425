from django.contrib import admin

from rarefinder.admin import CatalogAdmin
from wanted.admin import SearchRequestInline

from .models import User


@admin.register(User)
class UserAdmin(CatalogAdmin):
    list_display = ("name", "email")
    search_fields = ("name", "email")
    inlines = (SearchRequestInline,)
    ordering = ("name", "pk")
    list_per_page = 20
