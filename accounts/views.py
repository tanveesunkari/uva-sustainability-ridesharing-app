from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib.auth import login, logout, authenticate, get_user_model

# Create your views here.
User = get_user_model()

def home(request):
    return render(request, "accounts/home.html") #this function will print this once called by views.urls.py

def test(request):
    return render(request, 'accounts/login.html') #just for testing

def index(request):
    return render(request, "accounts/index.html") #main page when opening app

def moderator_settings(request):
    # creating a list of users for the moderator view
    user_list = User.objects.all().order_by('first_name')
    context = {"users": user_list}
    return render(request, "accounts/moderator-settings.html", context) #moderator control panel for special functions