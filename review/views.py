from django.shortcuts import render
from .models import Review
from .forms import ReviewForm
from django.urls import reverse_lazy , reverse
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views import generic
from django.shortcuts import get_object_or_404 , redirect
from product.models import Product
from django.contrib import messages

# Create your views here.

class ReviewUpdateView(LoginRequiredMixin,generic.UpdateView):
    template_name = 'review_update.html'
    model = Review
    form_class = ReviewForm
    
    def get_queryset(self):
        return Review.objects.filter(user=self.request.user)
    
    def get_success_url(self):
        return reverse("product:product_detail",kwargs={"pk":self.object.product.pk})
    
class ReviewDeleteView(LoginRequiredMixin,generic.DeleteView):
    model = Review

    def get_queryset(self):
        return Review.objects.filter(user=self.request.user)
    
    def get_success_url(self):
        return reverse("product:product_detail",kwargs={"pk":self.object.product.pk})