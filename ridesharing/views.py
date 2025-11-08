from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404

from .models import Ride, RidePassenger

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



@login_required
def my_rides(request):
    # rides I created
    created_rides = Ride.objects.filter(creator_ride=request.user)

    # rides I joined
    joined_rides = (RidePassenger.objects.filter(user=request.user).select_related("ride").order_by("status"))

    return render(request,"ridesharing/my-rides.html",{"created_rides": created_rides,"joined_rides": joined_rides,},)


@login_required
def join_ride(request, ride_id):
    ride = get_object_or_404(Ride, pk=ride_id)
    if request.method == "POST":
        RidePassenger.objects.get_or_create(ride=ride, user=request.user, defaults={"status": "pending"})
        return redirect("my_rides") #function name
    return render(request, "ridesharing/join_ride.html", {"ride": ride})



