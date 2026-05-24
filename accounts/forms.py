from django import forms
from .models import CustomUser
from django.contrib.auth.forms import UserCreationForm

class RegisterForm(UserCreationForm):
    is_vendor = forms.BooleanField(required=False,label="Register as vendor")
    class Meta:
        model = CustomUser
        fields = ["username","email","password1","password2","is_vendor"]