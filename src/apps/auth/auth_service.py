from rest_framework.exceptions import AuthenticationFailed

from .models import User


class AuthService:
    @classmethod
    def authenticate_user(cls, email=None, password=None) -> (User, dict):
        # Валидация входных параметров
        if not password:
            raise AuthenticationFailed("Пароль обязателен")

        if not email:
            raise AuthenticationFailed("Укажите username или email")

        # Ищем пользователя в базе
        user = cls._find_and_authenticate_user(email, password)

        return user

    @classmethod
    def _find_and_authenticate_user(cls, email, password) -> User:
        user = User.objects.filter(email=email).first()

        if not user:
            raise AuthenticationFailed("Пользователь не найден")

        if not user.is_active:
            raise AuthenticationFailed("Учетная запись неактивна")

        if not user.check_password(password):
            raise AuthenticationFailed("Неверный пароль")

        return user

    @classmethod
    def create_user(cls, username, email, password) -> User:
        if User.objects.filter(email=email).exists():
            raise AuthenticationFailed('Пользователь с таким email уже существует')

        user = User.objects.create_user(username, email, password)
        return user

