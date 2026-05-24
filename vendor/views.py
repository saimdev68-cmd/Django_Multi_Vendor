from django.shortcuts import render , redirect
from django.views.generic import TemplateView , CreateView , DetailView , UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin
from accounts.models import CustomUser
from .models import Vendor , BankAccount
from .forms import VendorForm , BankAccountForm
from django.urls import reverse_lazy

# Create your views here.

class VendorDashboardView(LoginRequiredMixin,TemplateView):
    template_name = "vendor_dashboard.html"

    def dispatch(self, request, *args, **kwargs):
        if request.user.role != CustomUser.Role.VENDOR:
            return redirect ("home")
        return super().dispatch(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["exist"] = Vendor.objects.filter(user=self.request.user).exists()
        return context
    
class VendorCreateView(LoginRequiredMixin,CreateView):
    template_name = "vendor_create.html"
    form_class = VendorForm
    success_url = reverse_lazy("vendor:dashboard")

    def dispatch(self, request, *args, **kwargs):
        user = request.user
        if user.role != CustomUser.Role.VENDOR:
            return redirect ("home")
        if Vendor.objects.filter(user=user).exists():
            return redirect ("vendor:dashboard")
        return super().dispatch(request, *args, **kwargs)
    
    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)
    
class VendorDetailView(LoginRequiredMixin,DetailView):
    template_name = "vendor_detail.html"
    context_object_name = "vendor"

    def dispatch(self, request, *args, **kwargs):
        if not Vendor.objects.filter(user=self.request.user):
            return redirect ("vendor:dashboard")
        return super().dispatch(request, *args, **kwargs)
    
    def get_object(self, queryset = None):
        return Vendor.objects.prefetch_related("bank_accounts").get(user=self.request.user)
    
class VendorUpdateView(LoginRequiredMixin,UpdateView):
    template_name = "vendor_update.html"
    form_class = VendorForm
    context_object_name = "vendor"
    success_url = reverse_lazy("vendor:dashboard")

    def dispatch(self, request, *args, **kwargs):
        if not Vendor.objects.filter(user=self.request.user):
            return redirect ("vendor:dashboard")
        return super().dispatch(request, *args, **kwargs)
    
    def get_object(self, queryset = None):
        return Vendor.objects.get(user=self.request.user)
    
class BankCreateView(LoginRequiredMixin,CreateView):
    template_name = "bank_create.html"
    form_class = BankAccountForm
    success_url = reverse_lazy("vendor:dashboard")

    def dispatch(self, request, *args, **kwargs):
        user = request.user
        if user.role != CustomUser.Role.VENDOR:
            return redirect ("home")
        if not Vendor.objects.filter(user=self.request.user).exists():
            return redirect ("vendor:dashboard")
        return super().dispatch(request, *args, **kwargs)
    
    def form_valid(self, form):
        form.instance.vendor = self.request.user.vendor
        return super().form_valid(form)
    
class BankUpdateView(LoginRequiredMixin,UpdateView):
    template_name = "bank_update.html"
    form_class = BankAccountForm
    success_url = reverse_lazy("vendor:dashboard")

    def dispatch(self, request, *args, **kwargs):
        user = request.user
        if user.role != CustomUser.Role.VENDOR:
            return redirect ("home")
        return super().dispatch(request, *args, **kwargs)
    
    def get_queryset(self):
        return BankAccount.objects.filter(vendor=self.request.user.vendor)