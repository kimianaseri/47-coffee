from .models import ProductCategoryModel

def header_categories(request):
    categories = (
        ProductCategoryModel.objects
        .filter(parent__isnull=True)
        .prefetch_related("children")
    )

    return {
        "header_categories": categories
    }
