from django import forms
from .models import *

class CreateRideForm(forms.ModelForm):
    class Meta:
        model = Ride
        fields = ("starting_location", "ending_location", "departure_time", "description")
        widgets = {
            "departure_time": forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%d/%m/%Y %H:%M"),
        }