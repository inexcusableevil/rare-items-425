from django.urls import path

from . import views

app_name = "wanted"
urlpatterns = [
    path("", views.SearchRequestListView.as_view(), name="list"),
    path("statistics/", views.statistics, name="statistics"),
    path("new/", views.SearchRequestCreateView.as_view(), name="create"),
    path("<int:pk>/", views.SearchRequestDetailView.as_view(), name="detail"),
    path("<int:pk>/edit/", views.SearchRequestUpdateView.as_view(),
         name="edit"),
    path("<int:pk>/cancel/", views.request_cancel, name="cancel"),
]
