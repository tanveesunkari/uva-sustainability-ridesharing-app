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
        fields = ("username", "profile_picture", "user_bio", "user_interests")
        widgets = {
            "user_interests": forms.CheckboxSelectMultiple(),
        }