from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from apps.auth import permissions
from apps.auth.models import Role
from apps.auth.serializers import RolesSerializer, RolePermissionSerializer


class RoleViewSet(viewsets.ModelViewSet):
    """
    ModelViewSet для работы с ролями.
    Поддерживает: GET /roles/, POST /roles/, PATCH /roles/{id}/, DELETE /roles/{id}/
    """
    queryset = Role.objects.all().order_by('name')
    permission_classes = [permissions.IsAdminUser]  # Только для администраторов
    serializer_class = RolesSerializer

    def perform_update(self, serializer):
        if serializer.validated_data.get('is_system'):
            raise ValidationError(
                {"error": "Системные роли нельзя редактировать"},
                code='system_role_protected'
            )
        super().perform_update(serializer)

    def perform_destroy(self, instance):
        if instance.is_system:
            raise ValidationError(
                {"error": "Системные роли нельзя удалить"},
                code='system_role_protected'
            )
        instance.delete()

    @action(detail=True, methods=['get', 'post', 'delete'],)
    def permissions(self, request, pk=None):
        """
        Управление ролями для конкретного пользователя.
        """
        role = self.get_object()
        if request.method == 'GET':
            serializer = RolePermissionSerializer(role)
            return Response(serializer.data)

        serializer = RolePermissionSerializer(
            data=request.data,
            context={'role': role}
        )

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        if request.method == 'POST':
            result = serializer.create(serializer.validated_data)
            return Response({"status": "Разрешения добавлены", "result": result})

        elif request.method == 'DELETE':
            result = serializer.delete(serializer.validated_data)
            return Response({"status": "Разрешения удалены", "result": result})
