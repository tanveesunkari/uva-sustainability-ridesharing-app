from django.shortcuts import render
from django.http import HttpResponse

# Create your views here.

def home(request):
    return HttpResponse("Accounts app is working!") #this function will print this once called by views.urls.py
