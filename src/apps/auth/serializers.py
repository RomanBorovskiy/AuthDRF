from rest_framework import serializers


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
