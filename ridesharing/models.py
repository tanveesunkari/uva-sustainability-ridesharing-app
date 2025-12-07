from socket import send_fds

from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models

# Create your models here.
class Ride(models.Model):
    starting_location_ride = models.CharField(max_length=200, blank=False, null=False) #False values are saying that this field is required
    ending_location_ride = models.CharField(max_length=200, blank=False, null=False)
    departure_time_ride = models.DateTimeField(blank=False, null=False)
    description_ride = models.TextField(blank=True, null=False, max_length=500) #description can be blank but not null
    creator_ride = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_rides',related_query_name='created_ride', db_index=True)
    #add any other attributes needed for a ride here

    #if a ride is flagged/reported
    is_flagged = models.BooleanField(default=False)

    #for picture uploads:
    ride_image = models.ImageField(upload_to="ride_images/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)



    @property
    def flag_count(self):
        return self.flags.count()


    #drivers can accept default 3 passengers unless they indicate they want more
    # min value now set to 1 so that rides cannot be created with 0 capacity
    capacity = models.IntegerField(default=3, validators=[MinValueValidator(1), MaxValueValidator(20)])

    #count number how accepted passengers
    def num_accepted_passengers(self):
        return self.passengers.filter(status="accepted").count()

    def has_space(self):
        #returns true if this ride still has room for more passengers
        return self.capacity > self.num_accepted_passengers()

    def reject_remaining(self):
        #when capacity is reached, mark the rest of pending passengers as rejected
        pending = self.passengers.filter(status="pending")
        for passenger in pending:
            passenger.status = "rejected"
            passenger.save()
            #do we have a notification system to trigger for this?

    def accepted_passengers(self, rider: "RidePassenger"):
        #try accepting this passenger and return true if worked, false if full
        if self.has_space():
            rider.status = "accepted"
            rider.save()

            #if last spot was filled, auto reject remaining:
            if not self.has_space():
                self.reject_remaining()

            return True
        return False

    def __str__(self):
        creator_name = self.creator_ride.username if self.creator_ride else "N/A"
        return "Driver: " + creator_name + " | " + self.starting_location_ride + " -> " + self.ending_location_ride + " | " + self.departure_time_ride.strftime("%m/%d/%Y %H:%M")


class RideFlag(models.Model):
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('resolved', 'Resolved'),
        ('dismissed', 'Dismissed'),
    ]
    ride = models.ForeignKey(Ride, related_name= 'flags', on_delete=models.CASCADE)
    reporter = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='ride_flags_reported')
    reason = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='open')
    handled_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, related_name='ride_flags_handled', on_delete=models.SET_NULL)

    class Meta:
        unique_together = ('ride', 'reporter')

    def __str__(self):
        return f"{self.ride} flagged by {self.reporter}"

class RideRequest(models.Model):
    starting_location_request = models.CharField(max_length=200, blank=False, null=False) #False values are saying that this field is required
    ending_location_request = models.CharField(max_length=200, blank=False, null=False)
    departure_time_request = models.DateTimeField(blank=False, null=False)
    description_request = models.TextField(blank=True, null=False, max_length=500) #description can be blank but not null
    creator_request = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_rides_requests',related_query_name='created_ride_request', db_index=True)
    #add any other attributes needed for a ride here

    def __str__(self):
        creator_name = self.creator_request.username if self.creator_request else "N/A"
        return "Requested by " + creator_name + " | " + self.starting_location_request + " -> " + self.ending_location_request + " | " + self.departure_time_request.strftime("%m/%d/%Y %H:%M")



    #passengers and drivers:
class RidePassenger(models.Model):
    ride = models.ForeignKey(Ride, on_delete=models.CASCADE, related_name='passengers')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    status = models.CharField(
        max_length=200,
        choices=[
            ("pending", "Pending"),
            ("accepted", "Accepted"),
            ("rejected", "Rejected"),
            ("failed", "Failed"),
            ("cancelled", "Cancelled"),
            ("removed", "Removed"),
        ],
        default="pending",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("ride", "user")