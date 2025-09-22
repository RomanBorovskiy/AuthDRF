import uuid

from django.db import models

from .managers import UserManager


class User(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True, blank=True, null=True)
    username = models.CharField(max_length=100)
    password = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_login = models.DateTimeField(blank=True, null=True)

    objects = UserManager()

    def __str__(self):
        return f'{self.id}:{self.username}:{self.email}'

    def check_password(self, password):
        return User.objects.verify_password(password, self.password)
