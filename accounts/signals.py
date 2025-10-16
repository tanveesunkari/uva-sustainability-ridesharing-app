from allauth.account.signals import *
from django.dispatch import receiver

#Hardcoding a moderator account for testing purposes
@receiver(user_logged_in)
def set_user_type_on_login(request, user, **kwargs):
    if user.email.lower() == "nolan.rehrig03@gmail.com" and user.user_type != "moderator":
        user.user_type = "moderator"
        user.save()

@receiver(user_signed_up)
def set_user_type_on_signup(request, user, **kwargs):
    if user.email.lower() == "nolan.rehrig03@gmail.com":
        user.user_type = "moderator"
        user.save()