from django.urls import path

from . import views

app_name = "service_areas"

urlpatterns = [
    path("", views.service_area_list, name="service_area_list"),
]
