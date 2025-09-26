from django.db import models

from apps.auth.models import User


# Create your models here.


class Orders(models.Model):
    id = models.IntegerField(primary_key=True, editable=False)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="orders")
    data = models.TextField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
