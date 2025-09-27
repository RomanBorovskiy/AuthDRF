# test_users_endpoints.py
from unittest.mock import patch, Mock
from rest_framework import status
from rest_framework.test import APITestCase
from django.urls import reverse

import apps.auth.services.authentication
from apps.auth.models import User, Role, Session
from apps.auth.services.auth_service import AuthService


class UserEndpointsTestCase(APITestCase):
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

        # Создаем обычного пользователя
        self.user_data = {
            "username": "testuser",
            "email": "test@example.com",
            "password": "securepassword123"
        }
        self.user = AuthService.register_user(**self.user_data)

        # Создаем тестовую роль
        self.role = Role.objects.create(name="TestRole")

        # URL endpoints
        self.users_list_url = reverse("user-list")
        self.users_detail_url = reverse("user-detail", kwargs={"pk": self.user.id})
        self.user_me_url = reverse("user-detail", kwargs={"pk": "me"})
        self.user_roles_url = reverse("user-roles", kwargs={"pk": self.user.id})
        self.user_remove_role_url = reverse("user-remove-role", kwargs={"pk": self.user.id, "role_id": self.role.id})
        self.user_sessions_url = reverse("user-sessions", kwargs={"pk": self.user.id})

        # Аутентифицируем администратора по умолчанию
        # URL endpoints
        self.users_list_url = reverse("user-list")
        self.users_detail_url = reverse("user-detail", kwargs={"pk": self.user.id})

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

    # TESTS FOR USER LIST ENDPOINT

    # def set_user_none(self):
    #    patch('apps.auth.service.authentication.JWTAuthentication.authenticate', return_value=(None, None))

    def test_get_users_list_as_admin(self):
        """Тест получения списка пользователей администратором"""
        response = self.client.get(self.users_list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)  # admin + user

    def test_get_users_list_as_unauthorized(self):
        """Тест получения списка пользователей неавторизованным пользователем"""
        self.set_unauthorized()
        response = self.client.get(self.users_list_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_get_users_list_as_regular_user(self):
        """Тест получения списка пользователей обычным пользователем (должен быть запрещен)"""
        self.client.force_authenticate(user=self.user)
        response = self.client.get(self.users_list_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    # TESTS FOR USER CREATE ENDPOINT
    def test_create_user_as_admin(self):
        """Тест создания пользователя администратором"""
        new_user_data = {
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "newpassword123"
        }
        response = self.client.post(self.users_list_url, new_user_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(email="newuser@example.com").exists())

    def test_create_user_duplicate_email(self):
        """Тест создания пользователя с существующим email"""
        response = self.client.post(self.users_list_url, self.user_data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("email", response.data)

    def test_create_user_invalid_data(self):
        """Тест создания пользователя с невалидными данными"""
        invalid_data = {
            "username": "",
            "email": "invalid-email",
            "password": "123"
        }
        response = self.client.post(self.users_list_url, invalid_data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    # TESTS FOR USER DETAIL ENDPOINT
    def test_get_user_detail_as_admin(self):
        """Тест получения информации о пользователе администратором"""
        response = self.client.get(self.users_detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], str(self.user.id))
        self.assertEqual(response.data["email"], self.user.email)

    def test_get_user_detail_as_unauthorized(self):
        """Тест получения информации о пользователе неавторизованным пользователем"""
        self.set_unauthorized()
        response = self.client.get(self.users_detail_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_get_user_detail_as_regular_user(self):
        """Тест получения информации о пользователе обычным пользователем (должен быть запрещен)"""
        self.set_current_user(self.user)
        response = self.client.get(self.users_detail_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_get_user_me_endpoint(self):
        """Тест получения информации о текущем пользователе через /me/"""
        response = self.client.get(self.user_me_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], str(self.admin.id))
        self.assertEqual(response.data["email"], self.admin.email)

    def test_update_user_detail_as_admin(self):
        """Тест обновления информации о пользователе администратором"""
        update_data = {
            "username": "updatedusername",
            "email": "updated@example.com"
        }
        response = self.client.patch(self.users_detail_url, update_data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertEqual(self.user.username, "updatedusername")
        self.assertEqual(self.user.email, "updated@example.com")

    def test_update_user_password_as_admin(self):
        """Тест обновления пароля пользователя администратором"""
        update_data = {
            "password": "newsecurepassword123"
        }
        response = self.client.patch(self.users_detail_url, update_data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("newsecurepassword123"))

    def test_delete_user_as_admin(self):
        """Тест удаления пользователя администратором"""
        response = self.client.delete(self.users_detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(User.objects.get(id=self.user.id).is_active)

    # TESTS FOR USER ROLES ENDPOINT
    def test_get_user_roles_as_admin(self):
        """Тест получения ролей пользователя администратором"""
        # Назначаем роль пользователю
        self.user.roles.add(self.role)

        response = self.client.get(self.user_roles_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["name"], "TestRole")

    def test_add_role_to_user_as_admin(self):
        """Тест назначения роли пользователю администратором"""
        role_data = {"role_id": self.role.id}
        response = self.client.post(self.user_roles_url, role_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(self.user.roles.filter(id=self.role.id).exists())

    def test_add_nonexistent_role_to_user(self):
        """Тест назначения несуществующей роли пользователю"""
        role_data = {"role_id": 999}  # Несуществующий ID
        response = self.client.post(self.user_roles_url, role_data)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_remove_role_from_user_as_admin(self):
        """Тест удаления роли у пользователя администратором"""
        # Сначала назначаем роль
        self.user.roles.add(self.role)

        response = self.client.delete(self.user_remove_role_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(self.user.roles.filter(id=self.role.id).exists())

    def test_remove_nonexistent_role_from_user(self):
        """Тест удаления несуществующей роли у пользователя"""
        nonexistent_role_url = reverse("user-remove-role", kwargs={"pk": self.user.id, "role_id": 999})
        response = self.client.delete(nonexistent_role_url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    # TESTS FOR USER SESSIONS ENDPOINT
    def test_get_user_sessions(self):
        """Тест получения сессий пользователя"""
        # Создаем сессию для пользователя
        session = Session.objects.create(user=self.user, info="Test session")

        response = self.client.get(self.user_sessions_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], str(session.id))
