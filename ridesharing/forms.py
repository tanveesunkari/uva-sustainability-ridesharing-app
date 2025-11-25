from django import forms
from .models import *

class CreateRideForm(forms.ModelForm):
    class Meta:
        model = Ride
        fields = ("starting_location_ride",
                  "ending_location_ride",
                  "departure_time_ride",
                  "description_ride",
                  "ride_image",
                  "capacity"
                  )
        error_messages = {
            "starting_location_ride": {
                "required": "Please enter a starting location",
            },
            "ending_location_ride": {
                "required": "Please enter a ending location",
            },
            "departure_time_ride": {
                "required": "Please enter a departure time",
            },
            "capacity": {
                "required": "Please enter a capacity",
                "min_value": "Capacity must be a whole number greater than or equal to 1",
            }
        }
        widgets = {
            "departure_time_ride": forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%d/%m/%Y %H:%M"),
        }

class RequestRideForm(forms.ModelForm):
    class Meta:
        model = RideRequest
        fields = ("starting_location_request",
                  "ending_location_request",
                  "departure_time_request",
                  "description_request"
                  )
        error_messages = {
            "starting_location_request": {
                "required": "Please enter a starting location",
            },
            "ending_location_request": {
                "required": "Please enter a ending location",
            },
            "departure_time_request": {
                "required": "Please enter a departure time",
            }
        }
        widgets = {
            "departure_time_request": forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%d/%m/%Y %H:%M"),
        }