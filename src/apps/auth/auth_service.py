from rest_framework.exceptions import AuthenticationFailed

from .jwt_service import JWTService
from .models import User


class AuthService:
    @classmethod
    def authenticate_user(cls, email=None, password=None):
        # Валидация входных параметров
        if not password:
            raise AuthenticationFailed("Пароль обязателен")

        if not email:
            raise AuthenticationFailed("Укажите username или email")

        # Ищем пользователя в базе
        user = cls._find_and_authenticate_user(email, password)

        # Генерируем токены
        tokens = JWTService.create_tokens_for_user(user)

        return {
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
            },
            'tokens': tokens
        }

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
