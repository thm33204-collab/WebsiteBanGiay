"""Coupon validation service with all business rules."""
from decimal import Decimal
from django.utils import timezone
from django.core.exceptions import ValidationError
from .models import Coupon, CouponUsage


def validate_coupon(code, cart, user=None):
    """
    Validate coupon against cart. Returns coupon data with calculated discount.
    Raises ValidationError if invalid.
    """
    try:
        coupon = Coupon.objects.get(code=code.upper().strip())
    except Coupon.DoesNotExist:
        raise ValidationError('Mã giảm giá không tồn tại.')

    now = timezone.now()

    if not coupon.is_active:
        raise ValidationError('Mã giảm giá không còn hiệu lực.')
    if now < coupon.start_date:
        raise ValidationError('Mã giảm giá chưa đến ngày có hiệu lực.')
    if now > coupon.end_date:
        raise ValidationError('Mã giảm giá đã hết hạn.')
    if coupon.usage_limit and coupon.used_count >= coupon.usage_limit:
        raise ValidationError('Mã giảm giá đã đạt giới hạn sử dụng.')

    subtotal = cart.subtotal
    if subtotal < coupon.min_order_value:
        raise ValidationError(
            f'Đơn hàng tối thiểu {int(coupon.min_order_value):,}đ để dùng mã này.'
        )

    if user and user.is_authenticated:
        user_usage = CouponUsage.objects.filter(coupon=coupon, user=user).count()
        if user_usage >= coupon.per_user_limit:
            raise ValidationError('Bạn đã sử dụng mã giảm giá này tối đa số lần cho phép.')

    discount = calculate_discount(coupon, subtotal)

    return {
        'coupon_id': str(coupon.id),
        'code': coupon.code,
        'discount_type': coupon.discount_type,
        'discount_value': str(coupon.discount_value),
        'discount_amount': str(discount),
        'description': coupon.description or coupon.name,
    }


def calculate_discount(coupon, subtotal):
    """Calculate the actual discount amount for a given subtotal."""
    subtotal = Decimal(subtotal)
    if coupon.discount_type == 'percent':
        discount = subtotal * (coupon.discount_value / 100)
        if coupon.max_discount_amount:
            discount = min(discount, coupon.max_discount_amount)
    elif coupon.discount_type == 'fixed':
        discount = min(coupon.discount_value, subtotal)
    elif coupon.discount_type == 'free_shipping':
        discount = Decimal('0')
    else:
        discount = Decimal('0')
    return discount


def apply_coupon_to_order(coupon_code, order, user):
    """Record coupon usage and update order discount. Called during checkout."""
    try:
        coupon = Coupon.objects.get(code=coupon_code.upper().strip())
    except Coupon.DoesNotExist:
        return

    discount = calculate_discount(coupon, order.subtotal)
    order.discount_amount = discount
    order.coupon_code = coupon.code
    order.save(update_fields=['discount_amount', 'coupon_code'])

    CouponUsage.objects.create(coupon=coupon, user=user, order=order)
    Coupon.objects.filter(pk=coupon.pk).update(used_count=coupon.used_count + 1)
