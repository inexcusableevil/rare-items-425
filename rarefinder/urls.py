from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "Управление сервисом редких предметов"
admin.site.site_title = "Редкие предметы"
admin.site.index_title = "Управление данными"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("homepage.urls")),
    path("items/", include("items.urls")),
    path("requests/", include("wanted.urls")),
]
