from django.db import models
from django.contrib.auth.models import AbstractUser


# Create your models here.
class User(AbstractUser):
    USER_TYPES = [
        ("student", "Student"),
        ("moderator", "Moderator"),
    ]

    user_type = models.CharField(max_length=10, choices=USER_TYPES, default="student")

    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)


    def __str__(self):
        return self.username
