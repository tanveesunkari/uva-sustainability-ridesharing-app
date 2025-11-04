from django.urls import path
from . import views

urlpatterns = [
    path("create-ride/", views.create_ride, name="create_ride"),
    path("request-ride", views.request_ride, name="request_ride"),
]