from django import forms
from .models import *

class CreateRideForm(forms.ModelForm):
    class Meta:
        model = Ride
        fields = ("starting_location_ride", "ending_location_ride", "departure_time_ride", "description_ride", "ride_image", "capacity")
        widgets = {
            "departure_time_ride": forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%d/%m/%Y %H:%M"),
        }

class RequestRideForm(forms.ModelForm):
    class Meta:
        model = RideRequest
        fields = ("starting_location_request", "ending_location_request", "departure_time_request", "description_request")
        widgets = {
            "departure_time_request": forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%d/%m/%Y %H:%M"),
        }