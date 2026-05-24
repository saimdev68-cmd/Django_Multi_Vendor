from django.db import models
from accounts.models import CustomUser

# Create your models here.

class Buyer(models.Model):
    user = models.OneToOneField(CustomUser,on_delete=models.CASCADE,related_name="buyer")
    name = models.CharField(max_length=255)
    image = models.ImageField(upload_to="buyer/image/")
    phone_number = models.CharField(max_length=13)
    address = models.TextField()

    def __str__(self):
        return self.name