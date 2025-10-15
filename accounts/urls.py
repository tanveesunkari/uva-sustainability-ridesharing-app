from django.urls import path #used in the main project urls.py file
from . import views #importing our views file from our current directory

urlpatterns = [
    path("accounts/", views.home, name="home"), #when we search /accounts/... it will call home in our views file
    path("", views.test, name="accounts"),  # when we search /accounts/... it will call home in our views file

    path("google-login/", views.home, name="google_login_test"),

]