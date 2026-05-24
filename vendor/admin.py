from django.contrib import admin
from .models import Vendor, BankAccount

class BankAccountInline(admin.TabularInline):
    model = BankAccount
    extra = 0
    fields = ["bank_name","bank_account_title","bank_account_number","is_default","is_active","created_at",]
    readonly_fields = ["created_at"]
    show_change_link = True

@admin.register(Vendor)
class VendorAdmin(admin.ModelAdmin):

    list_display = ["shop_name","user","phone_number","status","is_active_status","created_at",]
    list_filter = ["status","created_at"]
    search_fields = ["shop_name","user__email","phone_number"]
    readonly_fields = ["created_at","updated_at"]
    inlines = [BankAccountInline]

    fieldsets = [
        ("Basic Information", {
            "fields": (
                "user",
                "shop_name",
                "shop_logo",
                "phone_number",
                "warehouse_address",
            )
        }),
        ("Status", {
            "fields": ("status",)
        }),
        ("Timestamps", {
            "fields": ("created_at", "updated_at"),
        }),
    ]

    def is_active_status(self, obj):
        return obj.status == "approved"
    is_active_status.boolean = True
    is_active_status.short_description = "Active"