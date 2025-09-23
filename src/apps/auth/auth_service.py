from rest_framework.exceptions import AuthenticationFailed

from .models import User, Session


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
            raise AuthenticationFailed("Пользователь с таким email уже существует")

        user = User(username=username, email=email.strip().lower())
        user.set_password(password)
        user.save()
        return user

    @classmethod
    def add_session(cls, user, info) -> Session:
        return Session.objects.create(user=user, info=info)

    @classmethod
    def is_valid_session(cls, user, session_id) -> bool:
        return Session.objects.filter(user=user, id=session_id).exists()

    @classmethod
    def invalidate_session(cls, user, session_id) -> bool:
        session = Session.objects.filter(user=user, id=session_id).first()
        if not session:
            return False
        session.delete()
        return True

    @classmethod
    def update_session(cls, session_id):
        Session.objects.filter(id=session_id).save(fields=["updated_at"])
