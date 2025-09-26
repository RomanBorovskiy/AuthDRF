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
    allowed_roles: list[str] = []

    def has_permission(self, request, view):
        if not request.user:
            return False
        if request.user.is_superuser:
            return True
        user_roles = request.user.roles.values_list("name", flat=True)
        return any(role in self.allowed_roles for role in user_roles)


class IsAdminUser(HasRolePermission):
    """
    Разрешение для администраторов
    """
    allowed_roles = ["admin"]


class ResourcePermission(permissions.BasePermission):
    """
    Универсальный permission класс, которому передается объект при инициализации
    на входе:

    - resource_name - имя ресурса, доступ к которому проверяется
    - actions - строка со списком действий, которые должны быть разрешены - (любое из них, через запятую)
    - ownership_field - имя поля в модели, которое содержит владельца объекта, если None - не проверяется
    """
    resource_name = ""
    actions = []
    ownership_field = "owner"

    def has_permission(self, request, view):
        if not request.user:
            return False
        print('has_permission', request, view.action)
        # Если action не передан, пытаемся определить из view.action
        actions = self.actions or self._get_action_from_view(view)

        for action in actions:
            if request.user.is_allow(self.resource_name, action):
                return True

        return False

    def has_object_permission(self, request, view, obj):
        # Сначала проверяем владение объектом

        is_owner = self._check_ownership(request, obj)
        if is_owner:
            return True

        actions = self.actions or self._get_action_from_view(view)

        for action in actions:
            if action.endswith("_own"):
                continue

            if request.user.is_allow(self.resource_name, action):
                return True

        return False

    @staticmethod
    def _get_action_from_view(view):
        """
        Автоматически определяет действие на основе view.action
        """
        action_map = {
            "list": "read",
            "retrieve": "read,read_own",
            "create": "create",
            "update": "update,update_own",
            "partial_update": "update,update_own",
            "destroy": "delete,delete_own",
        }

        action = action_map.get(view.action, view.action)

        if isinstance(action, str):
            return action.split(",")

        return []

    def _check_ownership(self, request, obj):
        if not self.ownership_field:
            return True
        return getattr(obj, self.ownership_field, None) == request.user


def is_allow(resource, actions_list=None, ownership_field_name=""):
    if not actions_list:
        actions_list = []

    class AllowPermission(ResourcePermission):
        resource_name = resource
        actions = actions_list
        ownership_field = ownership_field_name

    return AllowPermission
