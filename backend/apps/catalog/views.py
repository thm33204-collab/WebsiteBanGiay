"""Catalog views — categories, brands, collections, tags."""
from rest_framework import generics, filters
from rest_framework.permissions import AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from .models import Category, Brand, Collection, Tag
from .serializers import CategorySerializer, BrandSerializer, CollectionSerializer, TagSerializer


class CategoryListView(generics.ListAPIView):
    """List all active root categories with nested children."""
    serializer_class = CategorySerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return Category.objects.filter(is_active=True, parent=None).prefetch_related('children')


class CategoryDetailView(generics.RetrieveAPIView):
    """Retrieve a category by slug."""
    serializer_class = CategorySerializer
    permission_classes = [AllowAny]
    lookup_field = 'slug'

    def get_queryset(self):
        return Category.objects.filter(is_active=True)


class BrandListView(generics.ListAPIView):
    """List all active brands with search and ordering."""
    serializer_class = BrandSerializer
    permission_classes = [AllowAny]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'created_at']
    ordering = ['name']

    def get_queryset(self):
        qs = Brand.objects.filter(is_active=True)
        if self.request.query_params.get('featured'):
            qs = qs.filter(is_featured=True)
        return qs


class BrandDetailView(generics.RetrieveAPIView):
    serializer_class = BrandSerializer
    permission_classes = [AllowAny]
    lookup_field = 'slug'

    def get_queryset(self):
        return Brand.objects.filter(is_active=True)


class CollectionListView(generics.ListAPIView):
    serializer_class = CollectionSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        qs = Collection.objects.filter(is_active=True)
        if self.request.query_params.get('featured'):
            qs = qs.filter(is_featured=True)
        return qs


class CollectionDetailView(generics.RetrieveAPIView):
    serializer_class = CollectionSerializer
    permission_classes = [AllowAny]
    lookup_field = 'slug'

    def get_queryset(self):
        return Collection.objects.filter(is_active=True)


class TagListView(generics.ListAPIView):
    serializer_class = TagSerializer
    permission_classes = [AllowAny]
    queryset = Tag.objects.all()
