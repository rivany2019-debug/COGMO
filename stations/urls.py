from django.urls import path
from . import views

urlpatterns = [
    path("health", views.health, name="health"),
    path("stations", views.list_stations, name="list_stations"),
    path("stations/<str:station_id>/summary", views.station_summary, name="station_summary"),
    path("stations/<str:station_id>/series", views.station_series, name="station_series"),
]