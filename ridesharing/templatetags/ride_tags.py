"""
AI Use: Generated with ChatGPT
Prompt: "How to use custom template tags in Django"
Notes: Needed to figure out how to use a function that required parameters in a template file
"""

from django import template
from ridesharing.models import *

register = template.Library()

@register.simple_tag
def is_passenger_in_ride(ride, user):
    if ride.passengers.filter(user=user).exists():
        return True
    return False