from django.urls import path
from . import views

app_name = "order"

urlpatterns = [
    path("my_order/",views.MyOrderView.as_view(),name="my_order"),
    path("information/",views.OrderInformationView.as_view(),name="order_information"),
    path("checkout/",views.OrderCheckoutView.as_view(),name="order_checkout"),
    path("payment/success/",views.PaymentSuccessView.as_view(),name="payment_success"),
    path("received/",views.MyOrderReceivedView.as_view(),name="order_received"),
    path("<int:pk>/status/",views.OrderProcessingView.as_view(),name="order_processing"),
]
