from rest_framework import serializers

from apps.orders.models import Orders


class OrdersSerializer(serializers.ModelSerializer):
    owner = serializers.HiddenField(default=serializers.CurrentUserDefault())

    class Meta:
        model = Orders
        fields = ["id", "data", "owner", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]
