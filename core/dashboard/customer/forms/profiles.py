from django.contrib.auth import forms as auth_forms
from django import forms
from django.utils.translation import gettext_lazy as _
from accounts.models import Profile


class CustomerPasswordChangeForm(auth_forms.PasswordChangeForm):
    error_messages = {
        "password_incorrect": _(
            "پسورد قبلی شما اشتباه وارد شده است، لطفا تصحیح نمایید."
        ),
        "password_mismatch": _("دو پسورد ورودی با همدیگر مطابقت ندارند"),
    }
    
class CustomerProfileEditForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["first_name", "last_name", "phone_number", "date_of_birth"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['first_name'].widget.attrs.update({
            'class': 'form-input',
            'placeholder': 'نام خود را وارد کنید',
            'id': 'first-name',
        })
        self.fields['last_name'].widget.attrs.update({
            'class': 'form-input',
            'placeholder': 'نام خانوادگی خود را وارد کنید',
            'id': 'last-name',
        })
        self.fields['phone_number'].widget.attrs.update({
            'class': 'form-input',
            'placeholder': 'شماره همراه خود را وارد کنید',
            'id': 'phone-number',
        })
        self.fields['date_of_birth'].widget.attrs.update({
            'class': 'form-input persian-date',
            'placeholder': 'تاریخ تولد خود را وارد کنید',
            'autocomplete': 'off',
        })
        