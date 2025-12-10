from django.urls import path, include #used in the main project urls.py file
from . import views #importing our views file from our current directory


urlpatterns = [
    path("profile/<int:pk>", views.home, name="home"), #when we search /accounts/... it will call home in our views file
    path("", views.index, name="index"),  # when we search /accounts/... it will call home in our views file
    path('messages/', include('messaging.urls')), #added messaging urls
    path("google-login/", views.home, name="google_login_test"),
    path("edit-account/", views.edit_account, name="edit_account"),
    path("setup/", views.setup, name="setup"),
    path("delete-account/", views.delete_account, name="delete_account"),
    path("moderator-settings/", views.moderator_settings, name="moderator_settings"), #pulls up moderator control panel
    path("moderator-settings/promote-user/<int:user_id>", views.promote_user, name="promote_user"),
    path("moderator-settings/demote-user/<int:user_id>", views.demote_user, name="demote_user"),
<<<<<<< HEAD

    path("moderator-settings/delete-user/<int:user_id>/", views.delete_user, name="delete_user_account"),

    path('upload-profile-picture/', views.upload_profile_picture, name='upload_profile_picture'),
=======
    path('upload-profile-picture/', views.upload_profile_picture, name='upload_profile_picture'),
    path("edit-profile-image/", views.edit_profile_image, name="edit_profile_image"),
    path("profile-image-url/<int:user_id>/", views.get_profile_image_url, name="get_profile_image_url"),
>>>>>>> sprint5
    path("change-bg-color/", views.change_bg_color, name="change_bg_color"),
    path("notifications/<int:pk>/dismiss/", views.clear_notification, name="clear_notification"),
    path("notifications/clear-all/", views.clear_all_notifications, name="clear_all_notifications"),

]