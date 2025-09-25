from rest_framework import viewsets
from rest_framework.exceptions import ValidationError

from apps.auth import permissions
from apps.auth.models import Role
from apps.auth.serializers import RolesSerializer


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
