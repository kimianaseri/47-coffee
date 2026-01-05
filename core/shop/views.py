from django.shortcuts import render
from django.views.generic import (
    TemplateView,
    ListView,
    DetailView,
)
from .models import ProductModel, ProductStatusType,ProductVariantModel, ProductGrindTypeModel, ProductCoffeeWeightModel,ProductCategoryModel
from django.core.exceptions import FieldError
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from review.models import ReviewModel,ReviewStatusType
# Create your views here.

from django.views.generic import ListView
from .models import ProductModel, ProductCategoryModel, ProductStatusType

class ShopProductGridView(ListView):
    template_name = "shop/product-grid.html"
    queryset = ProductModel.objects.filter(status=ProductStatusType.PUBLISH.value)

    def get_queryset(self):
        queryset = ProductModel.objects.filter(status=ProductStatusType.PUBLISH.value)

        # Search filter
        if search_q := self.request.GET.get("q"):
            queryset = queryset.filter(title__icontains=search_q)

        # Category filter (including subcategories)
        if category_id := self.request.GET.get("category_id"):
            try:
                category = ProductCategoryModel.objects.get(id=category_id)
                # Include all subcategory IDs
                child_ids = category.children.all().values_list('id', flat=True)
                all_category_ids = list(child_ids) + [category.id]
                queryset = queryset.filter(category__id__in=all_category_ids)
            except ProductCategoryModel.DoesNotExist:
                pass

        # Price filters
        min_price = self.request.GET.get("min_price")
        max_price = self.request.GET.get("max_price")
        if min_price or max_price:
            queryset = queryset.annotate(
                min_variant_price=Min('variants__price')
            )
            if min_price:
                queryset = queryset.filter(min_variant_price__gte=min_price)
            if max_price:
                queryset = queryset.filter(min_variant_price__lte=max_price)


        return queryset.distinct()  # distinct in case products belong to multiple categories

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["total_items"] = self.get_queryset().count()
        context["categories"] = ProductCategoryModel.objects.all()
        return context

    
class ShopProductDetailView(DetailView):
    model = ProductModel
    template_name = "shop/product-detail.html"
    context_object_name = "product"

    def get_queryset(self):
        return (
            ProductModel.objects
            .filter(status=ProductStatusType.PUBLISH.value)
            .prefetch_related(
                "category",
                "product_images",
                "variants__weight",
                "variants__grind_type",
            )
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        product = self.object

        variants = product.variants.all()

        available_grind_types = {
            v.grind_type for v in variants if v.grind_type
        }
        available_weights = {
            v.weight for v in variants if v.weight
        }

        context.update({
            "variants": variants,
            "available_grind_types": available_grind_types,
            "available_weights": available_weights,
            "default_variant": variants.first(),
        })

        reviews = ReviewModel.objects.filter(product=product,status=ReviewStatusType.accepted.value)
        context["reviews"] = reviews
        total_reviews_count =reviews.count()
        context["reviews_count"] = {
            f"rate_{rate}": reviews.filter(rate=rate).count() for rate in range(1, 6)
        }
        if total_reviews_count != 0:
            context["reviews_avg"] = {
                f"rate_{rate}": round((reviews.filter(rate=rate).count()/total_reviews_count)*100,2) for rate in range(1, 6)
            }
        else:
            context["reviews_avg"] = {f"rate_{rate}": 0 for rate in range(1, 6)}

        return context

