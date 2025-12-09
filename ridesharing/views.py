from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseBadRequest
from django.shortcuts import render, redirect, get_object_or_404
from notifications.models import Notification

from .models import Ride, RideRequest, RidePassenger, RideFlag
from notifications.signals import notify


from ridesharing.forms import CreateRideForm, RequestRideForm

User = get_user_model()

def redirect_back(request, fallback_name="index"):
    referer = request.META.get("HTTP_REFERER")
    if referer:
        return redirect(referer)
    return redirect(fallback_name) 

@login_required
@login_required
def toggle_suspend_user(request, user_id):
    #only mods can suspend/unsuspend
    if request.user.user_type != "moderator":
        messages.error(request, "You are not authorized to perform this action.")
        return redirect("moderator_settings")

    target = get_object_or_404(User, pk=user_id)

    #mods cant suspend themselves
    if target.id == request.user.id:
        messages.error(request, "You cannot suspend your own account.")
        return redirect("moderator_settings")

    if request.method == "POST":
        target.is_suspended = not target.is_suspended
        target.save()

        if target.is_suspended:
            messages.success(request, f"{target.username} has been suspended.")
        else:
            messages.success(request, f"{target.username} has been unsuspended.")

    return redirect("moderator_settings")


# Create your views here.
@login_required
def create_ride(request):
    #block suspended users:
    if getattr(request.user, "is_suspended", False):
        messages.error(request, "You are suspended.")
        return redirect("index")

    if request.method == "POST":
        form = CreateRideForm(request.POST, request.FILES) #added request.FILES here
        if form.is_valid():
            ride = form.save(commit=False)
            ride.creator_ride = request.user
            ride.save()
            return redirect("index")
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, error)
            return render(request, "ridesharing/create-ride.html", {"form": form})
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
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, error)
            return render(request, "ridesharing/request-ride.html", {"form": form})
    else:
        form = RequestRideForm()
    return render(request, "ridesharing/request-ride.html", {"form": form})


@login_required
def flags_page(request, ride_id):

    #only mods can see this
    if getattr(request.user, "user_type", None) != "moderator":
        return redirect("index")

    ride = get_object_or_404(Ride, pk=ride_id)
    flags = ride.flags.select_related("reporter", "handled_by").order_by("-created_at")

    return render(request,"ridesharing/flags-page.html", {'ride': ride, 'flags': flags},)

@login_required
def flag_ride(request, ride_id):
    ride = get_object_or_404(Ride, pk=ride_id)
    if hasattr(ride, "creator_ride") and ride.creator_ride == request.user:
        messages.error(request, "You cannot flag yourself")
        return redirect("index")

    if request.method == "POST":
        reason_code = request.POST.get("reason", "")
        details = request.POST.get("details", "")

        #combine the code and text
        reason_text = f"{reason_code}\n\n{details}".strip()

        flag, created = RideFlag.objects.get_or_create(ride=ride, reporter=request.user, defaults={"reason": reason_text})
        if not created:
            flag.reason = reason_text
            flag.status = "open"
            flag.save()

        ride.is_flagged = True
        ride.save(update_fields=["is_flagged"])


        #use notification system to notify moderators?
        User = get_user_model()
        moderators = User.objects.filter(user_type ="moderator")
        if moderators.exists():
            notify.send(
                request.user,
                recipient=list(moderators),
                verb=f"A user reported a ride by {ride.creator_ride}",
                description=reason_text[:250]
            )

        messages.success(request, "Thank you. Your report has been submitted")

    return redirect("index")



