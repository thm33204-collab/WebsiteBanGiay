from rest_framework import serializers


class ShippingAddressInputSerializer(serializers.Serializer):
    full_name = serializers.CharField(max_length=200)
    phone = serializers.CharField(max_length=20)
    address_line1 = serializers.CharField(max_length=255)
    address_line2 = serializers.CharField(max_length=255, required=False, allow_blank=True)
    ward = serializers.CharField(max_length=100, required=False, allow_blank=True)
    district = serializers.CharField(max_length=100)
    city = serializers.CharField(max_length=100)
    country = serializers.CharField(max_length=100, default='Việt Nam')


class CheckoutPreviewSerializer(serializers.Serializer):
    shipping_method_id = serializers.UUIDField(required=False, allow_null=True)
    coupon_code = serializers.CharField(max_length=50, required=False, allow_blank=True)


class CreateOrderSerializer(serializers.Serializer):
    shipping_address = ShippingAddressInputSerializer()
    shipping_method_id = serializers.UUIDField(required=False, allow_null=True)
    coupon_code = serializers.CharField(max_length=50, required=False, allow_blank=True)
    note = serializers.CharField(max_length=500, required=False, allow_blank=True)
    payment_method = serializers.ChoiceField(
        choices=['cod', 'bank_transfer', 'stripe'],
        default='cod'
    )
