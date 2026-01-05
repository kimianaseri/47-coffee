from django.db import models
from shop.models import ProductVariantModel

class CartModel(models.Model):
    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.user.phone_number
    
    def calculate_total_price(self):
        return sum(item.variant.get_price() * item.quantity for item in self.cart_items.all())


class CartItemModel(models.Model):
    cart = models.ForeignKey(CartModel, on_delete=models.CASCADE, related_name="cart_items")
    variant = models.ForeignKey(ProductVariantModel, on_delete=models.PROTECT, null=True, blank=True)  
    quantity = models.PositiveIntegerField(default=0)
    
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('cart', 'variant')
    
    def __str__(self):
        return f"{self.variant.product.title} - {self.cart.id}"
