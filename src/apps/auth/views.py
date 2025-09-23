from rest_framework import status
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.response import Response
from rest_framework.views import APIView

from .jwt_service import JWTService
from .serializers import UserLoginSerializer, UserRegisterSerializer, RefreshSerializer, LogoutSerializer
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
                {"error": "Неверные данные", "details": serializer.errors}, status=status.HTTP_400_BAD_REQUEST
            )

        try:
            # Аутентификация пользователя
            user, session, access, refresh = AuthService.do_login(
                email=serializer.validated_data["email"],
                password=serializer.validated_data["password"],
                session_info={"ip": request.META.get("REMOTE_ADDR")},
            )

        except AuthenticationFailed as e:
            return Response({"error": "Неверные данные", "details": str(e)}, status=status.HTTP_401_UNAUTHORIZED)

        result = {
            "user": {"id": user.id, "username": user.username, "email": user.email},
            "tokens": {"access": access, "refresh": refresh},
        }

        return Response(result, status=status.HTTP_200_OK)


class UserRegisterView(APIView):
    def post(self, request):
        serializer = UserRegisterSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {"error": "Неверные данные", "details": serializer.errors}, status=status.HTTP_400_BAD_REQUEST
            )

        try:
            user = AuthService.register_user(
                username=serializer.validated_data["username"],
                email=serializer.validated_data["email"],
                password=serializer.validated_data["password"],
            )

        except AuthenticationFailed as e:
            return Response({"error": "Неверные данные", "details": str(e)}, status=status.HTTP_409_CONFLICT)

        return Response(
            {"user": {"id": user.id, "username": user.username, "email": user.email}}, status=status.HTTP_201_CREATED
        )


class LogoutView(APIView):
    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {"error": "Неверные данные", "details": serializer.errors}, status=status.HTTP_400_BAD_REQUEST
            )

        refresh_token = serializer.validated_data["refresh_token"]

        try:
            token = JWTService.extract_payload(refresh_token)
            user_id, session_id = token["user_id"], token["jti"]
            AuthService.do_logout(user_id, session_id)

        except (ValueError, AuthenticationFailed) as e:
            return Response({"error": "Неверные данные", "details": str(e)}, status=status.HTTP_401_UNAUTHORIZED)

        return Response(status=status.HTTP_204_NO_CONTENT)


class RefreshView(APIView):
    def post(self, request):
        serializer = RefreshSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {"error": "Неверные данные", "details": serializer.errors}, status=status.HTTP_400_BAD_REQUEST
            )

        refresh_token = serializer.validated_data["refresh_token"]

        try:
            old_token = JWTService.extract_payload(refresh_token)
            access, refresh = AuthService.do_refresh_session(old_token)

        except (ValueError, AuthenticationFailed) as e:
            return Response({"error": "Неверные данные", "details": str(e)}, status=status.HTTP_401_UNAUTHORIZED)

        result = {"tokens": {"access": access, "refresh": refresh}}
        return Response(result, status=status.HTTP_200_OK)
