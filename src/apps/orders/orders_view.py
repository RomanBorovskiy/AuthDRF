from rest_framework import viewsets

from apps.auth import permissions
from apps.orders.models import Orders
from apps.orders.serializers import OrdersSerializer


class OrderViewSet(viewsets.ModelViewSet):
    queryset = Orders.objects.all()
    permission_classes = [permissions.is_allow(resource="orders", ownership_field_name="owner")]
    serializer_class = OrdersSerializer

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


