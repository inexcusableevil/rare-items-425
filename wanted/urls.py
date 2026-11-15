from django.urls import path

from . import views

app_name = "wanted"
urlpatterns = [
    path("", views.request_list, name="list"),
    path("statistics/", views.statistics, name="statistics"),
    path("new/", views.request_create, name="create"),
    path("<int:pk>/", views.request_detail, name="detail"),
    path("<int:pk>/edit/", views.request_edit, name="edit"),
    path("<int:pk>/cancel/", views.request_cancel, name="cancel"),
]
