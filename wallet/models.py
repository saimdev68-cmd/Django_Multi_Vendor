from django.db import models
from vendor.models import Vendor
from order.models import OrderItem

# Create your models here.

class Wallet(models.Model):
    vendor = models.OneToOneField(Vendor,on_delete=models.CASCADE,related_name="wallet")
    balance = models.DecimalField(max_digits=12,decimal_places=2,null=True,blank=True)
    pending_balance = models.DecimalField(max_digits=12,decimal_places=2,null=True,blank=True)
    amount_received = models.DecimalField(max_digits=12,decimal_places=2,null=True,blank=True)

    def __str__(self):
        return f"{self.vendor.shop_name}'s wallet's."
    
class Payment(models.Model):
    vendor = models.ForeignKey(Vendor,on_delete=models.CASCADE,related_name="payments")
    amount = models.DecimalField(max_digits=12,decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payment of {self.vendor.shop_logo} of amount {self.amount} issue on {self.created_at}"
   