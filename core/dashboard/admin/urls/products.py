from django.urls import path, include
from .. import views


urlpatterns = [
    path("product/list/",views.AdminProductListView.as_view(),name="product-list"),
    path("product/create/",views.AdminProductCreateView.as_view(),name="product-create"),
    path("product/<int:pk>/edit/",views.AdminProductEditView.as_view(),name="product-edit"),
    path("product/<int:pk>/delete/",views.AdminProductDeleteView.as_view(),name="product-delete"),
    path("product/<int:pk>/change-image/", views.AdminProductChangeImageView.as_view(), name="product-change-image"),
    path(
    "product/<int:pk>/remove-main-image/",
    views.AdminProductRemoveMainImageView.as_view(),
    name="product-remove-main-image"
),

]
