from django.db import models
from django.core.exceptions import ValidationError
from accounts.models import CustomUser


class Vendor(models.Model):

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        SUSPENDED = "suspended", "Suspended"

    user = models.OneToOneField(CustomUser,on_delete=models.CASCADE,related_name="vendor")
    shop_name = models.CharField(max_length=255)
    shop_logo = models.ImageField(upload_to="vendor/shop/",null=True,blank=True)
    phone_number = models.CharField(max_length=20)
    warehouse_address = models.TextField()
    status = models.CharField(max_length=20,choices=Status.choices,default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def has_active_bank_account(self):
        return self.bank_accounts.filter(is_active=True).exists()

    def clean(self):
        if self.status == self.Status.APPROVED and not self.has_active_bank_account():
            raise ValidationError("Approved vendor must have at least one active bank account.")

    def __str__(self):
        return f"{self.shop_name} ({self.user.email})"


class BankAccount(models.Model):

    vendor = models.ForeignKey(Vendor,on_delete=models.PROTECT,related_name="bank_accounts")
    bank_name = models.CharField(max_length=255)
    bank_account_title = models.CharField(max_length=255)
    bank_account_number = models.CharField(max_length=255)
    is_default = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
        if self.is_default:
            BankAccount.objects.filter(
                vendor=self.vendor,
                is_default=True
            ).exclude(pk=self.pk).update(is_default=False)

        active_accounts = BankAccount.objects.filter(
            vendor=self.vendor,
            is_active=True
        )

        if active_accounts.count() == 1:
            account = active_accounts.first()
            if not account.is_default:
                account.is_default = True
                account.save(update_fields=["is_default"])

    def __str__(self):
        return f"{self.bank_name} - {self.vendor.shop_name}"

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["vendor"],
                condition=models.Q(is_default=True),
                name="unique_default_bank_account_per_vendor",
            )
        ]