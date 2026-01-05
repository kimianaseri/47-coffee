from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.utils.translation import gettext_lazy as _

class PhoneNumberAuthenticationForm(AuthenticationForm):
    """
    Custom login form using phone_number instead of username.
    """
    username = forms.CharField(
        label=_("شماره تلفن"),
        widget=forms.TextInput(attrs={
            "autofocus": True,
            "placeholder": "09XXXXXXXXX",
            "type": "tel",
            "pattern": "[0-9]{11}"
        })
    )

    def clean_username(self):
        phone = self.cleaned_data.get("username")
        if phone:
            return phone.strip().replace(" ", "").replace("-", "")
        return phone
