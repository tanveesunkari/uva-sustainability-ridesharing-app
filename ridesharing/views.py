from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect

from ridesharing.forms import CreateRideForm, RequestRideForm


# Create your views here.
@login_required
def create_ride(request):
    if request.method == "POST":
        form = CreateRideForm(request.POST, request.FILES) #added request.FILES here
        if form.is_valid():
            ride = form.save(commit=False)
            ride.creator_ride = request.user
            ride.save()
            return redirect("index")
    else:
        form = CreateRideForm()

    return render(request, "ridesharing/create-ride.html", {"form": form})

@login_required
def request_ride(request):
    if request.method == "POST":
        form = RequestRideForm(request.POST)
        if form.is_valid():
            ride_request = form.save(commit=False)
            ride_request.creator_request = request.user
            ride_request.save()
            return redirect("index")
    else:
        form = RequestRideForm()
    return render(request, "ridesharing/request-ride.html", {"form": form})