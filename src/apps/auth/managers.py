from django.db import models
import bcrypt


class UserManager(models.Manager):

    def create_user(self, login, email, password, **extra_fields):
        """Создание пользователя с хэшированием пароля"""
        if not email:
            raise ValueError('User must have an email address')

        # Хэширование пароля
        password_hash = self.hash_password(password)

        user = self.model(
            login=login,
            email=self.normalize_email(email),
            password_hash=password_hash,
            **extra_fields
        )

        user.save(using=self._db)
        return user

    @staticmethod
    def hash_password(password: str) -> str:
        """Хэширование пароля с помощью bcrypt"""
        salt = bcrypt.gensalt()
        password_bytes = password.encode('utf-8')
        hash_bytes = bcrypt.hashpw(password_bytes, salt)
        return hash_bytes.decode('utf-8')

    @staticmethod
    def verify_password(password: str, password_hash: str) -> bool:
        """Проверка пароля"""
        password_bytes = password.encode('utf-8')
        hash_bytes = password_hash.encode('utf-8')
        return bcrypt.checkpw(password_bytes, hash_bytes)