from django.db import models
from django.contrib.auth.models import AbstractUser
from multiselectfield import MultiSelectField

class User(AbstractUser):
    USER_TYPES = [
        ("student", "Student"),
        ("moderator", "Moderator"),
    ]

    SUSTAINABILITY_INTERESTS = [
        ("carpooling", "Carpooling"),
        ("electric vehicles", "Electric vehicles"),
        ("carbon footprint", "Carbon footprint"),
        ("public transit", "Public transit"),
        ("recycling", "Recycling"),
    ]

    user_type = models.CharField(max_length=10, choices=USER_TYPES, default="student")

<<<<<<< HEAD
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)

    is_suspended = models.BooleanField(default=False)

    user_bio = models.TextField(blank=True, null=True, default="No bio", max_length=1000)
=======
    user_bio = models.TextField(blank=True, null=True, default="No bio")
>>>>>>> sprint5

    user_interests = MultiSelectField(
        choices=SUSTAINABILITY_INTERESTS,
        blank=True,
        null=True,
        default="No sustainability interests"
    )

    def __str__(self):
        return self.username
    
class ProfileImage(models.Model):
    VISIBILITY_CHOICES = [
        ('public', 'Public'),
        ('private', 'Private'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile_image'
    )
    image_file = models.ImageField(upload_to='profile_pics/')
    visibility = models.CharField(max_length=10, choices=VISIBILITY_CHOICES, default='private')
    uploaded_at = models.DateTimeField(auto_now_add=True)

<<<<<<< HEAD
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    background_color = models.CharField(max_length=7, default="#fff")  # store HEX value
=======
    def __str__(self):
        return f"{self.user.username}'s profile image"
>>>>>>> sprint5
