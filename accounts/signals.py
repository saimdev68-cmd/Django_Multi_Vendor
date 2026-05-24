from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import CustomUser
from vendor.models import Vendor
from buyer.models import Buyer
from cart.models import Cart

@receiver(post_save,sender=CustomUser)
def create_vendor(sender,instance,created,**kwargs):
    if created and instance.is_vendor:
        Vendor.objects.create(
            user=instance,
            shop_name=instance.username
        )

@receiver(post_save,sender=CustomUser)
def create_buyer(sender,instance,created,**kwargs):
    if created and not instance.is_vendor:
        Buyer.objects.create(
            user=instance
        )

@receiver(post_save,sender=CustomUser)
def create_cart(sender,instance,created,**kwargs):
    if created and not instance.is_vendor:
        Cart.objects.create(
            user=instance
        )