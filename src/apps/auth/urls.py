from django.urls import path
from .views import DummyView, LoginView, UserRegisterView

urlpatterns = [
    path('register/', UserRegisterView.as_view(), name='auth-register'),
    path('login/', LoginView.as_view(), name='auth-login'),
    #path('logout/', DummyView.as_view(), name='auth-logout'),
    #path('refresh/', DummyView.as_view(), name='auth-refresh'),

]