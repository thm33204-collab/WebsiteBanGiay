"""Checkout views: preview and order creation."""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response

from apps.cart.services import get_or_create_cart
from apps.shipping.models import ShippingMethod
from apps.orders.serializers import OrderSerializer
from .serializers import CheckoutPreviewSerializer, CreateOrderSerializer
from .services import calculate_order_totals, create_order_from_cart


@api_view(['POST'])
@permission_classes([AllowAny])
def checkout_preview_view(request):
    """Calculate order totals without placing the order."""
    serializer = CheckoutPreviewSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    cart = get_or_create_cart(request)
    if not cart.items.exists():
        return Response({'error': {'message': 'Giỏ hàng trống.'}}, status=status.HTTP_400_BAD_REQUEST)

    shipping_method = None
    if serializer.validated_data.get('shipping_method_id'):
        try:
            shipping_method = ShippingMethod.objects.get(pk=serializer.validated_data['shipping_method_id'])
        except ShippingMethod.DoesNotExist:
            pass

    user = request.user if request.user.is_authenticated else None
    totals = calculate_order_totals(
        cart,
        shipping_method,
        serializer.validated_data.get('coupon_code'),
        user
    )
    return Response({
        'subtotal': str(totals['subtotal']),
        'discount_amount': str(totals['discount_amount']),
        'shipping_fee': str(totals['shipping_fee']),
        'tax_amount': str(totals['tax_amount']),
        'total': str(totals['total']),
        'free_shipping': totals['free_shipping'],
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_order_view(request):
    """Place an order from the authenticated user's cart."""
    serializer = CreateOrderSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    cart = get_or_create_cart(request)
    if not cart.items.exists():
        return Response({'error': {'message': 'Giỏ hàng trống.'}}, status=status.HTTP_400_BAD_REQUEST)

    try:
        order = create_order_from_cart(
            cart=cart,
            shipping_address_data=serializer.validated_data['shipping_address'],
            shipping_method_id=serializer.validated_data.get('shipping_method_id'),
            coupon_code=serializer.validated_data.get('coupon_code', ''),
            note=serializer.validated_data.get('note', ''),
            user=request.user,
        )
    except ValueError as e:
        return Response({'error': {'message': str(e)}}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({'error': {'message': f'Có lỗi khi tạo đơn hàng: {str(e)}'}}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    # Send order confirmation email
    try:
        from apps.notifications.tasks import send_order_confirmation
        send_order_confirmation.delay(str(order.id))
    except Exception:
        pass

    return Response(OrderSerializer(order, context={'request': request}).data, status=status.HTTP_201_CREATED)
