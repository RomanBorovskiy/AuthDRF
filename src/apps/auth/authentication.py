from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

from .jwt_service import JWTService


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
            user = JWTService.get_user_from_token(token)
            return user, token

        except ValueError as e:
            raise AuthenticationFailed("Auth failed: " + str(e))

    def authenticate_header(self, request):
        """Возвращает строку для заголовка WWW-Authenticate."""
        return 'Bearer realm="api"'
