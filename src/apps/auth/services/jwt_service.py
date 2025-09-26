import datetime

import jwt
from django.conf import settings

from apps.auth.models import User, Session


class JWTService:
    # Секретный ключ для подписи (HS256)
    SECRET_KEY = settings.SECRET_KEY

    # Алгоритм подписи
    ALGORITHM = "HS256"

    # Время жизни токенов

    ACCESS_TOKEN_LIFETIME = settings.ACCESS_TOKEN_LIFETIME
    REFRESH_TOKEN_LIFETIME = settings.REFRESH_TOKEN_LIFETIME

    @classmethod
    def create_access_token(cls, user: User, session: Session):
        """Создание access token"""
        now = datetime.datetime.now()
        payload = {
            "token_type": "access",
            "user_id": str(user.id),
            "exp": now + cls.ACCESS_TOKEN_LIFETIME,
            "iat": now,
            "jti": str(session.id),
        }
        return jwt.encode(payload, cls.SECRET_KEY, algorithm=cls.ALGORITHM)

    @classmethod
    def create_refresh_token(cls, user: User, session: Session):
        """Создание refresh token"""
        payload = {
            "token_type": "refresh",
            "user_id": str(user.id),
            "exp": session.updated_at + cls.REFRESH_TOKEN_LIFETIME,
            "iat": session.updated_at,
            "jti": str(session.id),
        }
        return jwt.encode(payload, cls.SECRET_KEY, algorithm=cls.ALGORITHM)

    @classmethod
    def create_tokens(cls, user: User, session: Session):
        """Создание пары access и refresh токенов"""
        return (cls.create_access_token(user, session), cls.create_refresh_token(user, session))

    @classmethod
    def extract_payload(cls, token):
        """Верификация токена и получение payload"""
        try:
            payload = jwt.decode(token, cls.SECRET_KEY, algorithms=[cls.ALGORITHM])
            return payload
        except jwt.ExpiredSignatureError:
            raise ValueError("Token expired")
        except jwt.InvalidTokenError:
            raise ValueError("Invalid token")

    @classmethod
    def get_user_from_payload(cls, payload):
        """Получение пользователя из токена"""
        if payload.get("token_type") != "access":
            raise ValueError("Not an access token")

        user_id = payload.get("user_id")
        try:
            return User.objects.get(id=user_id)
        except User.DoesNotExist:
            raise ValueError("User not found")

    @classmethod
    def validate_refresh_payload(cls, payload, session: Session):
        """
        Верификация refresh токена, сравниваем с данными сессии
        Сравниваем id сессии и дату обновления сессии
        """
        return (
            payload["token_type"] == "refresh"
            and payload["jti"] == str(session.id)
            and payload["iat"] == int(session.updated_at.timestamp())
        )
