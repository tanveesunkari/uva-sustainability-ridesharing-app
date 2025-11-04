from django.contrib.auth.decorators import login_required
from django.shortcuts import render

# Create your views here.
@login_required
def create_ride(request):
    return render(request, "ridesharing/create-ride.html")

@login_required
def request_ride(request):
    return render(request, "ridesharing/request-ride.html")