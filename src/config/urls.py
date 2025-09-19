from django.urls import path, include

# urls для API
api_urlpatterns = [
    path('auth/', include('apps.auth.urls')),
]

urlpatterns = [
    path('api/v1/', include(api_urlpatterns)),
]
