from django.urls import path
from .views import (
    VendorDashboardView,
    VendorCreateView,
    VendorDetailView,
    VendorUpdateView,
    BankCreateView,
    BankUpdateView
)


app_name = "vendor"

urlpatterns = [
    path("dashboard/",VendorDashboardView.as_view(),name="dashboard"),
    path("add/",VendorCreateView.as_view(),name="add"),
    path("detail/",VendorDetailView.as_view(),name="detail"),
    path("edit/",VendorUpdateView.as_view(),name="edit"),
    path("bank/add/",BankCreateView.as_view(),name="bank_add"),
    path("bank/edit/<int:pk>/",BankUpdateView.as_view(),name="bank_edit")
]