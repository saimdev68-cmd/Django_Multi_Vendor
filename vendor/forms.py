from django import forms
from .models import Vendor , BankAccount


class VendorForm(forms.ModelForm):
    class Meta:
        model = Vendor
        fields = [
            "shop_name",
            "shop_logo",
            "phone_number",
            "warehouse_address"
        ]

    def __init__(self, *args, user=None, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned_data = super().clean()

        if self.user and Vendor.objects.filter(user=self.user).exists():
            raise forms.ValidationError(
                "You already have a vendor profile."
            )

        return cleaned_data
    
class BankAccountForm(forms.ModelForm):
    class Meta:
        model = BankAccount
        fields = [
            "bank_name",
            "bank_account_title",
            "bank_account_number",
            "is_default",
            "is_active",
        ]

    def __init__(self, *args, vendor=None, **kwargs):
        self.vendor = vendor
        super().__init__(*args, **kwargs)

    def clean_bank_account_number(self):
        account_number = self.cleaned_data.get("bank_account_number")

        if self.vendor:
            exists = BankAccount.objects.filter(
                vendor=self.vendor,
                bank_account_number=account_number
            ).exclude(pk=self.instance.pk).exists()

            if exists:
                raise forms.ValidationError(
                    "This bank account already exists."
                )

        return account_number