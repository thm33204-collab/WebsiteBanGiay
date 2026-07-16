"""Product views — listing, detail, search, featured, related."""
# Removed postgres search imports
from django.db.models import Avg, Count, Q
from rest_framework import generics, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend

from .models import Product, ProductVariant
from .serializers import ProductListSerializer, ProductDetailSerializer
from .filters import ProductFilter
from apps.core.pagination import StandardResultsPagination


class ProductListView(generics.ListAPIView):
    """
    Product listing with full filtering, search, and ordering.
    Supports: category, brand, gender, sport_type, price range, size, color, in_stock, is_on_sale
    """
    serializer_class = ProductListSerializer
    permission_classes = [AllowAny]
    pagination_class = StandardResultsPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = ProductFilter
    search_fields = ['name', 'description', 'sku_prefix', 'brand__name']
    ordering_fields = ['base_price', 'created_at', 'view_count', 'name']
    ordering = ['-created_at']

    def get_queryset(self):
        return (
            Product.objects
            .filter(is_active=True)
            .select_related('brand', 'category')
            .prefetch_related('images', 'variants__stock_set')
            .annotate(
                avg_rating=Avg('reviews__rating', filter=Q(reviews__is_approved=True)),
                num_reviews=Count('reviews', filter=Q(reviews__is_approved=True)),
            )
        )


class ProductDetailView(generics.RetrieveAPIView):
    """Product detail by slug. Increments view_count."""
    serializer_class = ProductDetailSerializer
    permission_classes = [AllowAny]
    lookup_field = 'slug'

    def get_queryset(self):
        return (
            Product.objects
            .filter(is_active=True)
            .select_related('brand', 'category')
            .prefetch_related(
                'images', 'variants', 'variants__stock_set',
                'specifications', 'tags', 'collections'
            )
        )

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        # Increment view count (fire-and-forget)
        Product.objects.filter(pk=instance.pk).update(view_count=instance.view_count + 1)
        # Track recently viewed
        if request.user.is_authenticated:
            from apps.analytics.services import track_recently_viewed
            track_recently_viewed(request.user, instance)
        serializer = self.get_serializer(instance)
        return Response(serializer.data)


@api_view(['GET'])
@permission_classes([AllowAny])
def featured_products_view(request):
    """Return featured products for homepage."""
    products = (
        Product.objects
        .filter(is_active=True, is_featured=True)
        .select_related('brand', 'category')
        .prefetch_related('images')[:12]
    )
    serializer = ProductListSerializer(products, many=True, context={'request': request})
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([AllowAny])
def new_arrivals_view(request):
    """Return newest products."""
    products = (
        Product.objects
        .filter(is_active=True, is_new_arrival=True)
        .select_related('brand', 'category')
        .prefetch_related('images')
        .order_by('-created_at')[:12]
    )
    serializer = ProductListSerializer(products, many=True, context={'request': request})
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([AllowAny])
def best_sellers_view(request):
    """Return best-selling products."""
    products = (
        Product.objects
        .filter(is_active=True, is_best_seller=True)
        .select_related('brand', 'category')
        .prefetch_related('images')[:12]
    )
    serializer = ProductListSerializer(products, many=True, context={'request': request})
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([AllowAny])
def sale_products_view(request):
    """Return products on sale."""
    products = (
        Product.objects
        .filter(is_active=True, is_on_sale=True)
        .select_related('brand', 'category')
        .prefetch_related('images')[:12]
    )
    serializer = ProductListSerializer(products, many=True, context={'request': request})
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([AllowAny])
def related_products_view(request, pk):
    """Return products related to given product (same category + brand)."""
    try:
        product = Product.objects.get(pk=pk, is_active=True)
    except Product.DoesNotExist:
        return Response([])
    related = (
        Product.objects
        .filter(is_active=True)
        .filter(Q(category=product.category) | Q(brand=product.brand))
        .exclude(pk=product.pk)
        .select_related('brand', 'category')
        .prefetch_related('images')[:8]
    )
    serializer = ProductListSerializer(related, many=True, context={'request': request})
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([AllowAny])
def search_products_view(request):
    """Full-text search across product name, description, brand."""
    query = request.query_params.get('q', '').strip()
    if not query:
        return Response({'count': 0, 'results': []})

    products = (
        Product.objects
        .filter(is_active=True)
        .select_related('brand', 'category')
        .prefetch_related('images')
        .filter(Q(name__icontains=query) | Q(description__icontains=query) | Q(brand__name__icontains=query))
        .order_by('-created_at')[:40]
    )
    serializer = ProductListSerializer(products, many=True, context={'request': request})
    return Response({'count': len(serializer.data), 'results': serializer.data})
