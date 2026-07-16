from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import RecentlyViewed
from apps.products.serializers import ProductListSerializer


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def recently_viewed_view(request):
    """Get the authenticated user's recently viewed products."""
    items = (
        RecentlyViewed.objects.filter(user=request.user)
        .select_related('product__brand', 'product__category')
        .prefetch_related('product__images')
        .order_by('-created_at')[:20]
    )
    products = [item.product for item in items]
    serializer = ProductListSerializer(products, many=True, context={'request': request})
    return Response(serializer.data)
