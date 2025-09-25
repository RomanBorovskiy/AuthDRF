import uuid

from rest_framework.exceptions import AuthenticationFailed

from apps.auth.services.jwt_service import JWTService
from apps.auth.models import User, Session


class AuthService:
    @classmethod
    def authenticate_user(cls, email: str, password: str) -> User:
        # Валидация входных параметров
        if not password:
            raise AuthenticationFailed("Пароль обязателен")

        if not email:
            raise AuthenticationFailed("Укажите username или email")

        # Ищем пользователя в базе
        user = cls._find_and_authenticate_user(email, password)

        return user

    @classmethod
    def _find_and_authenticate_user(cls, email: str, password: str) -> User:
        user = User.objects.filter(email=email).first()

        if not user:
            raise AuthenticationFailed("Пользователь не найден")

        if not user.is_active:
            raise AuthenticationFailed("Учетная запись неактивна")

        if not user.check_password(password):
            raise AuthenticationFailed("Неверный пароль")

        return user

    @classmethod
    def register_user(cls, username: str, email: str, password: str) -> User:
        if User.objects.filter(email=email).exists():
            raise AuthenticationFailed("Пользователь с таким email уже существует")

        user = User(username=username, email=email.strip().lower())
        user.set_password(password)
        user.save()
        return user

    @classmethod
    def delete_user(cls, user_id: uuid.UUID) -> bool:
        record_updated = User.objects.filter(id=user_id).update(is_active=False)
        Session.objects.filter(user_id=user_id).delete()
        return record_updated > 0

    @classmethod
    def add_session(cls, user_id: uuid.UUID, info: dict) -> Session:
        return Session.objects.create(user_id=user_id, info=info)

    @classmethod
    def valid_session(cls, user_id: uuid.UUID, session_id: uuid.UUID) -> Session:
        return Session.objects.filter(user_id=user_id, id=session_id).first()

    @classmethod
    def invalidate_session(cls, user_id: uuid.UUID, session_id: uuid.UUID) -> bool:
        session = Session.objects.filter(user_id=user_id, id=session_id).first()
        if not session:
            return False
        session.delete()
        return True

    @classmethod
    def do_login(cls, email: str, password: str, session_info: dict) -> (User, Session, str, str):
        user = cls.authenticate_user(email, password)
        session = cls.add_session(user.id, info=session_info)
        timestamp = session.updated_at
        access, refresh = JWTService.create_tokens(user, session)
        return user, session, access, refresh

    @classmethod
    def do_logout(cls, payload: dict):
        user_id, session_id = payload["user_id"], payload["jti"]
        session = Session.objects.filter(user_id=user_id, id=session_id).first()
        if not session:
            raise AuthenticationFailed("Сессия не существует")

        if not JWTService.validate_refresh_payload(payload, session):
            raise AuthenticationFailed("Неверный refresh токен")

        session.delete()

    @classmethod
    def do_refresh_session(cls, old_payload: dict) -> (str, str):
        user_id, session_id = old_payload["user_id"], old_payload["jti"]
        session = Session.objects.filter(user_id=user_id, id=session_id).first()

        if not session:
            raise AuthenticationFailed("Сессия не существует")

        if not JWTService.validate_refresh_payload(old_payload, session):
            raise AuthenticationFailed("Неверный refresh токен")

        user = User.objects.filter(id=user_id).first()

        if not user:
            raise AuthenticationFailed("Пользователь не найден")

        if not user.is_active:
            raise AuthenticationFailed("Учетная запись неактивна")

        session.update_timestamp()

        access, refresh = JWTService.create_tokens(user, session)

        return access, refresh
