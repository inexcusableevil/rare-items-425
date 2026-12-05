from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from wanted.admin import SearchRequestInline
from .models import User


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    list_display = ("username", "name", "email", "is_staff", "is_active")
    search_fields = ("username", "name", "email")
    inlines = (SearchRequestInline,)
    ordering = ("name", "pk")
    fieldsets = DjangoUserAdmin.fieldsets + (
        ("Коллекционер", {"fields": ("name",)}),
    )
    add_fieldsets = DjangoUserAdmin.add_fieldsets + (
        ("Коллекционер", {"fields": ("name", "email")}),
    )
