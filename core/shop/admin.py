from django.contrib import admin
from .models import (
    ProductModel,
    ProductImageModel,
    ProductCategoryModel,
    ProductGrindTypeModel,
    ProductCoffeeWeightModel,
    ProductVariantModel
)

# ----------------------
# Inline for Product Images
# ----------------------
class ProductImageInline(admin.TabularInline):
    model = ProductImageModel
    extra = 1


# ----------------------
# Inline for Product Variants
# ----------------------
class ProductVariantInline(admin.TabularInline):
    model = ProductVariantModel
    extra = 1
    fields = ("grind_type", "weight", "price", "discount_percent", "stock")



# ----------------------
# Product Admin
# ----------------------
@admin.register(ProductModel)
class ProductModelAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "status", "discount_percent", "created_date")
    search_fields = ("title",)
    list_filter = ("status", "category")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [ProductVariantInline, ProductImageInline]



# ----------------------
# Product Category Admin
# ----------------------
@admin.register(ProductCategoryModel)
class ProductCategoryModelAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "parent", "created_date")
    prepopulated_fields = {"slug": ("title",)}


# ----------------------
# Product Image Admin
# ----------------------
@admin.register(ProductImageModel)
class ProductImageModelAdmin(admin.ModelAdmin):
    list_display = ("id", "product", "file", "created_date")


# ----------------------
# Grind Type Admin
# ----------------------
@admin.register(ProductGrindTypeModel)
class ProductGrindTypeAdmin(admin.ModelAdmin):
    list_display = ("id", "grind_type", "slug", "created_date")
    prepopulated_fields = {"slug": ("grind_type",)}


# ----------------------
# Coffee Weight Admin
# ----------------------
@admin.register(ProductCoffeeWeightModel)
class CoffeeWeightAdmin(admin.ModelAdmin):
    list_display = ("id", "value", "unit", "slug", "created_date")
    list_filter = ("unit",)
    prepopulated_fields = {"slug": ("value",)}


# ----------------------
# Product Variant Admin
# ----------------------
@admin.register(ProductVariantModel)
class ProductVariantAdmin(admin.ModelAdmin):
    list_display = ("id", "product", "grind_type", "weight", "formatted_price", "discount_percent", "stock", "created_date")
    list_filter = ("grind_type", "weight", "product__category")
    search_fields = ("product__title",)

    def formatted_price(self, obj):
        return obj.formatted_price()
    formatted_price.short_description = "Price"

