"""Cart models: Cart and CartItem for guest + authenticated users."""
import uuid
from django.db import models
from django.conf import settings
from apps.core.models import TimeStampedModel
from apps.products.models import ProductVariant


class Cart(TimeStampedModel):
    """
    A shopping cart tied to either an authenticated user or a guest session.
    Guest carts use session_key; user carts use user FK.
    On login, guest cart merges into user cart.
    """
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name='cart'
    )
    session_key = models.CharField(max_length=40, null=True, blank=True, db_index=True)

    class Meta:
        db_table = 'cart_cart'
        verbose_name = 'Giỏ hàng'
        verbose_name_plural = 'Giỏ hàng'
        constraints = [
            models.CheckConstraint(
                check=models.Q(user__isnull=False) | models.Q(session_key__isnull=False),
                name='cart_has_user_or_session'
            )
        ]

    def __str__(self):
        if self.user:
            return f'Cart of {self.user.email}'
        return f'Guest Cart ({self.session_key})'

    @property
    def total_items(self):
        return sum(item.quantity for item in self.items.all())

    @property
    def subtotal(self):
        return sum(item.line_total for item in self.items.select_related('variant', 'variant__product'))


class CartItem(TimeStampedModel):
    """A single line item in a cart. Stores price snapshot to handle price changes."""
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    variant = models.ForeignKey(ProductVariant, on_delete=models.CASCADE, related_name='cart_items')
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=12, decimal_places=0)  # Snapshot at add-time

    class Meta:
        db_table = 'cart_cartitem'
        unique_together = [('cart', 'variant')]
        verbose_name = 'Sản phẩm trong giỏ'
        verbose_name_plural = 'Sản phẩm trong giỏ'

    def __str__(self):
        return f'{self.variant} x{self.quantity}'

    @property
    def line_total(self):
        return self.unit_price * self.quantity
