from django import forms
from django.contrib.auth import authenticate

from .models import User


class LoginForm(forms.Form):
    email = forms.EmailField(widget=forms.EmailInput(attrs={"autofocus": True}))
    password = forms.CharField(widget=forms.PasswordInput)

    def __init__(self, *args, request=None, **kwargs):
        self.request = request
        self.user_cache = None
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get("email")
        password = cleaned_data.get("password")

        if email and password:
            self.user_cache = authenticate(
                self.request, username=email, password=password
            )
            if self.user_cache is None:
                raise forms.ValidationError(
                    "That email and password don't match. Please try again."
                )
            if not self.user_cache.is_active:
                raise forms.ValidationError("This account has been deactivated.")

        return cleaned_data

    def get_user(self):
        return self.user_cache


class UserPreferencesForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["display_name", "first_name", "last_name", "theme"]
        widgets = {
            "display_name": forms.TextInput(
                attrs={"placeholder": "Shown in the sidebar (optional)"}
            ),
        }
