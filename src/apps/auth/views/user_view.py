from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.auth.services.auth_service import AuthService
from apps.auth.models import User, Role
from apps.auth.serializers import UserSerializer, SessionSerializer, RolesSerializer
from apps.auth.permissions import IsAuthenticated, IsAdminUser


class UserViewSet(viewsets.ModelViewSet):
    """
    ViewSet для работы с пользователями.
    Обеспечивает стандартные действия: list, create, retrieve, update, partial_update, destroy.
    """

    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def perform_destroy(self, instance):
        AuthService.delete_user(instance.id)

    def get_object(self):
        """
        Умное получение объекта:
        - /users/me/ → текущий пользователь
        - /users/{pk}/ → пользователь по ID
        """
        lookup_url_kwarg = self.lookup_url_kwarg or self.lookup_field
        pk = self.kwargs.get(lookup_url_kwarg)

        if pk == "me":
            # Для эндпоинта /users/me/ возвращаем текущего пользователя
            return self.request.user

        # Стандартная логика для /users/{pk}/
        return super().get_object()

    def get_permissions(self):
        """
        Динамическое назначение прав в зависимости от эндпоинта
        """
        lookup_url_kwarg = self.lookup_url_kwarg or self.lookup_field
        pk = self.kwargs.get(lookup_url_kwarg)

        if pk == "me":
            # Для /users/me/ - достаточно быть аутентифицированным
            permission_classes = [IsAuthenticated]
        else:
            # Для /users/{pk}/ - нужно быть администратором
            permission_classes = [IsAdminUser]

        return [permission() for permission in permission_classes]

    # Кастомный эндпоинт: auth/users/<id>/roles/
    @action(detail=True, methods=["get", "post"], permission_classes=[IsAdminUser])
    def roles(self, request, pk=None):
        """
        Управление ролями для конкретного пользователя.
        """
        user = self.get_object()  # Получаем пользователя по ID из URL
        if request.method == "GET":
            # Логика для получения списка ролей пользователя
            roles = user.roles
            serializer = RolesSerializer(roles, many=True)
            return Response(serializer.data)
        elif request.method == "POST":
            # Логика для назначения новой роли
            if "role_id" not in request.data:
                return Response(status=status.HTTP_400_BAD_REQUEST)
            try:
                role = Role.objects.get(id=request.data["role_id"])
            except Role.DoesNotExist:
                return Response({"error": "Роль не найдена"}, status=status.HTTP_404_NOT_FOUND)

            user.roles.add(role)
            serializer = RolesSerializer(user.roles, many=True)
            return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["delete"], url_path="roles/(?P<role_id>[^/.]+)", permission_classes=[IsAdminUser])
    def remove_role(self, request, pk=None, role_id=None):
        """DELETE /users/{user_id}/roles/{role_id}/"""
        user = self.get_object()

        # Проверяем, есть ли такая роль у пользователя  `
        if not user.roles.filter(id=role_id).exists():
            return Response({"error": "У пользователя нет такой роли"}, status=status.HTTP_404_NOT_FOUND)

        user.roles.remove(role_id)
        return Response({"detail": f"Роль id:{role_id} удалена у пользователя"}, status=status.HTTP_200_OK)

    # Кастомный эндпоинт: auth/users/<id>/sessions/
    @action(detail=True, methods=["get"])
    def sessions(self, request, pk=None):
        """
        Просмотр и управление сеансами пользователя.
        """
        user = self.get_object()  # Получаем пользователя по ID из URL
        # Логика для получения активных сеансов пользователя
        sessions = user.sessions
        serializer = SessionSerializer(sessions, many=True)
        return Response(serializer.data)
