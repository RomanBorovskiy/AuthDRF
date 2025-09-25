from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

from apps.auth.services.jwt_service import JWTService


class JwtAuthentication(BaseAuthentication):
    def authenticate(self, request):
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            # Если токена нет, возвращаем None - запрос будет анонимным
            return None

        try:
            token_type, token = auth_header.split()
            if token_type.lower() != "bearer":
                raise AuthenticationFailed('Invalid token type. Use "Bearer".')
        except ValueError:
            raise AuthenticationFailed("Invalid authorization header format.")

        try:
            payload = JWTService.extract_payload(token)
            user = JWTService.get_user_from_payload(payload)

        except ValueError as e:
            raise AuthenticationFailed("Ошибка авторизации: " + str(e))

        if not user.is_active:
            raise AuthenticationFailed("Пользователь не активен.")

        return user, payload

    def authenticate_header(self, request):
        """Возвращает строку для заголовка WWW-Authenticate."""
        return 'Bearer realm="api"'
