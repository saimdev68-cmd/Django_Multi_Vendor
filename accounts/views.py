from django.contrib.auth.views import LoginView , LogoutView
from .forms import RegisterForm
from django.views import generic
from django.urls import reverse_lazy
from django.shortcuts import redirect
from django.contrib.auth import logout

# Create your views here.

class SignUpView(generic.CreateView):
    template_name = "signup.html"
    form_class = RegisterForm
    success_url = reverse_lazy("accounts:login")

class Loginview(LoginView):
    template_name = "login.html"

    def get_success_url(self):
        user = self.request.user
        if user.is_vendor and user.vendor.is_approved:
            return reverse_lazy ("vendor:vendor_dashboard")
        if user.is_vendor and not user.vendor.is_approved:
            return reverse_lazy("vendor:vendor_detail")
        return reverse_lazy ("store:home")

class Logoutview(LogoutView):
    def post(self,request):
        is_vendor = request.user.is_vendor
        logout(request)
        if is_vendor:
            return redirect ("accounts:login")
        else:
            return redirect ("store:home")