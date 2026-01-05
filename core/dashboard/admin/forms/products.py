from django import forms
from shop.models import ProductModel,ProductImageModel,ProductVariantModel
from django.forms import inlineformset_factory


class ProductForm(forms.ModelForm):
    class Meta:
        model = ProductModel

        fields = [
            "title",
            "category",
            "slug",
            "brief_description",
            "description",
            "image",
            "grind_type",
            "weight",
            "status",
            "price",
            "discount_percent",
            "stock",
        ]

        widgets = {
            "title": forms.TextInput(attrs={
                "class": "form-input",
                "placeholder": "مثال: قهوه اتیوپی یرگاچف",
            }),

            "category": forms.Select(attrs={
                "class": "form-select",
            }),

            "slug": forms.TextInput(attrs={
                "class": "form-input",
                "placeholder": "اسلاگ url",
                "dir": "ltr",
                "style": "text-align:left",
            }),

            "brief_description": forms.Textarea(attrs={
                "class": "form-input",
                "rows": 2,
                "placeholder": "توضیح کوتاه برای نمایش در لیست محصولات...",
            }),

            "description": forms.Textarea(attrs={
                "class": "form-input",
                "rows": 5,
                "placeholder": "توضیحات کامل محصول را وارد کنید...",
            }),

            "image": forms.ClearableFileInput(attrs={
                "class": "hidden",
                "accept": "image/*",
            }),

            "grind_type": forms.Select(attrs={
                "class": "form-select",
            }),

            "weight": forms.Select(attrs={
                "class": "form-select",
            }),

            "status": forms.RadioSelect(),

            "price": forms.TextInput(attrs={
                "class": "form-input price-input formatted-price",
                "inputmode": "numeric",
            }),


            "discount_percent": forms.NumberInput(attrs={
                "class": "form-input price-input",
                "min": 0,
                "max": 100,
            }),

            "stock": forms.NumberInput(attrs={
                "class": "form-input",
                "min": 0,
            }),
        }

        labels = {
            "title": "عنوان محصول",
            "category": "دسته‌بندی",
            "slug": "اسلاگ (URL)",
            "brief_description": "توضیحات کوتاه",
            "description": "توضیحات کامل",
            "image": "تصویر محصول",
            "grind_type": "نوع آسیاب پیش‌فرض",
            "weight": "وزن پیش‌فرض",
            "status": "وضعیت محصول",
            "price": "قیمت پایه",
            "discount_percent": "درصد تخفیف",
            "stock": "تعداد موجودی",
        }

class ProductVariantForm(forms.ModelForm):
    class Meta:
        model = ProductVariantModel
        fields = ['grind_type', 'weight', 'price','discount_percent','stock']

        widgets = {
            'grind_type': forms.Select(attrs={'class': 'variant-select'}),
            'weight': forms.Select(attrs={'class': 'variant-select'}),
            'price': forms.NumberInput(attrs={'class': 'variant-input'}),
            'discount_percent': forms.NumberInput(attrs={'class': 'variant-input', 'value': 0}),
            'stock': forms.NumberInput(attrs={'class': 'variant-input'}),
        }


VariantFormSet = inlineformset_factory(
    ProductModel,
    ProductVariantModel,
    form=ProductVariantForm,
    extra=0,
    can_delete=True
)

class ProductMainImageForm(forms.ModelForm):
    class Meta:
        model = ProductModel
        fields = ['image']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['image'].widget.attrs.update({
            'class': 'form-control',
            'accept': 'image/png, image/jpg, image/jpeg, image/webp'
        })



