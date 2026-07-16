"""
Admin API views: dashboard summary and resource management.
All endpoints require IsAdminUser permission.
"""
from decimal import Decimal
from django.db.models import Sum, Count, Avg, Q
from django.utils import timezone
from datetime import timedelta
from rest_framework import generics, status, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, JSONParser
from django_filters.rest_framework import DjangoFilterBackend

from apps.core.permissions import IsAdminUser
from apps.core.pagination import LargeResultsPagination
from apps.orders.models import Order, OrderItem
from apps.accounts.models import User
from apps.products.models import Product, ProductVariant
from apps.inventory.models import Stock
from apps.reviews.models import Review
from apps.products.serializers import ProductListSerializer, ProductAdminSerializer, ProductDetailSerializer
from apps.accounts.serializers import UserSerializer
from apps.orders.serializers import OrderSerializer, OrderListSerializer
from apps.catalog.models import Category, Brand, Collection
from apps.catalog.serializers import CategorySerializer, BrandSerializer, CollectionSerializer
from apps.coupons.models import Coupon
from apps.cms.models import Banner, StaticPage, NewsletterSubscriber
from apps.inventory.serializers import StockSerializer


# ── Dashboard ─────────────────────────────────────────────────────────────

@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_dashboard_view(request):
    """Summary statistics for admin dashboard."""
    today = timezone.now().date()
    month_start = today.replace(day=1)
    week_start = today - timedelta(days=7)

    orders_qs = Order.objects.all()

    total_revenue = orders_qs.filter(payment_status='paid').aggregate(total=Sum('total'))['total'] or 0
    monthly_revenue = orders_qs.filter(
        payment_status='paid', created_at__date__gte=month_start
    ).aggregate(total=Sum('total'))['total'] or 0
    weekly_orders = orders_qs.filter(created_at__date__gte=week_start).count()
    total_customers = User.objects.filter(is_staff=False).count()

    low_stock = Stock.objects.filter(quantity__lte=5, quantity__gt=0).select_related('variant__product').count()
    out_of_stock = Stock.objects.filter(quantity=0).count()

    # Status breakdown
    status_breakdown = list(
        orders_qs.values('status').annotate(count=Count('id')).order_by('status')
    )

    # Latest orders
    latest_orders = OrderSerializer(
        orders_qs.select_related('user').order_by('-created_at')[:10],
        many=True, context={'request': request}
    ).data

    # Top products by order count
    top_products = list(
        OrderItem.objects.values('product_name', 'product_slug')
        .annotate(total_sold=Sum('quantity'))
        .order_by('-total_sold')[:10]
    )

    # Revenue chart (last 30 days)
    revenue_chart = []
    for i in range(29, -1, -1):
        day = today - timedelta(days=i)
        day_revenue = orders_qs.filter(
            payment_status='paid', created_at__date=day
        ).aggregate(total=Sum('total'))['total'] or 0
        revenue_chart.append({'date': str(day), 'revenue': str(day_revenue)})

    return Response({
        'summary': {
            'total_revenue': str(total_revenue),
            'monthly_revenue': str(monthly_revenue),
            'weekly_orders': weekly_orders,
            'total_customers': total_customers,
            'low_stock_count': low_stock,
            'out_of_stock_count': out_of_stock,
        },
        'status_breakdown': status_breakdown,
        'latest_orders': latest_orders,
        'top_products': top_products,
        'revenue_chart': revenue_chart,
    })


# ── Products CRUD ─────────────────────────────────────────────────────────

class AdminProductListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAdminUser]
    pagination_class = LargeResultsPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'sku_prefix', 'brand__name']
    ordering_fields = ['name', 'base_price', 'created_at']
    ordering = ['-created_at']

    def get_queryset(self):
        return Product.objects.select_related('brand', 'category').prefetch_related('images')

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return ProductListSerializer
        return ProductAdminSerializer


class AdminProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAdminUser]
    queryset = Product.objects.all()
    serializer_class = ProductAdminSerializer


# ── Orders management ─────────────────────────────────────────────────────

class AdminOrderListView(generics.ListAPIView):
    permission_classes = [IsAdminUser]
    serializer_class = OrderListSerializer
    pagination_class = LargeResultsPagination
    filter_backends = [filters.SearchFilter, filters.OrderingFilter, DjangoFilterBackend]
    search_fields = ['order_number', 'user__email', 'shipping_full_name']
    ordering = ['-created_at']

    def get_queryset(self):
        qs = Order.objects.select_related('user').all()
        status_param = self.request.query_params.get('status')
        if status_param:
            qs = qs.filter(status=status_param)
        return qs


