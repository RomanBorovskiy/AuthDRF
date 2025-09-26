from rest_framework.routers import DefaultRouter

from apps.orders.orders_view import OrderViewSet

router = DefaultRouter()
router.register("", OrderViewSet, basename="order")

urlpatterns = router.urls
