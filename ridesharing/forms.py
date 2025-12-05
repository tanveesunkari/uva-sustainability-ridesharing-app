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
                "required": "Please enter a destination location",
            },
            "departure_time_ride": {
                "required": "Please enter a departure time",
            },
            "capacity": {
                "required": "Please enter a capacity",
                "min_value": "Capacity must be greater than 0",
                "max_value": "Capacity must be less less than 20",
            }
        }
        widgets = {
            "starting_location_ride": forms.TextInput(attrs={"placeholder": "Enter starting location"}),
            "ending_location_ride": forms.TextInput(attrs={"placeholder": "Enter destination location"}),
            "departure_time_ride": forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%d/%m/%Y %H:%M"),
            "description_ride": forms.Textarea(attrs={"placeholder": "Enter brief ride description", "rows": 4, "cols": 20}),
            "capacity": forms.NumberInput(attrs={"type": "number", "min": 1, "max": 20}),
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
                "required": "Please enter a destination location",
            },
            "departure_time_request": {
                "required": "Please enter a departure time",
            }
        }
        widgets = {
            "starting_location_request": forms.TextInput(attrs={"placeholder": "Enter starting location"}),
            "ending_location_request": forms.TextInput(attrs={"placeholder": "Enter destination location"}),
            "departure_time_request": forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%d/%m/%Y %H:%M"),
            "description_request": forms.Textarea(attrs={"placeholder": "Enter a brief description of the request", "rows": 4, "cols": 34}),
        }