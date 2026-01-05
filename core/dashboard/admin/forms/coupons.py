from django import forms
from order.models import CouponModel
class CouponForm(forms.ModelForm):
    expiration_date = forms.DateTimeField(widget=forms.DateTimeInput(attrs={'class': 'form-control','type':'datetime-local'}))

    class Meta:
        model = CouponModel
        fields = [
            "code",
            "discount_percent",
            "max_limit_usage",
            "expiration_date"
        ]

        widgets = {
            "code": forms.TextInput(attrs={
                "class": "form-input",
                "id": "coupon-code",
                "placeholder": "مثال: SUMMER2024"
            }),
            "discount_percent": forms.NumberInput(attrs={
                "class": "form-input",
                "id": "discount-percent",
                "placeholder": "مثال: 20"
            }),
            "max_limit_usage": forms.NumberInput(attrs={
                "class": "form-input",
                "id": "usage-limit",
                "placeholder": "مثال: 500"
            }),
            "expiration_date": forms.TextInput(attrs={
                "class": "form-input date-input",
                "id": "expiry-date",
                "placeholder": "انتخاب تاریخ",
                "readonly": "readonly"
            })
        }
   
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['code'].widget.attrs['class'] = 'form-control'
        self.fields['discount_percent'].widget.attrs['class'] = 'form-control'
        self.fields['max_limit_usage'].widget.attrs['class'] = 'form-control'

    