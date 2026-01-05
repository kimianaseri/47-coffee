from django import forms
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from accounts.models import UserType

User = get_user_model()

class UserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = [
            "phone_number",
            "is_active",
            "is_verified",
            "type",  # این فیلد نقش کاربر هست
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # استایل‌ها
        self.fields['phone_number'].widget.attrs.update({
            'class': 'form-control mx-3 Disabled text-center mb-3'
        })
        self.fields['is_active'].widget.attrs.update({'class': 'form-check-input mb-3'})
        self.fields['is_verified'].widget.attrs.update({'class': 'form-check-input mb-3'})
        ROLE_CHOICES = [
            (UserType.CUSTOMER.value, 'مشتری'),
            (UserType.ADMIN.value, 'ادمین'),
        ]

        self.fields['type'].widget = forms.RadioSelect(choices=ROLE_CHOICES)
    
