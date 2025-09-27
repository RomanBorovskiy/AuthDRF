from rest_framework import status
from rest_framework.test import APITestCase
from django.core.management import call_command
from django.conf import settings

from apps.auth.models import User
from apps.orders.models import Orders


class OrdersTestCase(APITestCase):
    @classmethod
    def setUpTestData(cls):
        """Загрузка фикстур перед всеми тестами класса"""
        fixture = settings.BASE_DIR / 'fixtures/dump.json'
        call_command('loaddata', fixture)

    def setUp(self):
        """Подготовка данных перед каждым тестом"""
        # Тестовые пользователи для аутентификации
        self.user_root = {'email': 'root@mail.ru', 'password': 'toor'}  # Суперпользователь
        self.user_admin = {'email': 'admin@mail.ru', 'password': 'admin'}  # Администратор
        self.user_user = {'email': 'user@mail.ru', 'password': 'user'}  # Обычный пользователь

    def do_login(self, user_data: dict):
        """Вспомогательный метод для аутентификации пользователя"""
        response = self.client.post('/api/auth/login/', user_data, format='json')
        access_token = response.data['tokens']['access']
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + access_token)

    # 📋 ТЕСТЫ ПОЛУЧЕНИЯ СПИСКА ЗАКАЗОВ (LIST)

    def test_orders_list_root(self):
        """Суперпользователь может получить список всех заказов"""
        self.do_login(self.user_root)
        response = self.client.get('/api/orders/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 10)  # Проверяем что возвращаются все 10 заказов

    def test_orders_list_admin(self):
        """Администратор может получить список всех заказов"""
        self.do_login(self.user_admin)
        response = self.client.get('/api/orders/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 10)  # Проверяем что возвращаются все 10 заказов

    def test_orders_list_user(self):
        """Обычный пользователь НЕ может получить список заказов (только свои)"""
        self.do_login(self.user_user)
        response = self.client.get('/api/orders/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)  # Должна быть ошибка доступа

    # 👀 ТЕСТЫ ПРОСМОТРА ДЕТАЛЕЙ ЗАКАЗА (RETRIEVE)

    def test_orders_detail_root(self):
        """Суперпользователь может просмотреть любой заказ"""
        self.do_login(self.user_root)
        response = self.client.get('/api/orders/1/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['id'], 1)  # Проверяем что возвращается правильный заказ

    def test_orders_detail_admin(self):
        """Администратор может просмотреть любой заказ"""
        self.do_login(self.user_admin)
        response = self.client.get('/api/orders/1/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['id'], 1)  # Проверяем что возвращается правильный заказ

    def test_orders_detail_user(self):
        """Обычный пользователь НЕ может просматривать чужие заказы"""
        self.do_login(self.user_user)
        response = self.client.get('/api/orders/1/')  # Заказ №1 принадлежит не user
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)  # Должна быть ошибка доступа

    def test_orders_detail_user_own(self):
        """Обычный пользователь может просматривать свои заказы"""
        self.do_login(self.user_user)
        response = self.client.get('/api/orders/7/')  # Заказ №7 принадлежит user
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['id'], 7)
        self.assertEqual(response.data['data'], "user_order_3")  # Проверяем содержимое заказа

    def test_orders_detail_root_not_own(self):
        """Суперпользователь может просматривать любые заказы, даже не свои"""
        self.do_login(self.user_root)
        response = self.client.get('/api/orders/7/')  # Заказ №7 принадлежит user, не root
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['id'], 7)

    # ✏️ ТЕСТЫ ОБНОВЛЕНИЯ ЗАКАЗОВ (UPDATE)

    def test_orders_put_root(self):
        """Суперпользователь может изменять любой заказ"""
        self.do_login(self.user_root)
        response = self.client.put('/api/orders/1/', {'data': 'new_data'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['data'], 'new_data')
        # Проверяем что изменения сохранились в базе
        self.assertEqual(response.data['data'], Orders.objects.get(id=1).data)

    def test_orders_put_root_not_own(self):
        """Суперпользователь может изменять чужие заказы"""
        self.do_login(self.user_root)
        response = self.client.put('/api/orders/7/', {'data': 'new_data'}, format='json')  # Чужой заказ
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['data'], 'new_data')
        # Проверяем что изменения сохранились в базе
        self.assertEqual(response.data['data'], Orders.objects.get(id=7).data)

    def test_orders_put_admin(self):
        """Администратор может изменять любой заказ"""
        self.do_login(self.user_admin)
        response = self.client.put('/api/orders/1/', {'data': 'new_data_admin'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['data'], 'new_data_admin')
        # Проверяем что изменения сохранились в базе
        self.assertEqual(response.data['data'], Orders.objects.get(id=1).data)

    def test_orders_put_user(self):
        """Обычный пользователь НЕ может изменять чужие заказы"""
        self.do_login(self.user_user)
        response = self.client.put('/api/orders/1/', {'data': 'new_data_user'}, format='json')  # Чужой заказ
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)  # Должна быть ошибка доступа

    def test_orders_put_user_own(self):
        """Обычный пользователь может изменять свои заказы"""
        self.do_login(self.user_user)
        response = self.client.put('/api/orders/5/', {'data': 'new_data_user'}, format='json')  # Свой заказ
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['data'], 'new_data_user')
        # Проверяем что изменения сохранились в базе
        self.assertEqual(response.data['data'], Orders.objects.get(id=5).data)

    # 🗑️ ТЕСТЫ УДАЛЕНИЯ ЗАКАЗОВ (DELETE)

    def test_orders_delete_root(self):
        """Суперпользователь может удалить любой заказ"""
        self.do_login(self.user_root)
        response = self.client.delete('/api/orders/1/', format='json')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)  # Успешное удаление

    def test_orders_delete_admin_not_own(self):
        """Администратор НЕ может удалять чужие заказы"""
        self.do_login(self.user_admin)
        response = self.client.delete('/api/orders/1/', format='json')  # Чужой заказ
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)  # Должна быть ошибка доступа

    def test_orders_delete_user_not_own(self):
        """Обычный пользователь НЕ может удалять чужие заказы"""
        self.do_login(self.user_user)
        response = self.client.delete('/api/orders/1/', format='json')  # Чужой заказ
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)  # Должна быть ошибка доступа

    def test_orders_delete_user_own(self):
        """Обычный пользователь может удалять свои заказы"""
        self.do_login(self.user_user)

        # Первое удаление - должно быть успешным
        response = self.client.delete('/api/orders/5/', format='json')  # Свой заказ
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

        # Попытка удалить уже удаленный заказ - должна вернуть 404
        response = self.client.delete('/api/orders/5/', format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    # ➕ ТЕСТЫ СОЗДАНИЯ ЗАКАЗОВ (CREATE)

    def test_orders_create_root(self):
        """Суперпользователь может создавать заказы"""
        self.do_login(self.user_root)
        response = self.client.post('/api/orders/', {'data': 'new_data_root'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['data'], 'new_data_root')

        # Проверяем что заказ создался с правильными данными
        order_id = response.data['id']
        order_owner_id = response.data['owner']
        user = User.objects.get(email=self.user_root['email'])

        self.assertEqual(Orders.objects.get(id=order_id).data, 'new_data_root')
        self.assertEqual(user, Orders.objects.get(id=order_id).owner)  # Проверяем владельца
        self.assertEqual(order_owner_id, str(user.id))  # Проверяем ID владельца в ответе

    def test_orders_create_user(self):
        """Обычный пользователь может создавать заказы"""
        self.do_login(self.user_user)
        response = self.client.post('/api/orders/', {'data': 'new_data_root'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['data'], 'new_data_root')

        # Проверяем что заказ создался с правильными данными
        order_id = response.data['id']
        order_owner_id = response.data['owner']
        user = User.objects.get(email=self.user_user['email'])

        self.assertEqual(Orders.objects.get(id=order_id).data, 'new_data_root')
        self.assertEqual(user, Orders.objects.get(id=order_id).owner)  # Проверяем владельца
        self.assertEqual(order_owner_id, str(user.id))  # Проверяем ID владельца в ответе

    def test_nobody_cant_read_orders(self):
        """Не авторизованный пользователь не может просматривать заказы"""
        response = self.client.get('/api/orders/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
