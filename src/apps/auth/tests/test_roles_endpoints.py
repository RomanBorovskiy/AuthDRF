# test_roles_endpoints.py
from unittest.mock import patch

from rest_framework import status
from rest_framework.test import APITestCase
from django.urls import reverse
from apps.auth.models import Role, Permission, User
from apps.auth.services.auth_service import AuthService


class RoleEndpointsTestCase(APITestCase):
    def setUp(self):
        """Настройка тестовых данных"""
        # Создаем администратора
        self.admin_data = {
            "username": "admin",
            "email": "admin@example.com",
            "password": "adminpassword123"
        }
        self.admin = AuthService.register_user(**self.admin_data)
        self.admin.is_superuser = True
        self.admin.save()

        # Создаем системную роль
        self.system_role = Role.objects.create(name="SystemRole", is_system=True)

        # Создаем обычную роль
        self.regular_role = Role.objects.create(name="RegularRole")

        # Создаем несколько разрешений для тестирования
        self.permission1 = Permission.objects.create(
            role=self.regular_role,
            resource="users",
            action="read"
        )
        self.permission2 = Permission.objects.create(
            role=self.regular_role,
            resource="users",
            action="write"
        )

        # URL endpoints
        self.roles_list_url = reverse("role-list")
        self.role_detail_url = reverse("role-detail", kwargs={"pk": self.regular_role.id})
        self.system_role_detail_url = reverse("role-detail", kwargs={"pk": self.system_role.id})
        self.role_permissions_url = reverse("role-permissions", kwargs={"pk": self.regular_role.id})

        # Аутентифицируем администратора по умолчанию
        # Патчим аутентификацию
        self.auth_patcher = patch('apps.auth.services.authentication.JwtAuthentication.authenticate')
        self.mock_auth = self.auth_patcher.start()

        # По умолчанию - администратор
        self.set_current_user(self.admin)

        self.addCleanup(self.auth_patcher.stop)

    def set_current_user(self, user, payload=None):
        """Установка текущего пользователя для аутентификации"""
        self.mock_auth.return_value = (user, payload or {"type": "access"})

    def set_unauthorized(self):
        """Установка неавторизованного пользователя"""
        self.mock_auth.return_value = None

    # TESTS FOR ROLE LIST ENDPOINT
    def test_get_roles_list_as_admin(self):
        """Тест получения списка ролей администратором"""
        response = self.client.get(self.roles_list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)  # system_role + regular_role

    def test_get_roles_list_as_unauthorized(self):
        """Тест получения списка ролей неавторизованным пользователем"""
        self.set_unauthorized()
        response = self.client.get(self.roles_list_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_get_roles_list_as_regular_user(self):
        """Тест получения списка ролей обычным пользователем (должен быть запрещен)"""
        user_data = {
            "username": "regularuser",
            "email": "regular@example.com",
            "password": "password123"
        }
        user = AuthService.register_user(**user_data)
        self.set_current_user(user)

        response = self.client.get(self.roles_list_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    # TESTS FOR ROLE CREATE ENDPOINT
    def test_create_role_as_admin(self):
        """Тест создания роли администратором"""
        new_role_data = {
            "name": "NewTestRole",
            "is_system": False
        }
        response = self.client.post(self.roles_list_url, new_role_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Role.objects.filter(name="NewTestRole").exists())

    def test_create_role_duplicate_name(self):
        """Тест создания роли с существующим именем"""
        duplicate_data = {
            "name": "RegularRole",  # Уже существует
            "is_system": False
        }
        response = self.client.post(self.roles_list_url, duplicate_data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("name", response.data)

    def test_create_role_invalid_data(self):
        """Тест создания роли с невалидными данными"""
        invalid_data = {
            "name": "A",  # Слишком короткое имя
            "is_system": "invalid"  # Не булево значение
        }
        response = self.client.post(self.roles_list_url, invalid_data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    # TESTS FOR ROLE DETAIL ENDPOINT
    def test_get_role_detail_as_admin(self):
        """Тест получения информации о роли администратором"""
        response = self.client.get(self.role_detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], self.regular_role.id)
        self.assertEqual(response.data["name"], "RegularRole")

    def test_update_regular_role_as_admin(self):
        """Тест обновления обычной роли администратором"""
        update_data = {
            "name": "UpdatedRegularRole"
        }
        response = self.client.patch(self.role_detail_url, update_data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.regular_role.refresh_from_db()
        self.assertEqual(self.regular_role.name, "UpdatedRegularRole")

    def test_update_system_role_as_admin(self):
        """Тест обновления системной роли (должен быть запрещен)"""
        update_data = {
            "name": "UpdatedSystemRole"
        }
        response = self.client.patch(self.system_role_detail_url, update_data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("error", response.data)

    def test_delete_regular_role_as_admin(self):
        """Тест удаления обычной роли администратором"""
        response = self.client.delete(self.role_detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Role.objects.filter(id=self.regular_role.id).exists())

    def test_delete_system_role_as_admin(self):
        """Тест удаления системной роли (должен быть запрещен)"""
        response = self.client.delete(self.system_role_detail_url)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("error", response.data)

    # TESTS FOR ROLE PERMISSIONS ENDPOINT
    def test_get_role_permissions(self):
        """Тест получения разрешений роли"""
        response = self.client.get(self.role_permissions_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("users", response.data)
        self.assertEqual(response.data["users"], ["read", "write"])

    def test_add_permissions_to_role(self):
        """Тест добавления разрешений к роли"""
        new_permissions = {
            "posts": ["read", "write", "delete"],
            "comments": ["read"]
        }
        response = self.client.post(self.role_permissions_url, new_permissions)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("posts", response.data['result'])
        self.assertIn("comments", response.data['result'])

        # Проверяем, что разрешения создались в базе
        self.assertEqual(Permission.objects.filter(role=self.regular_role, resource="posts").count(), 3)
        self.assertEqual(Permission.objects.filter(role=self.regular_role, resource="comments").count(), 1)

    def test_delete_permissions_from_role(self):
        """Тест удаления разрешений из роли"""
        # Сначала добавляем разрешения для удаления
        permissions_to_delete = {
            "users": ["write"]
        }
        response = self.client.delete(self.role_permissions_url, permissions_to_delete)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Проверяем, что разрешение удалилось
        self.assertFalse(Permission.objects.filter(
            role=self.regular_role,
            resource="users",
            action="write"
        ).exists())
        # Но другое разрешение осталось
        self.assertTrue(Permission.objects.filter(
            role=self.regular_role,
            resource="users",
            action="read"
        ).exists())

    def test_permissions_endpoint_invalid_data(self):
        """Тест работы с разрешениями с невалидными данными"""
        invalid_data = "invalid_data_format"
        response = self.client.post(self.role_permissions_url, invalid_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
