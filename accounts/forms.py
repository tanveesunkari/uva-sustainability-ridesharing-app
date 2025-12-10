from django import forms
from .models import *

class EditAccountForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("username", "user_bio", "user_interests")
        widgets = {
            "user_interests": forms.CheckboxSelectMultiple(),
        }

class DeleteAccountForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ()

class AccountSetupForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("username", "user_bio", "user_interests")
        widgets = {
            "user_interests": forms.CheckboxSelectMultiple(),
        }

class ProfileImageForm(forms.ModelForm):
    class Meta:
        model = ProfileImage
        fields = ['image_file', 'visibility']

        widgets = {
            'visibility': forms.Select(),
        }

    # Not required to upload a new picture every time
    image_file = forms.ImageField(required=False)
