from django.urls import path
from .views import DummyView

urlpatterns = [
    path('register/', DummyView.as_view(), name='auth-register'),
    #path('login/', DummyView.as_view(), name='auth-login'),
    #path('logout/', DummyView.as_view(), name='auth-logout'),
    #path('refresh/', DummyView.as_view(), name='auth-refresh'),

]