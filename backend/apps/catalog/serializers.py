"""Catalog serializers."""
from rest_framework import serializers
from .models import Category, Brand, Collection, Tag


class CategorySerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    children = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = [
            'id', 'name', 'slug', 'description', 'image_url',
            'icon', 'is_active', 'is_featured', 'gender',
            'meta_title', 'meta_description', 'children'
        ]

    def get_image_url(self, obj):
        if obj.image:
            request = self.context.get('request')
            return request.build_absolute_uri(obj.image.url) if request else obj.image.url
        return None

    def get_children(self, obj):
        children = obj.get_children().filter(is_active=True)
        return CategorySerializer(children, many=True, context=self.context).data


class CategoryMiniSerializer(serializers.ModelSerializer):
    """Lightweight category for product listings."""
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug']


class BrandSerializer(serializers.ModelSerializer):
    logo_url = serializers.SerializerMethodField()
    banner_url = serializers.SerializerMethodField()

    class Meta:
        model = Brand
        fields = [
            'id', 'name', 'slug', 'logo_url', 'banner_url',
            'description', 'website', 'country', 'is_active',
            'is_featured', 'meta_title', 'meta_description', 'created_at'
        ]

    def get_logo_url(self, obj):
        if obj.logo:
            request = self.context.get('request')
            return request.build_absolute_uri(obj.logo.url) if request else obj.logo.url
        return None

    def get_banner_url(self, obj):
        if obj.banner:
            request = self.context.get('request')
            return request.build_absolute_uri(obj.banner.url) if request else obj.banner.url
        return None


class BrandMiniSerializer(serializers.ModelSerializer):
    class Meta:
        model = Brand
        fields = ['id', 'name', 'slug']


class CollectionSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = Collection
        fields = [
            'id', 'name', 'slug', 'description', 'image_url',
            'is_active', 'is_featured', 'start_date', 'end_date',
            'meta_title', 'meta_description'
        ]

    def get_image_url(self, obj):
        if obj.image:
            request = self.context.get('request')
            return request.build_absolute_uri(obj.image.url) if request else obj.image.url
        return None


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ['id', 'name', 'slug']
