from rest_framework import serializers
from .models import Cart, CartItem
from apps.products.serializers import ProductVariantSerializer, ProductListSerializer


class CartItemSerializer(serializers.ModelSerializer):
    variant_detail = serializers.SerializerMethodField()
    product_name = serializers.CharField(source='variant.product.name', read_only=True)
    product_slug = serializers.CharField(source='variant.product.slug', read_only=True)
    sku = serializers.CharField(source='variant.sku', read_only=True)
    size = serializers.CharField(source='variant.size', read_only=True)
    color = serializers.CharField(source='variant.color', read_only=True)
    primary_image_url = serializers.SerializerMethodField()
    line_total = serializers.DecimalField(max_digits=12, decimal_places=0, read_only=True)
    stock_available = serializers.SerializerMethodField()

    class Meta:
        model = CartItem
        fields = [
            'id', 'variant', 'variant_detail', 'product_name', 'product_slug',
            'sku', 'size', 'color', 'primary_image_url',
            'quantity', 'unit_price', 'line_total', 'stock_available'
        ]
        read_only_fields = ['unit_price', 'line_total']

    def get_variant_detail(self, obj):
        return {
            'id': str(obj.variant.id),
            'sku': obj.variant.sku,
            'size': obj.variant.size,
            'color': obj.variant.color,
            'color_hex': obj.variant.color_hex,
        }

    def get_primary_image_url(self, obj):
        img = obj.variant.product.primary_image
        if img and img.image:
            request = self.context.get('request')
            return request.build_absolute_uri(img.image.url) if request else img.image.url
        return None

    def get_stock_available(self, obj):
        from apps.inventory.services import get_available_stock
        return get_available_stock(obj.variant)


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    subtotal = serializers.DecimalField(max_digits=12, decimal_places=0, read_only=True)
    total_items = serializers.IntegerField(read_only=True)

    class Meta:
        model = Cart
        fields = ['id', 'items', 'subtotal', 'total_items', 'created_at', 'updated_at']


class AddToCartSerializer(serializers.Serializer):
    variant_id = serializers.UUIDField()
    quantity = serializers.IntegerField(min_value=1, max_value=50)


class UpdateCartItemSerializer(serializers.Serializer):
    quantity = serializers.IntegerField(min_value=0, max_value=50)


class ApplyCouponSerializer(serializers.Serializer):
    coupon_code = serializers.CharField(max_length=50)
