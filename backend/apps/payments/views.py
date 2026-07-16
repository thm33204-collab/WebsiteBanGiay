"""Payment views: create intent and webhook."""
import json
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.http import HttpResponse

from .models import Payment
from .providers import get_payment_provider
from apps.orders.models import Order


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_payment_intent_view(request):
    """Create a payment intent for a given order."""
    order_id = request.data.get('order_id')
    provider_name = request.data.get('provider', 'cod')

    try:
        order = Order.objects.get(pk=order_id, user=request.user)
    except Order.DoesNotExist:
        return Response({'error': {'message': 'Đơn hàng không tồn tại.'}}, status=status.HTTP_404_NOT_FOUND)

    if order.payment_status == 'paid':
        return Response({'error': {'message': 'Đơn hàng đã được thanh toán.'}}, status=status.HTTP_400_BAD_REQUEST)

    provider = get_payment_provider(provider_name)

    try:
        result = provider.create_payment_intent(
            amount=int(order.total),
            currency='vnd',
            metadata={'order_id': str(order.id), 'order_number': order.order_number}
        )
    except Exception as e:
        return Response({'error': {'message': f'Không thể tạo thanh toán: {e}'}}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    # Record payment
    payment = Payment.objects.create(
        order=order,
        provider=provider_name,
        amount=order.total,
        provider_payment_id=result.get('payment_intent_id', ''),
    )

    return Response({
        'payment_id': str(payment.id),
        'client_secret': result.get('client_secret'),
        'provider': provider_name,
        'amount': str(order.total),
    })


@csrf_exempt
@require_POST
def stripe_webhook_view(request):
    """Handle Stripe webhook events."""
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE', '')

    provider = get_payment_provider('stripe')
    try:
        event = provider.handle_webhook(payload, sig_header)
    except Exception:
        return HttpResponse(status=400)

    if event['type'] == 'payment_intent.succeeded':
        payment_intent = event['data']['object']
        order_id = payment_intent.get('metadata', {}).get('order_id')
        if order_id:
            Order.objects.filter(pk=order_id).update(payment_status='paid', status='confirmed')
            Payment.objects.filter(provider_payment_id=payment_intent['id']).update(status='captured')

    return HttpResponse(status=200)
