from django.db import models
from vendor.models import Vendor
from accounts.models import CustomUser
from product.models import Product

# Create your models here.

class Order(models.Model):
    user = models.ForeignKey(CustomUser,on_delete=models.CASCADE)
    full_name = models.CharField(max_length=255)
    address = models.TextField()
    phone_number = models.CharField(max_length=13)
    total_amount = models.DecimalField(max_digits=12,decimal_places=2)
    is_paid = models.BooleanField(default=False)
    stripe_session_id = models.CharField(max_length=500,null=True,blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order # {self.id} of {self.user.username}"

class OrderItem(models.Model):
    STATUS_CHOICE = [
        ("pending","Pending"),
        ("process","Process"),
        ("delivered","Delivered"),
        ("return","Return"),
    ]
    order = models.ForeignKey(Order,on_delete=models.CASCADE,related_name="items")
    vendor = models.ForeignKey(Vendor,on_delete=models.CASCADE,related_name="orders")
    product = models.ForeignKey(Product,on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    status = models.CharField(max_length=20,choices=STATUS_CHOICE,default="pending")
    price = models.DecimalField(max_digits=12,decimal_places=2)
    sub_total = models.DecimalField(max_digits=12,decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.product.name
    