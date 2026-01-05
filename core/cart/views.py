from typing import Any
from django.shortcuts import render
from django.views.generic import View, TemplateView
from django.http import JsonResponse
from shop.models import ProductVariantModel
from .cart import CartSession



class SessionAddProductView(View):

    def post(self, request, *args, **kwargs):
        cart = CartSession(request.session)
        variant_id = request.POST.get("variant_id")
        quantity = int(request.POST.get("quantity", 1))  # default 1

        if variant_id and ProductVariantModel.objects.filter(id=variant_id).exists():
            cart.add_variant(variant_id, quantity)

        if request.user.is_authenticated:
            cart.merge_session_cart_in_db(request.user)

        return JsonResponse({
            "cart": cart.get_cart_dict(),
            "total_quantity": cart.get_total_quantity()
        })


class SessionRemoveProductView(View):

    def post(self, request, *args, **kwargs):
        cart = CartSession(request.session)
        variant_id = request.POST.get("variant_id")
        if variant_id:
            cart.remove_variant(variant_id)
        if request.user.is_authenticated:
            cart.merge_session_cart_in_db(request.user)
        return JsonResponse({"cart": cart.get_cart_dict(), "total_quantity": cart.get_total_quantity()})


class SessionUpdateProductQuantityView(View):
    

    def post(self, request, *args, **kwargs):
        cart = CartSession(request.session)
        variant_id = request.POST.get("variant_id")
        quantity = request.POST.get("quantity")
        if variant_id and quantity:
            cart.update_variant_quantity(variant_id, quantity)
        if request.user.is_authenticated:
            cart.merge_session_cart_in_db(request.user)
        return JsonResponse({"cart": cart.get_cart_dict(), "total_quantity": cart.get_total_quantity()})



class SessionCartSummaryView(TemplateView):
    template_name = "cart/cart-summary.html"

    def get_context_data(self, **kwargs: Any):
        context = super().get_context_data(**kwargs)
        cart = CartSession(self.request.session)
        cart_items = cart.get_cart_items()
        context["cart_items"] = cart_items
        context["total_quantity"] = cart.get_total_quantity()
        context["total_payment_price"] = cart.get_total_payment_amount()
        return context