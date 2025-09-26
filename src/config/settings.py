import datetime

import environ
from pathlib import Path

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent.parent


# Инициализируем environ
env = environ.Env()
# Читаем .env файл
environ.Env.read_env(env_file=BASE_DIR / ".env")

# Используем переменные
SECRET_KEY = env("SECRET_KEY")
DEBUG = env("DEBUG", default=False)  # Прямое преобразование к bool
ALLOWED_HOSTS = env.list("ALLOWED_HOSTS")
ACCESS_TOKEN_LIFETIME = datetime.timedelta(minutes=env("ACCESS_TOKEN_LIFETIME", default=15))
REFRESH_TOKEN_LIFETIME = datetime.timedelta(minutes=env("REFRESH_TOKEN_LIFETIME", default=7 * 24 * 60))

# Application definition

INSTALLED_APPS = [
    "django.contrib.staticfiles",
    "rest_framework",
    "apps.auth",
    "apps.orders",
]

MIDDLEWARE = []

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
            ],
        },
    },
]


WSGI_APPLICATION = "config.wsgi.application"


# Database
# https://docs.djangoproject.com/en/5.2/ref/settings/#databases

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}


# Password validation
# https://docs.djangoproject.com/en/5.2/ref/settings/#auth-password-validators

# Internationalization
# https://docs.djangoproject.com/en/5.2/topics/i18n/

LANGUAGE_CODE = "en-us"

TIME_ZONE = "UTC"

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/5.2/howto/static-files/

STATIC_URL = "static/"

# Default primary key field type
# https://docs.djangoproject.com/en/5.2/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "apps.auth.services.authentication.JwtAuthentication",
    ],
    # какой класс использовать для неаутентифицированных пользователей
    "UNAUTHENTICATED_USER": None,  # Важно: это предотвратит попытки DRF использовать Django User
    "UNAUTHENTICATED_TOKEN": None,  # И для token
}
