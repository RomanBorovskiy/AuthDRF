from rest_framework import serializers

from apps.orders.models import Orders


class OrdersSerializer(serializers.ModelSerializer):
    owner = serializers.UUIDField(required=False, source="owner.id", read_only=True)

    class Meta:
        model = Orders
        fields = ["id", "data", "owner", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]
