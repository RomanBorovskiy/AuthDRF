from rest_framework import serializers

from apps.auth.models import User, Role, Session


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
    class Meta:
        model = Role
        fields = ['id', 'name']


class SessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Session
        fields = ['id', 'info', 'created_at', 'updated_at']


class UserSerializer(serializers.ModelSerializer):
    sessions = SessionSerializer(many=True, read_only=True)
    roles = RolesSerializer(many=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'is_active', 'created_at', 'sessions', 'roles']
        read_only_fields = ['id', 'created_at', 'sessions', 'roles', 'is_active']

        def create(self, validated_data):
            user = super().create(validated_data)
            user.set_password(validated_data["password"])
            user.save()
            return user