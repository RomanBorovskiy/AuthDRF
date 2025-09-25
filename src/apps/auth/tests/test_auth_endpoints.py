from unittest.mock import patch

import jwt
from rest_framework import status
from rest_framework.test import APITestCase
from django.urls import reverse
from apps.auth.models import Session, User
from apps.auth.services.auth_service import AuthService


class AuthEndpointsTestCase(APITestCase):
    def setUp(self):
        """Настройка тестовых данных"""
        self.user_data = {
            "username": "testuser",
            "email": "test@example.com",
            "password": "securepassword123"
        }

        self.user = AuthService.register_user(**self.user_data)

        self.login_data = {
            "email": "test@example.com",
            "password": "securepassword123"
        }

        # URL endpoints
        self.register_url = reverse("auth-register")
        self.login_url = reverse("auth-login")
        self.logout_url = reverse("auth-logout")
        self.refresh_url = reverse("auth-refresh")

        # TESTS FOR REGISTRATION

    def test_user_registration_success(self):
        """Тест успешной регистрации пользователя"""
        new_user_data = {
            "username": "testuser2",
            "email": "test2@example.com",
            "password": "securepassword123"
        }
        response = self.client.post(self.register_url, new_user_data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn("user", response.data)
        self.assertIn("id", response.data['user'])
        self.assertIn("username", response.data['user'])
        self.assertTrue(User.objects.filter(email="test2@example.com").exists())

    def test_user_registration_duplicate_email(self):
        """Тест регистрации с существующим email"""

        response = self.client.post(self.register_url, self.user_data)
        self.assertTrue(User.objects.filter(email="test@example.com").exists())
        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)

    def test_user_registration_invalid_data(self):
        """Тест регистрации с невалидными данными"""
        invalid_data = {
            "username": "1111",
            "email": "invalid-email",
            "password": "123",
        }

        response = self.client.post(self.register_url, invalid_data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_success(self):
        """Тест успешного входа"""
        response = self.client.post(self.login_url, self.login_data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.assertIn("user", response.data)
        self.assertIn("tokens", response.data)

        self.assertEqual(response.data["user"],
                         {"id": self.user.id,
                          "username": self.user.username,
                          "email": self.user.email})

        self.assertIn("access", response.data["tokens"])
        self.assertIn("refresh", response.data["tokens"])

    def test_login_invalid_credentials(self):
        """Тест входа с неверными учетными данными"""
        invalid_data = {
            "email": "test@example.com",
            "password": "wrongpassword"
        }

        response = self.client.post(self.login_url, invalid_data)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertIn("error", response.data)

    def test_login_nonexistent_user(self):
        """Тест входа несуществующего пользователя"""
        nonexistent_data = {
            "email": "nonexistent@example.com",
            "password": "password123"
        }

        response = self.client.post(self.login_url, nonexistent_data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_token_refresh_success(self):
        """Тест успешного обновления токенов"""
        # Сначала логинимся чтобы получить refresh token
        login_response = self.client.post(self.login_url, self.login_data)
        refresh_token = login_response.data["tokens"]["refresh"]

        refresh_data = {"refresh_token": refresh_token}
        response = self.client.post(self.refresh_url, refresh_data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("tokens", response.data)
        self.assertIn("access", response.data["tokens"])
        self.assertIn("refresh", response.data["tokens"])

    def test_token_refresh_invalid_token(self):
        """Тест обновления с невалидным refresh token"""
        refresh_data = {"refresh_token": "invalid.refresh.token"}
        response = self.client.post(self.refresh_url, refresh_data)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertIn("error", response.data)

    def test_token_refresh_expired_token(self):
        """Тест обновления с просроченным refresh token"""
        with patch('apps.auth.jwt_service.jwt.decode') as mock_decode:
            mock_decode.side_effect = jwt.ExpiredSignatureError()

            refresh_data = {"refresh_token": "expired.token"}
            response = self.client.post(self.refresh_url, refresh_data)

            self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_token_refresh_missing_token(self):
        """Тест обновления без передачи refresh token"""
        response = self.client.post(self.refresh_url, {})

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("error", response.data)

        # TESTS FOR LOGOUT

    def test_logout_success(self):
        """Тест успешного выхода"""
        # Логинимся и получаем токены
        login_response = self.client.post(self.login_url, self.login_data)
        refresh_token = login_response.data["tokens"]["refresh"]
        # Выходим
        logout_data = {"refresh_token": refresh_token}
        response = self.client.post(self.logout_url, logout_data)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)


    def test_logout_invalid_token(self):
        """Тест выхода с невалидным токеном"""
        logout_data = {"refresh_token": "invalid.token"}
        response = self.client.post(self.logout_url, logout_data)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_logout_missing_token(self):
        """Тест выхода без токена"""
        response = self.client.post(self.logout_url, {})

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_logout_invalidates_session(self):
        """Тест что выход инвалидирует сессию"""
        # Логинимся
        login_response = self.client.post(self.login_url, self.login_data)

        # Проверяем что сессия активна
        session = Session.objects.filter(user=self.user).first()
        self.assertTrue(session)

        # Выходим
        logout_data = {"refresh_token": login_response.data["tokens"]["refresh"]}
        self.client.post(self.logout_url, logout_data)

        # Проверяем что сессия инвалидирована
        session = Session.objects.filter(user=self.user).first()
        self.assertFalse(session)
