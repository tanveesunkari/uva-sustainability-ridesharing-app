from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User

# Create your views here.

def home(request):
    return HttpResponse("Accounts app is working!") #this function will print this once called by views.urls.py

def test(request):
    return render(request, 'accounts/login.html') #just for testing
