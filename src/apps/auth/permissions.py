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


class ResourcePermission(permissions.BasePermission):
    """
    Универсальный permission класс, которому передается объект при инициализации
    на входе:

    - resource_name - имя ресурса, доступ к которому проверяется
    - actions - список действий, которые должны быть разрешены - (любое из них, через запятую)
    - ownership_field - имя поля в модели, которое содержит владельца объекта, если None - не проверяется
    """

    def __init__(self, resource_name, actions=None, ownership_field='owner'):
        self.resource_name = resource_name
        self.actions = actions
        self.ownership_field = ownership_field

    def has_permission(self, request, view):
        if not request.user:
            return False

        # Если action не передан, пытаемся определить из view.action
        actions = self.actions or self._get_action_from_view(view)
        user_actions = request.user.get_permissions(self.resource_name)
        roles = request.user.roles.values_list('name', flat=True)
        for action in actions.split(','):
            if request.user.is_allow(self.resource_name, action):
                return True

        return False

    def has_object_permission(self, request, view, obj):
        return True
        # Сначала проверяем владение объектом
        is_owner = self._check_ownership(request, obj)
        for action in self.actions.split(','):
            if request.user.is_allow(self.resource_name, action):
                if action.endswith('_own'):
                    if is_owner:
                        return True
                else:
                    return True

        return False

    @staticmethod
    def _get_action_from_view(view):
        """
        Автоматически определяет действие на основе view.action
        """
        action_map = {
            'list': 'read',
            'retrieve': 'read, read_own',
            'create': 'create',
            'update': 'update, update_own',
            'partial_update': 'update, update_own',
            'destroy': 'delete, delete_own'
        }
        return action_map.get(view.action, view.action)

    def _check_ownership(self, request, obj):
        if not self.ownership_field:
            return True
        return getattr(obj, self.ownership_field, None) == request.user


def is_allow(resource_name, action='', ownership_field=''):
    """
    Замыкание для создания разрешения на основе параметров
    :param resource_name:
    :param action:
    :param ownership_field:
    :return:
    """
    def inner():
        return ResourcePermission(resource_name, action, ownership_field)

    return inner
