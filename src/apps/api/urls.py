from django.urls import path, include

urlpatterns = [
    path(r'', include('apps.api.v1.urls')),
    path('v1/', include('apps.api.v1.urls')),
]
