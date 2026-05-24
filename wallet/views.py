from django.contrib.auth.mixins import LoginRequiredMixin
from django.views import generic
from .models import Payment
from django.shortcuts import redirect

# Create your views here.

class MyPaymentView(LoginRequiredMixin,generic.ListView):
    template_name = "my_payment.html"
    context_object_name = "payments"
    paginator_class = 20

    def dispatch(self, request, *args, **kwargs):
        user = request.user
        if not user.is_vendor:
            return redirect ("store:home")
        if user.is_vendor and not user.vendor.is_approved:
            return redirect ("vendor:vendor_detail")
        return super().dispatch(request, *args, **kwargs)
    
    def get_queryset(self):
        return Payment.objects.filter(vendor=self.request.user.vendor).order_by("-created_at")