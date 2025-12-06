from django.urls import path
from . import views

urlpatterns = [
    path('inbox/', views.inbox, name='inbox'),
    path('send/<int:recipient_id>/', views.send_message, name='send_message'),
    path('users/', views.user_list, name='user_list'),
    path('conversation/<str:username>/', views.conversation_view, name='conversation_view'),
    path("notifications/<int:pk>/dismiss/", views.clear_notification, name="clear_notification"),
    path("notifications/clear-all/", views.clear_all_notifications, name="clear_all_notifications"),
]
