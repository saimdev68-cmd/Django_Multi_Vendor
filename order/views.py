from django.shortcuts import render , redirect , get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views import generic , View 
from cart.models import Cart
from django.contrib import messages
from .models import Order , OrderItem
from django.db import transaction
import stripe
from django.conf import settings
from django.urls import reverse


# Create your views here.


class MyOrderView(LoginRequiredMixin,generic.ListView):
    template_name = "my_order.html"
    context_object_name = "orders"
    paginate_by = 20

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_vendor:
            return redirect ("store:home")
        return super().dispatch(request, *args, **kwargs)
    
    def get_queryset(self):
        queryset = Order.objects.filter(user=self.request.user).order_by("-created_at")
        order = self.request.GET.get("order")
        if order == 'old':
            queryset = queryset.order_by("created_at")
        elif order == "new":
            queryset = queryset.order_by("-created_at")
        return queryset
    
class MyOrderReceivedView(LoginRequiredMixin,generic.ListView):
    template_name = "order_received.html"
    context_object_name = "orders"
    paginate_by = 20

    def dispatch(self, request, *args, **kwargs):
        user = request.user
        if not user.is_vendor:
            return redirect ("store:home")
        if user.is_vendor and not user.vendor.is_approved:
            return redirect ("vendor:vendor_detail")
        return super().dispatch(request, *args, **kwargs)
    
    def get_queryset(self):
        queryset = OrderItem.objects.filter(vendor=self.request.user.vendor).order_by("-created_at")
        status = self.request.GET.get("status")
        order = self.request.GET.get("order")
        if status == "pending":
            queryset = queryset.filter(status="pending")
        elif status == "process":
            queryset = queryset.filter(status="process")
        elif status == "delivered":
            queryset = queryset.filter(status="delivered")
        elif status == "return":
            queryset = queryset.filter(status="return")
        if order == 'old':
            queryset = queryset.order_by("created_at")
        elif order == "new":
            queryset = queryset.order_by("-created")
        return queryset
    
class OrderProcessingView(LoginRequiredMixin,View):
    def post(self,request,pk):
        order = get_object_or_404(OrderItem,pk=pk,vendor=request.user.vendor)
        if order.status == "pending":
            order.status = "process"
            order.save()
        return redirect ("order:order_received")
    
class OrderInformationView(LoginRequiredMixin,View):
    template_name = "order_information.html"

    def get(self,request):
        if request.user.is_vendor:
            return redirect ("store:home")
        cart = Cart.objects.get(user=request.user)
        items = cart.items.all()
        for item in items :
            product = item.product
            if product.stock == 0:
                item.delete()
            elif item.quantity > product.stock:
                item.quantity = product.stock
                item.save()
        if not items :
            messages.error(request,"Your Cart is empty")
            return redirect ("store:home")
        data = request.session.get("order_information",{})
        return render (request,self.template_name,{"data":data})
    def post(self,request):
        request.session["order_information"] = {
            "full_name":request.POST.get("full_name"),
            "address":request.POST.get("address"),
            "phone_number":request.POST.get("phone_number")
        }
        return redirect ("order:order_checkout")
    
class OrderCheckoutView(LoginRequiredMixin,View):
    def get(self,request):
        cart = Cart.objects.get(user=request.user)
        items = cart.items.all()
        data = request.session.get("order_information",{})
        if not items:
            messages.error(request,"Your Cart is empty")
            return redirect ("store:home")
        if not data:
            messages.error(request,"Order Information is required")
            return redirect ("order:order_information")
        return render (request,"order_checkout.html",{
            "data":data,
            "items":items,
            "cart":cart
        })
    def post(self,request):
        cart = Cart.objects.get(user=request.user)
        items = cart.items.all()
        data = request.session.get("order_information",{})
        if not items:
            messages.error(request,"Your Cart is empty")
            return redirect ("cart:my_cart")
        if not data:
            messages.error(request,"Order Information is required")
            return redirect ("order:order_information")
        for item in items:
            product = item.product
            if product.stock == 0:
                messages.error(request, f"{product.name} is out of stock")
                return redirect("cart:my_cart")

            if item.quantity > product.stock:
                messages.error(
                    request,
                    f"Only {product.stock} left for {product.name}"
                )
                return redirect("cart:my_cart")
        line_items = []
        for item in items:
            line_items.append(
                {
                    "price_data":{
                        "currency":"usd",
                        "product_data":{
                            "name":item.product.name
                        },
                        "unit_amount":int(item.product.price*100)
                    },
                    "quantity":item.quantity
                }
            )
        session = stripe.checkout.Session.create(
            line_items=line_items,
            payment_method_types=["card"],
            mode="payment",
            success_url=request.build_absolute_uri(reverse("order:payment_success"))+"?session_id={CHECKOUT_SESSION_ID}",
            cancel_url=request.build_absolute_uri(reverse("order:order_checkout"))
        )
        return redirect (session.url)
    
class PaymentSuccessView(LoginRequiredMixin,View):
    def get(self,request):
        cart = Cart.objects.get(user=request.user)
        items = cart.items.all()
        data = request.session.get("order_information")
        session_id = request.GET.get("session_id")
        if not session_id:
            return redirect ("store:my_cart")
        if not items:
            return redirect ("store:my_cart")
        if not data :
            return redirect ("store:my_cart")
        try:
            session = stripe.checkout.Session.retrieve(session_id)
        except Exception as e:
            messages.error(request,"Payment verification is failed")
            return redirect ("cart:my_cart")
        if session.payment_status != "paid":
            messages.error(request,"Payment not completed")
            return redirect ("store:home")
        with transaction.atomic():
            order = Order.objects.create(
                user=request.user,
                full_name = data.get("full_name"),
                address = data.get("address"),
                phone_number = data.get("phone_number"),
                total_amount = cart.cart_total ,
                stripe_session_id= session_id,
                is_paid= True
            )
            for item in items:
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    vendor=item.product.vendor,
                    price=item.product.price,
                    quantity = item.quantity,
                    sub_total = item.product_total,
                )
                item.product.stock -= item.quantity
                item.product.save()
            del request.session["order_information"]
            items.delete()
        messages.success(request,"Order Placed Successfully")
        return redirect ("store:home")