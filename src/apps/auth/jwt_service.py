import datetime

import jwt
from django.conf import settings

from .models import User


class JWTService:
    # Секретный ключ для подписи (HS256)
    SECRET_KEY = settings.SECRET_KEY

    # Алгоритм подписи
    ALGORITHM = 'HS256'

    # Время жизни токенов
    ACCESS_TOKEN_LIFETIME = datetime.timedelta(minutes=15)
    REFRESH_TOKEN_LIFETIME = datetime.timedelta(days=7)

    @classmethod
    def create_access_token(cls, user, session_id):
        """Создание access token"""
        payload = {
            'token_type': 'access',
            'user_id': str(user.id),
            'username': user.username,
            'exp': datetime.datetime.utcnow() + cls.ACCESS_TOKEN_LIFETIME,
            'iat': datetime.datetime.utcnow(),
            'jti': str(session_id),
        }
        return jwt.encode(payload, cls.SECRET_KEY, algorithm=cls.ALGORITHM)

    @classmethod
    def create_refresh_token(cls, user, session_id):
        """Создание refresh token"""
        payload = {
            'token_type': 'refresh',
            'user_id': str(user.id),
            'exp': datetime.datetime.utcnow() + cls.REFRESH_TOKEN_LIFETIME,
            'iat': datetime.datetime.utcnow(),
            'jti': str(session_id),
        }
        return jwt.encode(payload, cls.SECRET_KEY, algorithm=cls.ALGORITHM)

    @classmethod
    def create_tokens_for_user(cls, user, session_id):
        """Создание пары access и refresh токенов"""
        return (cls.create_access_token(user, session_id),
                cls.create_refresh_token(user, session_id))

    @classmethod
    def verify_token(cls, token):
        """Верификация токена и получение payload"""
        try:
            payload = jwt.decode(token, cls.SECRET_KEY, algorithms=[cls.ALGORITHM])
            return payload
        except jwt.ExpiredSignatureError:
            raise ValueError('Token expired')
        except jwt.InvalidTokenError:
            raise ValueError('Invalid token')

    @classmethod
    def get_user_from_token(cls, token):
        """Получение пользователя из токена"""
        payload = cls.verify_token(token)

        if payload.get('token_type') != 'access':
            raise ValueError('Not an access token')

        user_id = payload.get('user_id')
        try:
            return User.objects.get(id=user_id)
        except User.DoesNotExist:
            raise ValueError('User not found')
