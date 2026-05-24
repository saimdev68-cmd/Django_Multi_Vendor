from django.db import models
from product.models import Product
from accounts.models import CustomUser

# Create your models here.

class Review(models.Model):
    RATING_CHOICE = [
        (1,"⭐"),
        (2,"⭐⭐"),
        (3,"⭐⭐⭐"),
        (4,"⭐⭐⭐⭐"),
        (5,"⭐⭐⭐⭐⭐")
    ]
    product = models.ForeignKey(Product,on_delete=models.CASCADE,related_name="reviews")
    user = models.ForeignKey(CustomUser,on_delete=models.CASCADE,related_name="reviews")
    comment = models.TextField()
    rating = models.IntegerField(choices=RATING_CHOICE)
    created_at = models.DateTimeField(auto_now_add=True)
