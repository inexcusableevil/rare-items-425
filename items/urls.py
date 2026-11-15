from django.urls import path

from . import views

app_name = "items"
urlpatterns = [
    path("", views.item_list, name="list"),
    path("new/", views.item_create, name="create"),
    path("search/", views.item_search, name="search"),
    path("view/<slug:slug>/", views.item_detail, name="by_slug"),
    path("<int:pk>/", views.item_detail, name="detail"),
]
