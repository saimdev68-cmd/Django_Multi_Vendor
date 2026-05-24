from django.db import models

# Create your models here.

class Category(models.Model):
    name = models.CharField(max_length=255,unique=True)
    image = models.ImageField(upload_to="category/image/",null=True,blank=True)

    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ["id"]
        verbose_name = "Category"
        verbose_name_plural = "Categories"


from vendor.models import Vendor

# Create your models here.

class Product(models.Model):
    vendor = models.ForeignKey(Vendor,on_delete=models.CASCADE,related_name="products")
    category = models.ForeignKey(Category,on_delete=models.SET_NULL,null=True,related_name="products")
    name = models.CharField(max_length=255)
    image = models.ImageField(upload_to="product/image/",null=True,blank=True)
    description = models.TextField()
    price = models.DecimalField(max_digits=12,decimal_places=2)
    old_price = models.DecimalField(max_digits=12,decimal_places=2)
    stock = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_published = models.BooleanField(default=True)
    is_slider = models.BooleanField(default=False)
    is_promotional = models.BooleanField(default=False)
    
    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ["-created_at"]