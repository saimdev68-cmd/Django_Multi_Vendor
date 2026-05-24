from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Buyer
from .forms import BuyerForm
from django.urls import reverse_lazy
from django.views import generic
from django.shortcuts import redirect
from order.models import Order
from django.db.models import Sum

# Create your views here.

class BuyerDetailView(LoginRequiredMixin,generic.DetailView):
    template_name = "buyer_detail.html"
    context_object_name = "buyer"

    def dispatch(self, request, *args, **kwargs):
        user = request.user
        if user.is_vendor and user.vendor.is_approved:
            return redirect ("vendor:vendor_dashboard")
        if user.is_vendor and not user.vendor.is_approved:
            return redirect ("vendor:vendor_detail")
        return super().dispatch(request, *args, **kwargs)
    
    def get_object(self, queryset = None):
        return Buyer.objects.get(user=self.request.user)
    
class BuyerUpdateView(LoginRequiredMixin,generic.UpdateView):
    template_name = "buyer_update.html"
    form_class = BuyerForm
    success_url = reverse_lazy("buyer:buyer_detail")

    def dispatch(self, request, *args, **kwargs):
        user = request.user
        if user.is_vendor and user.vendor.is_approved:
            return redirect ("vendor:vendor_dashboard")
        if user.is_vendor and not user.vendor.is_approved:
            return redirect ("vendor:vendor_detail")
        return super().dispatch(request, *args, **kwargs)
    
    def get_object(self, queryset = None):
        return Buyer.objects.get(user=self.request.user)
    
class BuyerDashboardView(LoginRequiredMixin,generic.TemplateView):
    template_name = "buyer_dashboard.html"
    
    def dispatch(self, request, *args, **kwargs):
        user = request.user
        if user.is_vendor and user.vendor.is_approved:
            return redirect ("vendor:vendor_dashboard")
        if user.is_vendor and not user.vendor.is_approved:
            return redirect ("vendor:vendor_detail")
        return super().dispatch(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        order = Order.objects.filter(user=self.request.user)
        context["order_count"] = order.count()
        context["spend"] = order.aggregate(total=Sum("total_amount"))["total"] or 0
        return context
    