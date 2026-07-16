"""Checkout service: preview and create order from cart."""
from decimal import Decimal
from django.db import transaction
from django.conf import settings
from apps.cart.models import Cart
from apps.orders.models import Order, OrderItem
from apps.inventory.services import deduct_stock, get_available_stock
from apps.shipping.models import ShippingMethod
import logging

logger = logging.getLogger('apps')


def calculate_order_totals(cart, shipping_method, coupon_code=None, user=None):
    """
    Preview the order total. Does NOT create the order.
    Returns a breakdown of: subtotal, discount, shipping_fee, tax, total.
    """
    subtotal = cart.subtotal
    discount = Decimal('0')
    shipping_fee = Decimal('0')
    free_shipping = False

    if coupon_code and user:
        try:
            from apps.coupons.services import validate_coupon
            coupon_data = validate_coupon(coupon_code, cart, user)
            if coupon_data:
                discount = Decimal(coupon_data['discount_amount'])
                if coupon_data['discount_type'] == 'free_shipping':
                    free_shipping = True
        except Exception:
            pass  # Invalid coupon, ignore

    if shipping_method and not free_shipping:
        shipping_fee = Decimal(str(shipping_method.get_price_for_order(subtotal)))

    tax_rate = Decimal(str(getattr(settings, 'TAX_RATE', 0.1)))
    taxable_amount = subtotal - discount
    tax_amount = (taxable_amount * tax_rate).quantize(Decimal('1'))

    total = taxable_amount + shipping_fee + tax_amount

    return {
        'subtotal': subtotal,
        'discount_amount': discount,
        'shipping_fee': shipping_fee,
        'tax_amount': tax_amount,
        'total': max(total, Decimal('0')),
        'free_shipping': free_shipping,
    }


@transaction.atomic
def create_order_from_cart(cart, shipping_address_data, shipping_method_id, coupon_code=None, note='', user=None):
    """
    Convert cart to order:
    1. Validate all items in stock
    2. Calculate totals
    3. Create Order + OrderItems (with price snapshots)
    4. Deduct stock (with row-level locking)
    5. Clear cart
    """
    items = list(cart.items.select_related('variant', 'variant__product').all())
    if not items:
        raise ValueError('Giỏ hàng trống.')

    # Validate stock for all items before starting
    for item in items:
        available = get_available_stock(item.variant)
        if item.quantity > available:
            raise ValueError(
                f'Sản phẩm "{item.variant.product.name}" (Size {item.variant.size}) '
                f'chỉ còn {available} sản phẩm.'
            )

    shipping_method = None
    if shipping_method_id:
        try:
            shipping_method = ShippingMethod.objects.get(pk=shipping_method_id, is_active=True)
        except ShippingMethod.DoesNotExist:
            pass

    totals = calculate_order_totals(cart, shipping_method, coupon_code, user)

    # Create order
    order = Order.objects.create(
        user=user,
        shipping_full_name=shipping_address_data.get('full_name', ''),
        shipping_phone=shipping_address_data.get('phone', ''),
        shipping_address_line1=shipping_address_data.get('address_line1', ''),
        shipping_address_line2=shipping_address_data.get('address_line2', ''),
        shipping_ward=shipping_address_data.get('ward', ''),
        shipping_district=shipping_address_data.get('district', ''),
        shipping_city=shipping_address_data.get('city', ''),
        shipping_country=shipping_address_data.get('country', 'Việt Nam'),
        subtotal=totals['subtotal'],
        discount_amount=totals['discount_amount'],
        shipping_fee=totals['shipping_fee'],
        tax_amount=totals['tax_amount'],
        total=totals['total'],
        coupon_code=coupon_code or '',
        shipping_method_name=shipping_method.name if shipping_method else '',
        note=note,
    )

    # Create order items with price snapshots + deduct stock
    for item in items:
        product = item.variant.product
        primary_img = product.primary_image
        img_url = ''
        if primary_img and primary_img.image:
            try:
                img_url = primary_img.image.url
            except Exception:
                pass

        OrderItem.objects.create(
            order=order,
            variant=item.variant,
            product_name=product.name,
            product_slug=product.slug,
            sku=item.variant.sku,
            size=item.variant.size,
            color=item.variant.color,
            quantity=item.quantity,
            unit_price=item.unit_price,
            line_total=item.line_total,
            primary_image_url=img_url,
        )
        # Deduct stock with race-condition protection
        deduct_stock(
            variant=item.variant,
            quantity=item.quantity,
            reason='sale',
            reference=order.order_number,
            created_by=user if user and user.is_authenticated else None,
        )

    # Apply coupon usage tracking
    if coupon_code and user and user.is_authenticated:
        try:
            from apps.coupons.services import apply_coupon_to_order
            apply_coupon_to_order(coupon_code, order, user)
        except Exception as e:
            logger.warning(f'Could not apply coupon {coupon_code} to order {order.order_number}: {e}')

    # Clear the cart
    cart.items.all().delete()

    return order
