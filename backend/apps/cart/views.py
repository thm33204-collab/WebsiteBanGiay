"""Cart views."""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

from .models import CartItem
from .serializers import CartSerializer, AddToCartSerializer, UpdateCartItemSerializer, ApplyCouponSerializer
from . import services
from apps.products.models import ProductVariant


@api_view(['GET'])
@permission_classes([AllowAny])
def cart_view(request):
    """Get the current user's or guest cart."""
    cart = services.get_or_create_cart(request)
    serializer = CartSerializer(cart, context={'request': request})
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([AllowAny])
def add_to_cart_view(request):
    """Add a product variant to the cart."""
    serializer = AddToCartSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    variant = get_object_or_404(ProductVariant, pk=serializer.validated_data['variant_id'], is_active=True)
    cart = services.get_or_create_cart(request)

    try:
        item = services.add_to_cart(cart, variant, serializer.validated_data['quantity'])
    except Exception as e:
        return Response({'error': {'message': str(e)}}, status=status.HTTP_400_BAD_REQUEST)

    cart.refresh_from_db()
    return Response(CartSerializer(cart, context={'request': request}).data, status=status.HTTP_200_OK)


@api_view(['PATCH'])
@permission_classes([AllowAny])
def update_cart_item_view(request, item_id):
    """Update quantity of a cart item."""
    serializer = UpdateCartItemSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    cart = services.get_or_create_cart(request)
    item = get_object_or_404(CartItem, pk=item_id, cart=cart)

    try:
        services.update_cart_item(item, serializer.validated_data['quantity'])
    except Exception as e:
        return Response({'error': {'message': str(e)}}, status=status.HTTP_400_BAD_REQUEST)

    cart.refresh_from_db()
    return Response(CartSerializer(cart, context={'request': request}).data)


@api_view(['DELETE'])
@permission_classes([AllowAny])
def remove_cart_item_view(request, item_id):
    """Remove an item from the cart."""
    cart = services.get_or_create_cart(request)
    item = get_object_or_404(CartItem, pk=item_id, cart=cart)
    services.remove_cart_item(item)
    cart.refresh_from_db()
    return Response(CartSerializer(cart, context={'request': request}).data)


@api_view(['POST'])
@permission_classes([AllowAny])
def apply_coupon_view(request):
    """Validate a coupon code against the cart."""
    serializer = ApplyCouponSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    cart = services.get_or_create_cart(request)

    try:
        coupon_data = services.apply_coupon_to_cart(cart, serializer.validated_data['coupon_code'])
        return Response(coupon_data)
    except Exception as e:
        return Response({'error': {'message': str(e)}}, status=status.HTTP_400_BAD_REQUEST)
