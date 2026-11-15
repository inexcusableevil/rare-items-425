from django.urls import path

from . import views

app_name = "wanted"
urlpatterns = [
    path("", views.request_list, name="list"),
    path("statistics/", views.statistics, name="statistics"),
    path("<int:pk>/", views.request_detail, name="detail"),
]
