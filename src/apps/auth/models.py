import uuid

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
    is_superuser = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.id}:{self.username}:{self.email}"

    def check_password(self, password):
        return verify_password(password, self.password)

    def set_password(self, password):
        self.password = hash_password(password)

    def is_allow(self, resource_name, action):
        if self.is_superuser:
            return True

        return self.roles.filter(
            permissions__resource=resource_name.strip().lower(),
            permissions__action=action.strip().lower()
        ).exists()

    def get_permissions(self, resource_name):
        return self.roles.filter(
            permissions__resource=resource_name.strip().lower()
        ).values_list('permissions__action', flat=True)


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


class Actions(models.TextChoices):
    CREATE = 'create'
    READ = 'read'
    UPDATE = 'update'
    DELETE = 'delete'
    READ_OWN = 'read_own'
    UPDATE_OWN = 'update_own'
    DELETE_OWN = 'delete_own'


class Permission(models.Model):
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="permissions")
    action = models.CharField(max_length=100, choices=Actions.choices)
    resource = models.CharField(max_length=100)

    class Meta:
        unique_together = ('role', 'action', 'resource')


