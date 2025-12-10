#Citation:
#AI Use: Generated with ChatGPT on 2025-11-10 Prompt: Help me test view to display user's chosen background color
#AI Use: Generated with ChatGPT on 2025-12-09 Prompt: Debug error with background not saving. Notes: Two conflicting functions were defined



from django.contrib.auth.decorators import login_required
from django.contrib.contenttypes.models import ContentType
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, HttpResponseRedirect, HttpResponseBadRequest
from django.contrib.auth import login, logout, authenticate, get_user_model
from django.urls import reverse
from django.contrib import messages
<<<<<<< HEAD
from notifications.models import Notification
=======
from .forms import ProfileImageForm
>>>>>>> sprint5

from ridesharing.models import Ride, RideRequest
from .models import ProfileImage
from .forms import EditAccountForm, DeleteAccountForm, AccountSetupForm

# Create your views here.
User = get_user_model()

def home(request, pk):
    user = get_object_or_404(User, id=pk)
    return render(request, "accounts/home.html", {"user": user}) #this function will print this once called by views.urls.py

def test(request):
    return render(request, 'accounts/login.html') #just for testing

def index(request):
    from_q = request.GET.get("from")
    to_q = request.GET.get("to")
    date_q = request.GET.get("date")
    driver_q = request.GET.get("driver")

    rides = Ride.objects.all().order_by("departure_time_ride")
    requests_qs = RideRequest.objects.all().order_by("departure_time_request")

    if from_q:
        rides = rides.filter(starting_location_ride__icontains=from_q)
        requests_qs = requests_qs.filter(starting_location_request__icontains=from_q)

    if to_q:
        rides = rides.filter(ending_location_ride__icontains=to_q)
        requests_qs = requests_qs.filter(ending_location_request__icontains=to_q)

    if date_q:
        rides = rides.filter(departure_time_ride__date=date_q)
        requests_qs = requests_qs.filter(departure_time_request__date=date_q)

    if driver_q:
        rides = rides.filter(creator_ride__username__icontains=driver_q)
        requests_qs = requests_qs.filter(creator_request__username__icontains=driver_q)

    bg_color = "#ffffff"
    if request.user.is_authenticated:
        profile, _ = Profile.objects.get_or_create(user=request.user)
        bg_color = profile.background_color

    context = {
        "rides": rides,
        "requests": requests_qs,
        "from_q": from_q or "",
        "to_q": to_q or "",
        "date_q": date_q or "",
        "driver_q": driver_q or "",
        "bg_color": bg_color,
    }

    return render(request, "accounts/index.html", context) #main page when opening app

#for users to change background color <-- customizability

@login_required
def change_bg_color(request):
    if request.method == "POST":
        color = request.POST.get("bg_color", "#ffffff")

        profile, _ = Profile.objects.get_or_create(user=request.user)
        profile.background_color = color
        profile.save()
        return redirect("index")


@login_required
def edit_account(request):
    if request.method == "POST":
        form = EditAccountForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Account updated successfully")
            return redirect("home", pk=request.user.pk)
    else:
        form = EditAccountForm(instance=request.user)

    return render(request, "accounts/edit-account.html", {"form": form})

def setup(request):
    if request.method == "POST":
        form = AccountSetupForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            request.user.save()
            return redirect("home", pk=request.user.pk)
    else:
        default_username = (request.user.first_name + request.user.last_name).strip()
        form = AccountSetupForm(instance=request.user, initial={"username": default_username})

    return render(request, "accounts/setup.html", {"form": form})

@login_required
def delete_account(request):
    if request.method == "POST":
        form = DeleteAccountForm(request.POST, instance=request.user)
        if form.is_valid():
            user = request.user

            rides = Ride.objects.filter(creator_ride=user) #get all rides this user created
            for ride in rides:
                ride.delete()
            ride_requests = RideRequest.objects.filter(creator_request=user) #get all rides requests this user created
            for ride_request in ride_requests:
                ride_request.delete()

            ct = ContentType.objects.get_for_model(request.user)
            notifs = Notification.objects.filter(actor_content_type=ct, actor_object_id=request.user.pk)
            for notif in notifs:
                notif.delete()

            logout(request)
            user.delete() #delete account of user who pressed button
            return redirect("index")
    else:
        form = DeleteAccountForm(instance=request.user)
    return render(request, "accounts/delete-account.html", {"form": form})

def moderator_settings(request):
    # creating a list of users for the moderator view
    user_list = User.objects.all().order_by('username')
    context = {"users": user_list}
    return render(request, "accounts/moderator-settings.html", context) #moderator control panel for special functions

def promote_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    user.user_type = "moderator"
    user.save()
    return redirect(reverse("moderator_settings"))

def demote_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    user.user_type = "student"
    user.save()
    return redirect(reverse("moderator_settings"))

def delete_user(request, user_id):
    if request.user.user_type != "moderator":
        messages.error(request, "You cannot delete user account")
        return redirect('index')

    user = get_object_or_404(User, pk=user_id)

    if user.id == request.user.id:
        messages.error(request, "You cannot delete your own account from here.")
        return redirect('moderator_settings')

    if user.user_type == 'moderator':
        messages.error(request, "You cannot delete another moderator account from here.")
        return redirect('moderator_settings')

    if request.method == "POST":
        user.delete()
        messages.success(request, "Account deleted successfully")
        return redirect('moderator_settings')

    return redirect("moderator_settings")
@login_required
def upload_profile_picture(request):
    if request.method == 'POST':
        profile_picture = request.FILES.get('profile_picture')
        if profile_picture:
            request.user.profile_picture = profile_picture
            request.user.save()
            messages.success(request, "Profile picture uploaded successfully!")
            return redirect("home", pk=request.user.pk)  # or wherever you want to redirect
        else:
            messages.error(request, "No file selected.")
    return render(request, 'accounts/upload_profile_picture.html')

@login_required
<<<<<<< HEAD
def clear_notification(request, pk):
    if request.method == "POST":
        notification = Notification.objects.get(pk=pk, recipient=request.user)
        notification.delete()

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
=======
def edit_profile_image(request):
    profile_image = request.user.profile_image  # thanks to OneToOne + signal

    if request.method == "POST":
        form = ProfileImageForm(request.POST, request.FILES, instance=profile_image)
        
        if form.is_valid():
            form.save()
            return redirect("account_settings")  # change if your profile/settings page is named differently
    else:
        form = ProfileImageForm(instance=profile_image)

    return render(request, "accounts/edit_profile_image.html", {"form": form})


import boto3
from django.http import JsonResponse, HttpResponseForbidden
from django.conf import settings
from .models import ProfileImage
from django.contrib.auth.decorators import login_required

@login_required
def get_profile_image_url(request, user_id):
    try:
        profile_image = ProfileImage.objects.get(user__id=user_id)
    except ProfileImage.DoesNotExist:
        return HttpResponseForbidden("No profile image found.")

    # Visibility rules
    if profile_image.visibility == "private" and request.user.id != user_id:
        return HttpResponseForbidden("You do not have permission to view this image.")

    # Generate signed URL
    s3 = boto3.client(
        's3',
        aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
        aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
        region_name=settings.AWS_S3_REGION_NAME
    )

    url = s3.generate_presigned_url(
        ClientMethod='get_object',
        Params={
            'Bucket': settings.AWS_STORAGE_BUCKET_NAME,
            'Key': profile_image.image_file.name
        },
        ExpiresIn=300  # URL valid for 5 minutes
    )

    return JsonResponse({"url": url})
>>>>>>> sprint5
