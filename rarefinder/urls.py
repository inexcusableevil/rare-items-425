from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "Управление сервисом редких предметов"
admin.site.site_title = "Редкие предметы"
admin.site.index_title = "Управление данными"

urlpatterns = [
    path("users/", include("users.urls")),
    path("admin/", admin.site.urls),
    path("", include("homepage.urls")),
    path("items/", include("items.urls")),
    path("requests/", include("wanted.urls")),
]


if settings.ENABLE_DEBUG_TOOLBAR:
    from debug_toolbar.toolbar import debug_toolbar_urls

    urlpatterns += debug_toolbar_urls()


if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL, document_root=settings.MEDIA_ROOT
    )
