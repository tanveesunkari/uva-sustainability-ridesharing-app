from allauth.account.signals import user_logged_in, user_signed_up
from django.dispatch import receiver
from django.db.models.signals import post_save
from .models import User, ProfileImage


# Hardcoding a moderator account for testing purposes
hardcoded_email = "cs3240a12.testuser@gmail.com"

'''
@receiver(user_logged_in)
def set_user_type_on_login(request, user, **kwargs):
    if user.email.lower() == hardcoded_email and user.user_type != "moderator":
        user.user_type = "moderator"
        user.is_staff = True
        user.is_superuser = True
        user.save()
'''

@receiver(user_signed_up)
def set_user_type_on_signup(request, user, **kwargs):
    # Set moderator type if email matches
    if user.email.lower() == hardcoded_email:
        user.user_type = "moderator"
        user.is_staff = True
        user.is_superuser = True
        user.save()

    # Set username to Google account name if available
    if user.socialaccount_set.exists():  # check if signed up via social account
        social_account = user.socialaccount_set.first()
        google_name = social_account.extra_data.get("name")  # full name from Google
        if google_name:
            # optional: make username unique by appending a number if needed
            user.username = google_name

    user.save()

# ------------------------------
# NEW SIGNALS FOR PROFILE IMAGE
# ------------------------------

@receiver(post_save, sender=User)
def create_profile_image(sender, instance, created, **kwargs):
    if created:
        # Create a blank ProfileImage for this user
        ProfileImage.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_profile_image(sender, instance, **kwargs):
    # Ensure profile image exists & is saved
    if hasattr(instance, "profile_image"):
        instance.profile_image.save()