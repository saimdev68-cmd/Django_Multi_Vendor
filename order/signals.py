from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import OrderItem , Order
from wallet.models import Wallet
from decimal import Decimal
from .tasks import send_order_email , send_vendor_email


@receiver(post_save,sender=Order)
def send_order(sender,instance,created,**kwargs):
    if created:
        send_order_email.delay(instance.user.email,instance.id)

@receiver(post_save,sender=OrderItem)
def update_wallet(sender,instance,created,**kwargs):
    if created:
        vendor = instance.vendor
        send_vendor_email.delay(vendor.user.email,instance.product.name,instance.quantity)
        wallet = Wallet.objects.get(vendor=vendor)
        sub_total = instance.sub_total or Decimal("0.00")
        commission = (sub_total * Decimal("0.10"))
        vendor_earning = sub_total - commission
        wallet.pending_balance = (wallet.pending_balance or Decimal("0.00")) + vendor_earning
        wallet.save()

@receiver(post_save,sender=OrderItem)
def update_after(sender,instance,**kwargs):
        if instance.status == 'delivered':
            vendor = instance.vendor
            wallet = Wallet.objects.get(vendor=vendor)
            sub_total = instance.sub_total or Decimal('0.00')
            commision = (sub_total * Decimal("0.10"))
            earning = sub_total - commision
            wallet.pending_balance -= earning
            wallet.balance = (wallet.balance or Decimal("0.00")) + earning
            wallet.save()
        elif instance.status == 'return':
            vendor = instance.vendor 
            wallet = Wallet.objects.get(vendor=vendor)
            sub_total = instance.sub_total or Decimal('0.00')
            commision = (sub_total * Decimal("0.10"))
            earning = sub_total - commision
            wallet.pending_balance -= earning
            wallet.save()