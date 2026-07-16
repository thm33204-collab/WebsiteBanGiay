"""Wishlist views."""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

from apps.products.models import Product
from apps.products.serializers import ProductListSerializer
from .models import WishlistItem


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def wishlist_view(request):
    """Get user's wishlist."""
    items = (
        WishlistItem.objects
        .filter(user=request.user)
        .select_related('product__brand', 'product__category')
        .prefetch_related('product__images')
        .order_by('-created_at')
    )
    products = [item.product for item in items]
    serializer = ProductListSerializer(products, many=True, context={'request': request})
    return Response({'count': len(products), 'results': serializer.data})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def toggle_wishlist_view(request, product_id):
    """Toggle a product in the wishlist (add if not present, remove if present)."""
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    item, created = WishlistItem.objects.get_or_create(user=request.user, product=product)
    if not created:
        item.delete()
        return Response({'in_wishlist': False, 'message': 'Đã xóa khỏi danh sách yêu thích.'})
    return Response({'in_wishlist': True, 'message': 'Đã thêm vào danh sách yêu thích.'}, status=status.HTTP_201_CREATED)
