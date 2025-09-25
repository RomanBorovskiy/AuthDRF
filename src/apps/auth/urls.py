from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .user_view import UserViewSet
from .roles_view import RoleViewSet
from .views import LoginView, UserRegisterView, LogoutView, RefreshView

router = DefaultRouter()
router.register('users', UserViewSet, basename='user')
router.register('roles', RoleViewSet, basename='role')

urlpatterns = [
    path("register/", UserRegisterView.as_view(), name="auth-register"),
    path("login/", LoginView.as_view(), name="auth-login"),
    path("logout/", LogoutView.as_view(), name="auth-logout"),
    path("refresh/", RefreshView.as_view(), name="auth-refresh"),
    path("", include(router.urls)),
]
