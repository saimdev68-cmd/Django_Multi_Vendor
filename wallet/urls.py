from django.urls import path
from . import views

app_name = "payment"

urlpatterns = [
    path("my_payment",views.MyPaymentView.as_view(),name="my_payment")
]
