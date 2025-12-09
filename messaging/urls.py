from django.urls import path
from . import views

urlpatterns = [
    path('inbox/', views.inbox, name='inbox'),
    path('send/<int:recipient_id>/', views.send_message, name='send_message'),
    path('users/', views.user_list, name='user_list'),
    path('conversation/<str:username>/', views.conversation_view, name='conversation_view'),

    #group messaging urls
    path('groups/create/', views.create_group_conversation, name='create_group_conversation',),
    path('groups/<int:conversation_id>/',views.group_conversation_view,name='group_conversation_view',),
]

