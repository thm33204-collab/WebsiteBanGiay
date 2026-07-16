"""Product serializers — listing, detail, variant."""
from rest_framework import serializers
from .models import Product, ProductImage, ProductVariant, ProductSpecification, ProductAttribute, AttributeValue
from apps.catalog.serializers import CategoryMiniSerializer, BrandMiniSerializer


class ProductImageSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = ProductImage
        fields = ['id', 'image_url', 'alt_text', 'order', 'is_primary']

    def get_image_url(self, obj):
        if obj.image:
            request = self.context.get('request')
            return request.build_absolute_uri(obj.image.url) if request else obj.image.url
        return None


class AttributeValueSerializer(serializers.ModelSerializer):
    attribute_name = serializers.CharField(source='attribute.name', read_only=True)

    class Meta:
        model = AttributeValue
        fields = ['id', 'attribute_name', 'value', 'slug', 'color_hex']


class ProductVariantSerializer(serializers.ModelSerializer):
    effective_price = serializers.DecimalField(max_digits=12, decimal_places=0, read_only=True)
    stock_quantity = serializers.IntegerField(read_only=True)
    is_in_stock = serializers.BooleanField(read_only=True)
    attributes = AttributeValueSerializer(many=True, read_only=True)

    class Meta:
        model = ProductVariant
        fields = [
            'id', 'sku', 'size', 'color', 'color_hex', 'color_image',
            'price_override', 'effective_price', 'stock_quantity',
            'is_in_stock', 'is_active', 'attributes'
        ]


class ProductSpecificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductSpecification
        fields = ['name', 'value', 'order']


class ProductListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for product listings/cards."""
    primary_image_url = serializers.SerializerMethodField()
    effective_price = serializers.DecimalField(max_digits=12, decimal_places=0, read_only=True)
    discount_percentage = serializers.IntegerField(read_only=True)
    average_rating = serializers.FloatField(read_only=True)
    review_count = serializers.IntegerField(read_only=True)
    is_in_stock = serializers.BooleanField(read_only=True)
    brand_name = serializers.CharField(source='brand.name', read_only=True)
    brand_slug = serializers.CharField(source='brand.slug', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    category_slug = serializers.CharField(source='category.slug', read_only=True)
    available_sizes = serializers.SerializerMethodField()
    available_colors = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'sku_prefix', 'primary_image_url',
            'brand_name', 'brand_slug', 'category_name', 'category_slug',
            'base_price', 'sale_price', 'effective_price', 'discount_percentage',
            'gender', 'sport_type', 'product_type',
            'is_featured', 'is_new_arrival', 'is_best_seller', 'is_on_sale',
            'average_rating', 'review_count', 'is_in_stock',
            'available_sizes', 'available_colors',
        ]

    def get_primary_image_url(self, obj):
        img = obj.primary_image
        if img and img.image:
            request = self.context.get('request')
            return request.build_absolute_uri(img.image.url) if request else img.image.url
        return None

    def get_available_sizes(self, obj):
        return list(obj.variants.filter(is_active=True).exclude(size='').values_list('size', flat=True).distinct())

    def get_available_colors(self, obj):
        return list(
            obj.variants.filter(is_active=True).exclude(color='').values('color', 'color_hex').distinct()
        )


class ProductDetailSerializer(serializers.ModelSerializer):
    """Full product detail serializer for PDP."""
    images = ProductImageSerializer(many=True, read_only=True)
    variants = ProductVariantSerializer(many=True, read_only=True)
    specifications = ProductSpecificationSerializer(many=True, read_only=True)
    category = CategoryMiniSerializer(read_only=True)
    brand = BrandMiniSerializer(read_only=True)
    effective_price = serializers.DecimalField(max_digits=12, decimal_places=0, read_only=True)
    discount_percentage = serializers.IntegerField(read_only=True)
    average_rating = serializers.FloatField(read_only=True)
    review_count = serializers.IntegerField(read_only=True)
    is_in_stock = serializers.BooleanField(read_only=True)
    features_list = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'sku_prefix', 'description', 'short_description',
            'features', 'features_list', 'category', 'brand',
            'gender', 'sport_type', 'product_type', 'material',
            'base_price', 'sale_price', 'effective_price', 'discount_percentage',
            'weight', 'shipping_info',
            'is_active', 'is_featured', 'is_new_arrival', 'is_best_seller', 'is_on_sale',
            'average_rating', 'review_count', 'is_in_stock',
            'meta_title', 'meta_description', 'view_count',
            'images', 'variants', 'specifications',
            'created_at', 'updated_at',
        ]

    def get_features_list(self, obj):
        if obj.features:
            return [f.strip() for f in obj.features.split('\n') if f.strip()]
        return []


class ProductAdminSerializer(serializers.ModelSerializer):
    """Serializer for admin product create/update."""
    class Meta:
        model = Product
        fields = '__all__'
