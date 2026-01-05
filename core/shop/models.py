from django.db import models
from decimal import Decimal
from django.contrib.humanize.templatetags.humanize import intcomma

# ----------------------
# Product Status Choices
# ----------------------
class ProductStatusType(models.IntegerChoices):
    PUBLISH = 1, "نمایش"
    DRAFT = 2, "عدم نمایش"


# ----------------------
# Product Category Model
# ----------------------
class ProductCategoryModel(models.Model):
    title = models.CharField(max_length=255)
    slug = models.SlugField(allow_unicode=True, unique=True)
    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name="children"
    )
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Product Categories"
        ordering = ['title']

    def __str__(self):
        full_path = [self.title]
        k = self.parent
        while k is not None:
            full_path.append(k.title)
            k = k.parent
        return ' → '.join(full_path[::-1])

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title, allow_unicode=True)
        super().save(*args, **kwargs)

# ----------------------
# Grind Type Model
# ----------------------
class ProductGrindTypeModel(models.Model):
    grind_type = models.CharField(max_length=255)
    slug = models.SlugField(allow_unicode=True, unique=True)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.grind_type


# ----------------------
# Weight Model (grams or kilograms)
# ----------------------

class ProductCoffeeWeightModel(models.Model):
    UNIT_CHOICES = (
        ("g", "g"),
        ("kg", "kg"),
    )

    value = models.DecimalField(
        max_digits=8,
        decimal_places=3,
        help_text="Enter numeric weight"
    )
    unit = models.CharField(
        max_length=2,
        choices=UNIT_CHOICES,
        default="g"
    )
    slug = models.SlugField(allow_unicode=True, unique=True)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.display_weight()

    def display_weight(self):
        """Return weight in Persian numerals with proper Farsi unit"""
        # remove unnecessary decimal zeros
        if self.value == int(self.value):
            number = int(self.value)
        else:
            number = self.value

        persian_value = self._to_persian_number(number)
        unit_display = "گرم" if self.unit == "g" else "کیلوگرم"
        return f"{persian_value} {unit_display}"

    @staticmethod
    def _to_persian_number(number):
        """Convert a number to Persian digits"""
        persian_digits = "۰۱۲۳۴۵۶۷۸۹"
        number_str = str(number)
        return "".join(persian_digits[int(d)] if d.isdigit() else d for d in number_str)




# ----------------------
# Product Model
# ----------------------
class ProductModel(models.Model):
    user = models.ForeignKey("accounts.User", on_delete=models.PROTECT)
    category = models.ManyToManyField(ProductCategoryModel, related_name="products")
    title = models.CharField(max_length=255)
    slug = models.SlugField(allow_unicode=True, unique=True)
    description = models.TextField(blank=True, null=True)
    brief_description = models.CharField(max_length=512, blank=True, null=True)
    image = models.ImageField(default="/default/product-image.png", upload_to="product/img/")
    stock = models.PositiveIntegerField(default=0)
    status = models.IntegerField(choices=ProductStatusType.choices, default=ProductStatusType.DRAFT.value)
    price = models.DecimalField(default=0, max_digits=10, decimal_places=2, null=True, blank=True)
    discount_percent = models.IntegerField(default=0)
    grind_type = models.ForeignKey(ProductGrindTypeModel, on_delete=models.SET_NULL, null=True, blank=True)
    weight = models.ForeignKey(ProductCoffeeWeightModel, on_delete=models.SET_NULL, null=True, blank=True)

    avg_rate = models.FloatField(default=0.0)

    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_date"]

    def __str__(self):
        return self.title



    def is_published(self):
        return self.status == ProductStatusType.PUBLISH.value

    def first_variant(self):
        """Return first available variant or None"""
        return self.variants.first()


# ----------------------
# Product Images
# ----------------------
class ProductImageModel(models.Model):
    product = models.ForeignKey(ProductModel, on_delete=models.CASCADE, related_name="product_images")
    file = models.ImageField(upload_to="product/extra-img/")
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)


# ----------------------
# Product Variants
# ----------------------
class ProductVariantModel(models.Model):
    product = models.ForeignKey(ProductModel, on_delete=models.CASCADE, related_name="variants")
    grind_type = models.ForeignKey(ProductGrindTypeModel, on_delete=models.SET_NULL, null=True, blank=True)
    weight = models.ForeignKey(ProductCoffeeWeightModel, on_delete=models.SET_NULL, null=True, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    discount_percent = models.PositiveIntegerField(default=0)
    stock = models.PositiveIntegerField(default=0)

    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("product", "grind_type", "weight")

    def __str__(self):
        grind = self.grind_type.grind_type if self.grind_type else "No grind type"
        weight = self.weight.display_weight() if self.weight else "بدون وزن"
        return f"{self.product.title} - {grind} - {weight}"

    def get_price(self):
        """Return discounted variant price"""
        discount_amount = self.price * Decimal(self.discount_percent / 100)
        return round(self.price - discount_amount, 2)

    def formatted_price(self):
        """Return variant price with thousand separators"""
        return intcomma(self.get_price())

class WishlistProductModel(models.Model):
    user = models.ForeignKey("accounts.User",on_delete=models.PROTECT)
    product = models.ForeignKey(ProductModel,on_delete=models.CASCADE)
    
    def __str__(self):
        return self.product.title

