from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib.auth import login, logout, authenticate, get_user_model
from django.urls import reverse
from django.contrib import messages
from .forms import ProfileImageForm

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
    ride_list = Ride.objects.all().order_by("departure_time_ride")
    request_list = RideRequest.objects.all().order_by("departure_time_request")

    bg_color = "#ffffff"
    if hasattr(request.user, 'profile'):
        bg_color = request.user.profile.background_color

    context = {"rides": ride_list, "requests": request_list, "bg_color": bg_color}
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
        #SHOULD PROBABLY ADD A CHECK TO ENSURE THE CORRECT ACCOUNT IS BEING DELETED
            #COULD BE THE CASE SOMEONE COULD ACCESS PAGE W/O BEING THE INTENDED USER
        if form.is_valid():
            user = request.user
            logout(request)

            rides = Ride.objects.filter(creator_ride=user) #get all rides this user created
            for ride in rides:
                ride.delete()
            ride_requests = RideRequest.objects.filter(creator_request=user) #get all rides requests this user created
            for ride_request in ride_requests:
                ride_request.delete()

            user.delete() #delete account of user who pressed button
            return redirect("index")
    else:
        form = DeleteAccountForm(instance=request.user)
    return render(request, "accounts/delete-account.html", {"form": form})

def moderator_settings(request):
    # creating a list of users for the moderator view
    user_list = User.objects.all().order_by('first_name')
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