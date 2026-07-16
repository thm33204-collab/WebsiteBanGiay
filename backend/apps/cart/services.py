"""Cart service: business logic for cart operations."""
from django.core.exceptions import ValidationError
from django.db import transaction
from .models import Cart, CartItem
from apps.inventory.services import get_available_stock


def get_or_create_cart(request):
    """
    Get or create a cart for the current request.
    - Authenticated users: cart tied to user
    - Guests: cart tied to session_key
    """
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)
    else:
        if not request.session.session_key:
            request.session.create()
        session_key = request.session.session_key
        cart, _ = Cart.objects.get_or_create(session_key=session_key, user=None)
    return cart


@transaction.atomic
def add_to_cart(cart, variant, quantity):
    """
    Add a variant to the cart. Validates stock availability.
    If the item already exists, increments quantity.
    """
    if not variant.is_active:
        raise ValidationError('Sản phẩm này không còn đang bán.')

    available = get_available_stock(variant)
    if available <= 0:
        raise ValidationError(f'Sản phẩm "{variant}" đã hết hàng.')

    existing = CartItem.objects.filter(cart=cart, variant=variant).first()
    new_quantity = (existing.quantity if existing else 0) + quantity

    if new_quantity > available:
        raise ValidationError(f'Chỉ còn {available} sản phẩm trong kho.')

    if existing:
        existing.quantity = new_quantity
        existing.unit_price = variant.effective_price
        existing.save(update_fields=['quantity', 'unit_price'])
        return existing
    else:
        return CartItem.objects.create(
            cart=cart,
            variant=variant,
            quantity=quantity,
            unit_price=variant.effective_price,
        )


@transaction.atomic
def update_cart_item(cart_item, quantity):
    """Update quantity of a cart item. Validates stock."""
    available = get_available_stock(cart_item.variant)
    if quantity > available:
        raise ValidationError(f'Chỉ còn {available} sản phẩm trong kho.')
    if quantity <= 0:
        cart_item.delete()
        return None
    cart_item.quantity = quantity
    cart_item.save(update_fields=['quantity'])
    return cart_item


def remove_cart_item(cart_item):
    """Remove an item from the cart."""
    cart_item.delete()


def apply_coupon_to_cart(cart, coupon_code):
    """Validate and return coupon for cart. Does not store—just validates."""
    from apps.coupons.services import validate_coupon
    return validate_coupon(coupon_code, cart)
