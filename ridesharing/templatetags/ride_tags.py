from django import template
from ridesharing.models import *

register = template.Library()

@register.simple_tag
def is_passenger_in_ride(ride, user):
    if ride.passengers.filter(user=user).exists():
        return True
    return False