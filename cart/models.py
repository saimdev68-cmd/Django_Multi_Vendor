from django.db import models
from accounts.models import CustomUser
from product.models import Product

# Create your models here.

class Cart(models.Model):
    user = models.OneToOneField(CustomUser,on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.user.username} - carts"
    
    @property
    def cart_total(self):
        return sum(i.product_total for i in self.items.all())

class CartItem(models.Model):
    cart = models.ForeignKey(Cart,on_delete=models.CASCADE,related_name="items")
    product = models.ForeignKey(Product,on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return self.product.name
    
    @property
    def product_total(self):
        return self.product.price * self.quantity
    
    class Meta:
        unique_together = ["cart","product"]
        