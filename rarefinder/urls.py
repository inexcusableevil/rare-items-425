from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("homepage.urls")),
    path("items/", include("items.urls")),
    path("requests/", include("wanted.urls")),
]
