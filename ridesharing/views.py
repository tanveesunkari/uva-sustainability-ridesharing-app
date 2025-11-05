from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect

from ridesharing.forms import CreateRideForm


# Create your views here.
@login_required
def create_ride(request):
    if request.method == "POST":
        form = CreateRideForm(request.POST)
        if form.is_valid():
            ride = form.save(commit=False)
            ride.creator = request.user
            ride.save()
            return redirect("index")
    else:
        form = CreateRideForm()

    return render(request, "ridesharing/create-ride.html", {"form": form})

@login_required
def request_ride(request):
    return render(request, "ridesharing/request-ride.html")