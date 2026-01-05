from shop.models import ProductVariantModel
from cart.models import CartModel,CartItemModel

class CartSession:
    def __init__(self, session):
        self.session = session
        self._cart = self.session.setdefault("cart", {"items": []})

    def update_variant_quantity(self,variant_id,quantity):
        for item in self._cart["items"]:
            if variant_id == item["variant_id"]:
                item["quantity"] = int(quantity)
                break
        else:
            return
        self.save()
    
    def remove_variant(self,variant_id):
        for item in self._cart["items"]:
            if variant_id == item["variant_id"]:
                self._cart["items"].remove(item)
                break
        else:
            return
        self.save()
        
    def add_variant(self, variant_id, quantity=1):
        for item in self._cart["items"]:
            if variant_id == item["variant_id"]:
                item["quantity"] += quantity  
                break
        else:
            new_item = {"variant_id": variant_id, "quantity": quantity}  
            self._cart["items"].append(new_item)
        self.save()


    def clear(self):
        self._cart = self.session["cart"] = {"items": []}
        self.save()

    def get_cart_dict(self):
        return self._cart

    def get_cart_items(self):
        for item in self._cart["items"]:
            variant_obj = ProductVariantModel.objects.get(id=item["variant_id"])
            item.update({"variant_obj": variant_obj, "total_price": item["quantity"] * variant_obj.get_price()})

        return self._cart["items"]

    def get_total_payment_amount(self):
        return sum(item["total_price"] for item in self._cart["items"])

    def get_total_quantity(self):
        return sum(item["quantity"] for item in self._cart["items"])

    def save(self):
        self.session.modified = True


    def sync_cart_items_from_db(self,user):
        cart,created = CartModel.objects.get_or_create(user=user)
        cart_items = CartItemModel.objects.filter(cart=cart)
        
        for cart_item in cart_items:
            for item in self._cart["items"]:
                if str(cart_item.variant.id) == item["variant_id"]:
                    cart_item.quantity = item["quantity"]
                    cart_item.save()
                    break
            else:
                new_item = {"variant_id": str(cart_item.variant.id), "quantity": cart_item.quantity}
                self._cart["items"].append(new_item)
        self.merge_session_cart_in_db(user)
        self.save()
            
        
    def merge_session_cart_in_db(self,user):
        cart,created = CartModel.objects.get_or_create(user=user)
        
        for item in  self._cart["items"]:
            variant_obj = ProductVariantModel.objects.get(id=item["variant_id"])
            
            cart_item ,created = CartItemModel.objects.get_or_create(cart=cart,variant=variant_obj)
            cart_item.quantity = item["quantity"]
            cart_item.save()
        session_variant_ids = [item["variant_id"] for item in  self._cart["items"]]
        CartItemModel.objects.filter(cart=cart).exclude(variant__id__in=session_variant_ids).delete()
        