class AdminOrderDetailView(generics.RetrieveUpdateAPIView):
    permission_classes = [IsAdminUser]
    serializer_class = OrderSerializer
    queryset = Order.objects.prefetch_related('items').all()

    def partial_update(self, request, *args, **kwargs):
        kwargs['partial'] = True
        return self.update(request, *args, **kwargs)


# ── Categories CRUD ───────────────────────────────────────────────────────

class AdminCategoryListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAdminUser]
    serializer_class = CategorySerializer
    queryset = Category.objects.all()


class AdminCategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAdminUser]
    serializer_class = CategorySerializer
    queryset = Category.objects.all()


# ── Brands CRUD ───────────────────────────────────────────────────────────

class AdminBrandListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAdminUser]
    serializer_class = BrandSerializer
    queryset = Brand.objects.all()


class AdminBrandDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAdminUser]
    serializer_class = BrandSerializer
    queryset = Brand.objects.all()


# ── Users management ─────────────────────────────────────────────────────

class AdminUserListView(generics.ListAPIView):
    permission_classes = [IsAdminUser]
    serializer_class = UserSerializer
    pagination_class = LargeResultsPagination
    filter_backends = [filters.SearchFilter]
    search_fields = ['email', 'first_name', 'last_name']

    def get_queryset(self):
        return User.objects.filter(is_staff=False).order_by('-date_joined')


# ── Inventory management ─────────────────────────────────────────────────

class AdminInventoryListView(generics.ListAPIView):
    permission_classes = [IsAdminUser]
    serializer_class = StockSerializer
    pagination_class = LargeResultsPagination
    filter_backends = [filters.SearchFilter]
    search_fields = ['variant__sku', 'variant__product__name']

    def get_queryset(self):
        qs = Stock.objects.select_related('variant__product', 'warehouse').all()
        low_stock = self.request.query_params.get('low_stock')
        if low_stock:
            qs = qs.filter(quantity__lte=5)
        return qs


@api_view(['PATCH'])
@permission_classes([IsAdminUser])
def admin_update_stock_view(request, pk):
    """Update stock quantity for a variant."""
    try:
        stock = Stock.objects.get(pk=pk)
    except Stock.DoesNotExist:
        return Response({'error': {'message': 'Tồn kho không tồn tại.'}}, status=status.HTTP_404_NOT_FOUND)
    quantity = request.data.get('quantity')
    if quantity is None:
        return Response({'error': {'message': 'Quantity là bắt buộc.'}}, status=status.HTTP_400_BAD_REQUEST)
    from apps.inventory.services import add_stock
    delta = int(quantity) - stock.quantity
    if delta > 0:
        add_stock(stock.variant, delta, reason='adjustment', created_by=request.user)
    elif delta < 0:
        from apps.inventory.services import deduct_stock
        deduct_stock(stock.variant, abs(delta), reason='adjustment', created_by=request.user)
    return Response(StockSerializer(stock).data)


# ── Reviews moderation ──────────────────────────────────────────────────

class AdminReviewListView(generics.ListAPIView):
    permission_classes = [IsAdminUser]
    pagination_class = LargeResultsPagination
    filter_backends = [filters.SearchFilter]
    search_fields = ['product__name', 'user__email', 'body']

    def get_queryset(self):
        from apps.reviews.models import Review
        from apps.reviews.serializers import ReviewSerializer
        return Review.objects.select_related('product', 'user').order_by('-created_at')

    def get_serializer_class(self):
        from apps.reviews.serializers import ReviewSerializer
        return ReviewSerializer


@api_view(['PATCH'])
@permission_classes([IsAdminUser])
def admin_moderate_review_view(request, pk):
    """Approve or hide a review."""
    from apps.reviews.models import Review
    from apps.reviews.serializers import ReviewSerializer
    try:
        review = Review.objects.get(pk=pk)
    except Review.DoesNotExist:
        return Response({'error': {'message': 'Review not found.'}}, status=status.HTTP_404_NOT_FOUND)
    is_approved = request.data.get('is_approved')
    if is_approved is not None:
        review.is_approved = bool(is_approved)
        review.save(update_fields=['is_approved'])
    return Response(ReviewSerializer(review, context={'request': request}).data)
