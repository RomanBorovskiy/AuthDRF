from rest_framework import viewsets

from apps.auth import permissions
from apps.orders.models import Orders
from apps.orders.serializers import OrdersSerializer


class OrderViewSet(viewsets.ModelViewSet):
    queryset = Orders.objects.all()
    permission_classes = [permissions.is_allow(resource_name='orders',
                                               ownership_field='owner')]
    serializer_class = OrdersSerializer

    def list(self, request, *args, **kwargs):
        print('its list', self.queryset.values())
        return super().list(request, *args, **kwargs)