@login_required
def my_rides(request):
    # rides I created
    created_rides = Ride.objects.filter(creator_ride=request.user)

    # rides I joined
    joined_rides = (RidePassenger.objects.filter(user=request.user).select_related("ride").order_by("status"))

    if request.method == "POST":
        action = request.POST.get("action")
        passenger_id = request.POST.get("passenger_id")
        passenger = RidePassenger.objects.get(pk=passenger_id)
        ride = passenger.ride

        if action == "accept":
            accepted = ride.accepted_passengers(passenger)
            if accepted:
                messages.success(request, "Your passenger has been accepted.")
                notify.send(request.user, recipient=passenger.user,
                            verb=f"You have been accepted as a passenger for {request.user.username}'s ride to {ride.ending_location_ride}.")
            else:
                messages.error(request, "Your passenger has been declined.")
                notify.send(request.user, recipient=passenger.user,
                            verb=f"You have been declined as a passenger for {request.user.username}'s ride to {ride.ending_location_ride}.")
        elif action == "reject":
            passenger.status = "rejected"
            passenger.save()
            messages.success(request, "Your passenger has been rejected.")
            notify.send(request.user, recipient=passenger.user,
                        verb=f"You have been rejected as a passenger for {request.user.username}'s ride to {ride.ending_location_ride}.")
        elif action == "remove":
            # Going to remove the passenger from passengers
            passenger.status = "removed"
            passenger.delete()
            notify.send(request.user, recipient=passenger.user,
                        verb=f"You have been removed as a passenger for {request.user.username}'s ride to {ride.ending_location_ride}.")

    return render(request,"ridesharing/my-rides.html",{"created_rides": created_rides,"joined_rides": joined_rides,},)


@login_required
def join_ride(request, ride_id):
    ride = get_object_or_404(Ride, pk=ride_id)
    if request.method == "POST":
        RidePassenger.objects.get_or_create(ride=ride, user=request.user, defaults={"status": "pending"})
        notify.send(request.user, recipient=ride.creator_ride,
                    verb=f"{request.user.username} has requested to join your ride to {ride.ending_location_ride}.")
        return redirect("my_rides") #function name
    return render(request, "ridesharing/join_ride.html", {"ride": ride})

@login_required
def edit_ride(request, pk):
    ride = get_object_or_404(Ride, pk=pk)
    if ride.creator_ride != request.user and request.user.user_type != "moderator":
        return redirect_back(request)

    if request.method == 'POST':
        ride.starting_location_ride = request.POST.get(
            'starting_location_ride', ride.starting_location_ride
        )
        ride.ending_location_ride = request.POST.get(
            'ending_location_ride', ride.ending_location_ride
        )
        ride.description_ride = request.POST.get(
            'description_ride', ride.description_ride
        )
        ride.capacity = request.POST.get('capacity', ride.capacity)

        ride.departure_time_ride = request.POST.get(
            'departure_time_ride', ride.departure_time_ride
        )

        new_image = request.FILES.get('ride_image')
        if new_image:
            ride.ride_image = new_image   

        ride.save()
    return redirect_back(request)

@login_required
def delete_ride(request, pk):
    ride = get_object_or_404(Ride, pk=pk)

    if ride.creator_ride != request.user and request.user.user_type != "moderator":
        return redirect_back(request)

    if request.method == "POST":
        ride.delete()

    return redirect_back(request)

@login_required
def edit_request(request, pk):
    req = get_object_or_404(RideRequest, pk=pk)

    if req.creator_request != request.user and request.user.user_type != "moderator":
        return redirect_back(request)

    if request.method == "POST":
        req.description_request = request.POST.get("description_request")
        req.save()

    return redirect_back(request)


@login_required
def delete_request(request, pk):
    req = get_object_or_404(RideRequest, pk=pk)

    if req.creator_request != request.user and request.user.user_type != "moderator":
        return redirect_back(request)

    if request.method == "POST":
        req.delete()

    return redirect_back(request)

@login_required
def clear_notification(request, pk):
    if request.method == "POST":
        notification = Notification.objects.get(pk=pk, recipient=request.user)
        notification.mark_as_read()
        notification.save()

        redirect_link = request.POST.get("redirect")
        return redirect(redirect_link)
    else:
        return HttpResponseBadRequest("error clearing the notification")

@login_required
def clear_all_notifications(request):
    if request.method == "POST":
        notifications = Notification.objects.filter(recipient=request.user)
        for notification in notifications:
            notification.delete()

        redirect_link = request.POST.get("redirect")
        return redirect(redirect_link)
    else:
        return HttpResponseBadRequest("error clearing the notification")