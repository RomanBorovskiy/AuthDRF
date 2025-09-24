from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.auth.models import User
from apps.auth.serializers import UserSerializer


class UserViewSet(viewsets.ModelViewSet):
    """
    ViewSet для работы с пользователями.
    Обеспечивает стандартные действия: list, create, retrieve, update, partial_update, destroy.
    """
    queryset = User.objects.all()
    serializer_class = UserSerializer
    # permission_classes = [permissions.IsAuthenticated]  # Раскомментируйте для ограничения доступа

    # Кастомный эндпоинт: auth/users/me/
    @action(detail=False, methods=['get', 'put', 'patch'])
    def me(self, request):
        """
        Возвращает или обновляет данные текущего аутентифицированного пользователя.
        """
        if request.method == 'GET':
            serializer = self.get_serializer(request.user)
            return Response(serializer.data)
        elif request.method in ['PUT', 'PATCH']:
            serializer = self.get_serializer(request.user, data=request.data, partial=request.method == 'PATCH')
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(serializer.data)

    # Кастомный эндпоинт: auth/users/<id>/roles/
    @action(detail=True, methods=['get', 'post', 'delete'])
    def roles(self, request, pk=None):
        """
        Управление ролями для конкретного пользователя.
        Вам нужно реализовать свою логику работы с ролями.
        """
        user = self.get_object()  # Получаем пользователя по ID из URL
        if request.method == 'GET':
            # Логика для получения списка ролей пользователя
            roles = []  # Заглушка. Замените на вашу логику.
            return Response(roles)
        elif request.method == 'POST':
            # Логика для назначения новой роли
            # request.data должен содержать информацию о роли
            return Response(status=status.HTTP_201_CREATED)
        elif request.method == 'DELETE':
            # Логика для удаления роли
            return Response(status=status.HTTP_204_NO_CONTENT)

    # Кастомный эндпоинт: auth/users/<id>/sessions/
    @action(detail=True, methods=['get', 'delete'])
    def sessions(self, request, pk=None):
        """
        Просмотр и управление сеансами пользователя.
        """
        user = self.get_object()
        if request.method == 'GET':
            # Логика для получения активных сеансов пользователя
            sessions = []  # Заглушка.
            return Response(sessions)
        elif request.method == 'DELETE':
            # Логика для завершения всех сеансов пользователя или конкретного сеанса
            return Response(status=status.HTTP_204_NO_CONTENT)