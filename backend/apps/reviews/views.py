"""Reviews views."""
from rest_framework import generics, status, filters
from rest_framework.permissions import IsAuthenticatedOrReadOnly, IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from apps.core.pagination import StandardResultsPagination
from apps.products.models import Product
from apps.orders.models import Order
from .models import Review
from .serializers import ReviewSerializer, CreateReviewSerializer


class ProductReviewListView(generics.ListAPIView):
    """List approved reviews for a product with rating stats."""
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    pagination_class = StandardResultsPagination
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['rating', 'created_at', 'helpful_votes']
    ordering = ['-created_at']

    def get_queryset(self):
        product = get_object_or_404(Product, pk=self.kwargs['product_id'], is_active=True)
        return Review.objects.filter(product=product, is_approved=True).select_related('user__profile').prefetch_related('images')

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            response = self.get_paginated_response(serializer.data)
        else:
            serializer = self.get_serializer(queryset, many=True)
            response = Response(serializer.data)

        # Add stats to response
        from django.db.models import Avg, Count
        stats = queryset.aggregate(avg_rating=Avg('rating'), total=Count('id'))
        rating_breakdown = {}
        for i in range(1, 6):
            rating_breakdown[str(i)] = queryset.filter(rating=i).count()

        response.data['stats'] = {
            'average_rating': round(stats['avg_rating'] or 0, 1),
            'total_reviews': stats['total'],
            'rating_breakdown': rating_breakdown,
        }
        return response


class CreateReviewView(generics.CreateAPIView):
    """Create a review for a product. Checks for verified purchase."""
    serializer_class = CreateReviewSerializer
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):
        product = get_object_or_404(Product, pk=self.kwargs['product_id'], is_active=True)

        if Review.objects.filter(product=product, user=request.user).exists():
            return Response(
                {'error': {'message': 'Bạn đã đánh giá sản phẩm này rồi.'}},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Check verified purchase
        verified = Order.objects.filter(
            user=request.user,
            items__variant__product=product,
            status__in=['delivered', 'completed']
        ).exists()

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        review = serializer.save(product=product, user=request.user, verified_purchase=verified)
        return Response(ReviewSerializer(review, context={'request': request}).data, status=status.HTTP_201_CREATED)


class UpdateDeleteReviewView(generics.RetrieveUpdateDestroyAPIView):
    """Update or delete user's own review."""
    serializer_class = CreateReviewSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Review.objects.filter(user=self.request.user)
