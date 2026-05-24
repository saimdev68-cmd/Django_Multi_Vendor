from django.views import View , generic
from .models import Cart , CartItem 
from product.models import Product
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect , get_object_or_404
from django.db import transaction

# Create your views here.

class MyCartView(LoginRequiredMixin,generic.DetailView):
    template_name = "my_cart.html"
    context_object_name = "cart"

    def dispatch(self, request, *args, **kwargs):
        user = request.user
        if user.is_vendor and not user.vendor.is_approved:
            return redirect ("vendor:vendor_detail")
        if user.is_vendor and user.vendor.is_approved:
            return redirect ("vendor:vendor_dashboard")
        return super().dispatch(request, *args, **kwargs)
    
    def get_object(self, queryset = None):
        return Cart.objects.get(user=self.request.user)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        cart = Cart.objects.get(user=self.request.user)
        items = cart.items.all()
        with transaction.atomic():
            for item in items:
                if item.product.stock == 0:
                    item.quantity = 0
                    item.save()
                elif item.quantity > item.product.stock :
                    item.quantity = item.product.stock
                    item.save()
        context["items"] = items
        return context
    
class AddToCartView(LoginRequiredMixin,View):
    def post(self,request,pk):
        if request.user.is_vendor:
            return redirect ("store:home")
        product = get_object_or_404(Product,pk=pk)
        if not product.is_published:
            return redirect ("store:home")
        if product.stock == 0:
            return redirect ("store:home")
        cart = Cart.objects.get(user=request.user)
        cart_item , created = CartItem.objects.get_or_create(
            cart=cart,
            product=product
        )
        if not created:
            if cart_item.quantity < product.stock:
                cart_item.quantity += 1
                cart_item.save()
        return redirect ("cart:my_cart")
    
class IncreaseQuantityView(LoginRequiredMixin,View):
    def post(self,request,pk):
        cart_item = get_object_or_404(CartItem,pk=pk,cart__user=request.user)
        if cart_item.quantity < cart_item.product.stock:
            cart_item.quantity += 1
            cart_item.save()
        return redirect ("cart:my_cart")
    
class DecreaseQuantityView(LoginRequiredMixin,View):
    def post(self,request,pk):
        cart_item = get_object_or_404(CartItem,pk=pk,cart__user=request.user)
        if cart_item.quantity > 1 :
            cart_item.quantity -= 1
            cart_item.save()
            return redirect ("cart:my_cart")
        else:
            cart_item.delete()
            return redirect ("cart:my_cart")
        
class DeleteFromCartView(LoginRequiredMixin,View):
    def post(self,request,pk):
        cart_item = get_object_or_404(CartItem,pk=pk,cart__user=request.user)
        cart_item.delete()
        return redirect ("cart:my_cart")
