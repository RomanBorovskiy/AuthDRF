from rest_framework import status
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.response import Response
from rest_framework.views import APIView

from .jwt_service import JWTService
from .serializers import UserLoginSerializer, UserRegisterSerializer
from .auth_service import AuthService


class DummyView(APIView):
    def get(self, request):
        return Response(status=200)

    def post(self, request):
        return Response(status=200)


class LoginView(APIView):
    def post(self, request):
        # Валидация входных данных
        serializer = UserLoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {"error": "Неверные данные", "details": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            # Аутентификация пользователя
            user = AuthService.authenticate_user(
                email=serializer.validated_data['email'],
                password=serializer.validated_data['password'])

        except AuthenticationFailed as e:
            return Response(
                {"error": "Неверные данные", "details": str(e)},
                status=status.HTTP_401_UNAUTHORIZED
            )

        tokens = JWTService.create_tokens_for_user(user)

        result = {
            "user": {
                "id": user.id,
                "username": user.username,
                "email": user.email
            },
            "tokens": tokens
        }

        return Response(result, status=status.HTTP_200_OK)


class UserRegisterView(APIView):
    def post(self, request):
        serializer = UserRegisterSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {"error": "Неверные данные", "details": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            user = AuthService.create_user(
                username=serializer.validated_data['username'],
                email=serializer.validated_data['email'],
                password=serializer.validated_data['password']
            )

        except AuthenticationFailed as e:
            return Response(
                {"error": "Неверные данные", "details": str(e)},
                status=status.HTTP_409_CONFLICT
            )

        return Response(
            {
                "user": {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email
                }
            },
            status=status.HTTP_201_CREATED
        )


class LogoutView(APIView):
    def post(self, request):
        return Response(status=status.HTTP_200_OK)


class RefreshView(APIView):
    def post(self, request):
        return Response(status=status.HTTP_200_OK)
