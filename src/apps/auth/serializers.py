from collections import defaultdict

from rest_framework import serializers

from apps.auth.services.auth_service import AuthService
from apps.auth.models import User, Role, Session, Permission


class UserLoginSerializer(serializers.Serializer):
    """
    Сериализатор для валидации данных при входе
    """

    email = serializers.EmailField(required=True)
    password = serializers.CharField(required=True)

    def validate(self, data):
        """
        Проверяем данные
        """
        email = data.get("email")
        password = data.get("password")

        if not password:
            raise serializers.ValidationError("Пароль обязателен")

        if not email:
            raise serializers.ValidationError("Укажите email")

        return data


class UserRegisterSerializer(serializers.Serializer):
    """
    Сериализатор для валидации данных при регистрации
    """

    username = serializers.CharField(required=True)
    email = serializers.EmailField(required=True)
    password = serializers.CharField(required=True)


class RefreshSerializer(serializers.Serializer):
    """
    Сериализатор для выхода
    """

    refresh_token = serializers.CharField()


class LogoutSerializer(serializers.Serializer):
    """
    Сериализатор для выхода
    """

    refresh_token = serializers.CharField()


class RolesSerializer(serializers.ModelSerializer):
    """
    Сериализатор для ролей
    """
    is_system = serializers.BooleanField(required=False, default=False)

    class Meta:
        model = Role
        fields = ['id', 'name', 'is_system', 'created_at', 'updated_at']
        read_only_fields = ['id']

    def validate_name(self, value):
        """Валидация названия роли"""
        if len(value.strip()) < 2:
            raise serializers.ValidationError("Название роли должно содержать минимум 2 символа")
        return value.strip()


class SessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Session
        fields = ['id', 'info', 'created_at', 'updated_at']


class UserSerializer(serializers.ModelSerializer):
    sessions = SessionSerializer(many=True, read_only=True, required=False)
    roles = RolesSerializer(many=True, required=False)
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'is_active', 'created_at', 'sessions', 'roles']
        read_only_fields = ['id', 'created_at', 'sessions', 'roles']

    def create(self, validated_data):
        user = AuthService.register_user(**validated_data)
        return user

    def update(self, instance, validated_data):
        # Меняем пароль на хэш
        if 'password' in validated_data:
            instance.set_password(validated_data['password'])
            validated_data['password'] = instance.password

        return super().update(instance, validated_data)


class RolePermissionSerializer(serializers.Serializer):
    permissions = serializers.DictField(
        child=serializers.ListField(child=serializers.CharField()),
        required=False)

    def to_internal_value(self, data):
        # Преобразуем входные данные в формат для сериализации
        data = {"permissions": data}
        return super().to_internal_value(data)

    @staticmethod
    def get_permissions(role: Role):
        permissions_dict = defaultdict(list)

        for perm in role.permissions.all().order_by('resource', 'action'):
            permissions_dict[perm.resource].append(perm.action)

        return dict(permissions_dict)

    def create(self, validated_data):
        role = self.context['role']
        permission_map = validated_data['permissions']

        for resource, actions in permission_map.items():
            for action in actions:
                # Находим или создаем разрешение
                permission, _ = Permission.objects.get_or_create(
                    role=role,
                    resource=resource,
                    action=action,
                )
        return self.get_permissions(role)

    def delete(self, validated_data):
        role = self.context['role']
        permission_map = validated_data['permissions']

        for resource, actions in permission_map.items():
            # Находим все разрешения для объекта
            permissions = Permission.objects.filter(
                role=role,
                resource=resource,
                action__in=actions
            )
            # Удаляем связи
            permissions.delete()

        return self.get_permissions(role)

    def to_representation(self, instance):
        if isinstance(instance, dict):
            return instance
        return self.get_permissions(instance)
