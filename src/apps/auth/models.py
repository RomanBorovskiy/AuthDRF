import uuid
from datetime import datetime

from django.db import models
from django.utils import timezone

from .utils import hash_password, verify_password


class User(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True, max_length=100)
    username = models.CharField(max_length=100)
    password = models.CharField(max_length=100)
    roles = models.ManyToManyField("Role", related_name="users")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.id}:{self.username}:{self.email}"

    def check_password(self, password):
        return verify_password(password, self.password)

    def set_password(self, password):
        self.password = hash_password(password)


class Session(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sessions")
    info = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def update_timestamp(self):
        """
        Обновляет метку времени сессии
        """
        timestamp = timezone.now()
        self.updated_at = timestamp
        self.save(update_fields=["updated_at"])


class Role(models.Model):
    id = models.IntegerField(primary_key=True)
    name = models.CharField(max_length=100, unique=True)
    is_system = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
