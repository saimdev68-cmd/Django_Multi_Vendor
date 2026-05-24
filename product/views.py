from django.views import generic , View
from .models import Product
from .forms import ProductForm
from django.urls import reverse_lazy , reverse
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect , get_object_or_404
from django.db.models import Avg
from vendor.models import Vendor
from review.models import Review
from review.forms import ReviewForm

# Create your views here.

class MyProductView(LoginRequiredMixin,generic.ListView):
    template_name = "my_product.html"
    context_object_name = "products"

    def dispatch(self, request, *args, **kwargs):
        user = request.user
        if not user.is_vendor:
            return redirect ("store:home")
        if user.is_vendor and not user.vendor.is_approved:
            return redirect ("vendor:vendor_detail")
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        user = self.request.user
        queryset = Product.objects.filter(vendor=user.vendor)
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["product_count"] = Product.objects.filter(vendor=self.request.user.vendor).count()
        return context
    
class ProductCreateView(LoginRequiredMixin,generic.CreateView):
    template_name = "product_create.html"
    form_class = ProductForm
    success_url = reverse_lazy("product:my_product")

    def dispatch(self, request, *args, **kwargs):
        user = request.user
        if not user.is_vendor :
            return redirect ("store:home")
        if user.is_vendor and not user.vendor.is_approved:
            return redirect ("vendor:vendor_detail")
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.vendor = self.request.user.vendor
        return super().form_valid(form)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["vendor"] = Vendor.objects.get(user=self.request.user)
        return context
     
class ProductUpdateView(LoginRequiredMixin,generic.UpdateView):
    template_name = "product_update.html"
    form_class = ProductForm

    def dispatch(self, request, *args, **kwargs):
        user = request.user
        if not user.is_vendor :
            return redirect ("store:home")
        if user.is_vendor and not user.vendor.is_approved:
            return redirect ("vendor:vendor_detail")
        return super().dispatch(request, *args, **kwargs)
    
    def get_queryset(self):
        return (Product.objects.filter(vendor=self.request.user.vendor))
    
    def get_success_url(self):
        return reverse ("product:product_detail",kwargs={"pk":self.object.pk})
    
    
class ProductDetailView(generic.DetailView):
    template_name = "product_detail.html"
    model = Product
    context_object_name = "product"

    def get_queryset(self):
        return Product.objects.select_related("category").prefetch_related("reviews","reviews__user")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        review = self.object.reviews.all()
        context["form"] = ReviewForm()
        context["reviews"] = review
        context["avg_rating"] = review.aggregate(avg=Avg("rating"))["avg"] or 0
        return context

class ProductDeleteView(LoginRequiredMixin,generic.DeleteView):
    model = Product
    success_url = reverse_lazy("product:my_product")

    def get_queryset(self):
        queryset = Product.objects.filter(vendor=self.request.user.vendor)
        return queryset 
    
class ProductReviewCreateView(LoginRequiredMixin,View):
    def post(self,request,pk):
        form = ReviewForm(request.POST)
        product = get_object_or_404(Product,pk=pk)
        user = request.user 
        if user.is_vendor :
            return redirect ("product:product_detail",pk=product.pk)
        if Review.objects.filter(user=user,product=product).exists():
            return redirect ("product:product_detail",pk=product.pk)
        if form.is_valid():
            review = form.save(commit=False)
            review.product = product
            review.user = user
            review.save()
        return redirect ("product:product_detail",pk=product.pk)
    