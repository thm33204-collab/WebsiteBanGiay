from rest_framework import serializers
from .models import ShippingMethod


class ShippingMethodSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShippingMethod
        fields = [
            'id', 'name', 'description', 'carrier', 'price',
            'free_threshold', 'estimated_days_min', 'estimated_days_max', 'is_active'
        ]
