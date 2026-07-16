"""Orders views: list, detail, cancel, reorder, track."""
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

from .models import Order
from .serializers import OrderSerializer, OrderListSerializer
from apps.core.pagination import StandardResultsPagination


class OrderListView(generics.ListAPIView):
    """List authenticated user's orders."""
    serializer_class = OrderListSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsPagination

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).order_by('-created_at')


class OrderDetailView(generics.RetrieveAPIView):
    """Order detail."""
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related('items')


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def cancel_order_view(request, pk):
    """Cancel order if in a cancellable status."""
    order = get_object_or_404(Order, pk=pk, user=request.user)
    if not order.can_cancel:
        return Response(
            {'error': {'message': f'Không thể hủy đơn hàng ở trạng thái "{order.get_status_display()}"'}},
            status=status.HTTP_400_BAD_REQUEST
        )
    order.status = Order.STATUS_CANCELLED
    order.save(update_fields=['status'])
    # Restore stock
    for item in order.items.select_related('variant'):
        if item.variant:
            try:
                from apps.inventory.services import add_stock
                add_stock(item.variant, item.quantity, reason='return', reference=order.order_number)
            except Exception:
                pass
    return Response(OrderSerializer(order, context={'request': request}).data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def reorder_view(request, pk):
    """Add all items from a previous order back to cart."""
    order = get_object_or_404(Order, pk=pk, user=request.user)
    from apps.cart.services import get_or_create_cart, add_to_cart
    cart = get_or_create_cart(request)

    added = []
    failed = []
    for item in order.items.select_related('variant'):
        if item.variant:
            try:
                add_to_cart(cart, item.variant, item.quantity)
                added.append(item.product_name)
            except Exception as e:
                failed.append({'product': item.product_name, 'reason': str(e)})

    return Response({
        'message': f'Đã thêm {len(added)} sản phẩm vào giỏ hàng.',
        'added': added,
        'failed': failed,
    })


@api_view(['GET'])
@permission_classes([AllowAny])
def track_order_view(request):
    """Track order by order number (public endpoint)."""
    order_number = request.query_params.get('order_number', '').strip()
    if not order_number:
        return Response({'error': {'message': 'Nhập mã đơn hàng.'}}, status=status.HTTP_400_BAD_REQUEST)

    try:
        order = Order.objects.get(order_number=order_number)
    except Order.DoesNotExist:
        return Response({'error': {'message': 'Không tìm thấy đơn hàng.'}}, status=status.HTTP_404_NOT_FOUND)

    return Response({
        'order_number': order.order_number,
        'status': order.status,
        'status_display': order.get_status_display(),
        'tracking_number': order.tracking_number,
        'shipping_method': order.shipping_method_name,
        'created_at': order.created_at,
    })
