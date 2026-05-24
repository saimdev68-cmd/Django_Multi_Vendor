from django.urls import path
from . import views

app_name = "product"

urlpatterns = [
    path("my_product/",views.MyProductView.as_view(),name="my_product"),
    path("create/",views.ProductCreateView.as_view(),name="product_create"),
    path("<int:pk>/update/",views.ProductUpdateView.as_view(),name="product_update"),  
    path("<int:pk>/detail/",views.ProductDetailView.as_view(),name='product_detail'),
    path("<int:pk>/delete/",views.ProductDeleteView.as_view(),name="product_delete"), 
    path("<int:pk>/review/create/",views.ProductReviewCreateView.as_view(),name="review_create"),
]
