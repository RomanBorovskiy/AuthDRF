from rest_framework import permissions


class IsAuthenticated(permissions.BasePermission):
    """
    Разрешение на основе аутентификации пользователя
    """

    def has_permission(self, request, view):
        return request.user and request.user.is_active


class HasRolePermission(permissions.BasePermission):
    """
    Разрешение на основе ролей пользователя
    """

    def __init__(self, allowed_roles):
        self.allowed_roles = allowed_roles

    def has_permission(self, request, view):
        if not request.user:
            return False

        user_roles = request.user.roles.values_list('name', flat=True)
        return any(role in self.allowed_roles for role in user_roles)


class IsAdminUser(HasRolePermission):
    """
    Разрешение для администраторов
    """

    def __init__(self):
        super().__init__(allowed_roles=['admin'])
