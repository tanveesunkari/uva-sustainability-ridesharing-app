from django.urls import path
from . import views

urlpatterns = [
    path("create-ride/", views.create_ride, name="create_ride"),
    path("request-ride", views.request_ride, name="request_ride"),
    path("join/<int:ride_id>/", views.join_ride, name="join_ride"),
    path("my-rides/", views.my_rides, name="my_rides"),
    path("rides/<int:pk>/edit/", views.edit_ride, name="edit_ride"),
    path("rides/<int:pk>/delete/", views.delete_ride, name="delete_ride"),
    path("requests/<int:pk>/edit/", views.edit_request, name="edit_request"),
    path("requests/<int:pk>/delete/", views.delete_request, name="delete_request"),
    path("notifications/<int:pk>/dismiss/", views.clear_notification, name="clear_notification"),
    path("notifications/clear-all/", views.clear_all_notifications, name="clear_all_notifications"),
]