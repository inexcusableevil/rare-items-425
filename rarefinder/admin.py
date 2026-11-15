import re
from functools import reduce
from operator import or_

from django.contrib import admin
from django.db.models import Q


class CatalogAdmin(admin.ModelAdmin):
    """Ищет русскоязычный текст без учёта регистра в SQLite."""

    def get_search_results(self, request, queryset, search_term):
        fields = self.get_search_fields(request)
        if not fields or not search_term.strip():
            return queryset, False
        pattern = re.escape(search_term.strip())
        conditions = [Q(**{f"{field}__iregex": pattern}) for field in fields]
        return queryset.filter(reduce(or_, conditions)), False
