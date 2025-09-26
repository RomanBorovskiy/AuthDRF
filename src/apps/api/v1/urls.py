from django.urls import path, include


urlpatterns = [
    path("auth/", include("apps.auth.urls")),
    path("orders/", include("apps.orders.urls")),
]
