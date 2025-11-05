from django.conf import settings
from django.db import models

# Create your models here.
class Ride(models.Model):
    starting_location = models.CharField(max_length=200, blank=False, null=False) #False values are saying that this field is required
    ending_location = models.CharField(max_length=200, blank=False, null=False)
    departure_time = models.DateTimeField(blank=False, null=False)
    description = models.TextField(blank=True, null=False) #description can be blank but not null
    creator = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='ride_creator', db_index=True)
    #add any other attributes needed for a ride here

    def __str__(self):
        creator_name = self.creator.username if self.creator else "N/A"
        return "Driver: " + creator_name + " | " + self.starting_location + " -> " + self.ending_location + " | " + self.departure_time.strftime("%m/%d/%Y %H:%M")