from django.urls import path
from . import views

app_name = "buyer"

urlpatterns = [
    path("detail/",views.BuyerDetailView.as_view(),name="buyer_detail"),
    path("update/",views.BuyerUpdateView.as_view(),name="buyer_update"),
    path("dashboard/",views.BuyerDashboardView.as_view(),name="buyer_dashboard")
]
