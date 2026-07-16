"""Shipping models: ShippingMethod and rates."""
from django.db import models
from apps.core.models import TimeStampedModel


class ShippingMethod(TimeStampedModel):
    """Available shipping options shown at checkout."""
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    carrier = models.CharField(max_length=100, blank=True)  # e.g., 'GHN', 'GHTK', 'J&T'
    price = models.DecimalField(max_digits=10, decimal_places=0, default=0)
    free_threshold = models.DecimalField(max_digits=12, decimal_places=0, null=True, blank=True)
    estimated_days_min = models.PositiveIntegerField(default=1)
    estimated_days_max = models.PositiveIntegerField(default=3)
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = 'shipping_shippingmethod'
        ordering = ['order', 'price']
        verbose_name = 'Phương thức vận chuyển'
        verbose_name_plural = 'Phương thức vận chuyển'

    def __str__(self):
        return self.name

    def get_price_for_order(self, subtotal):
        """Returns 0 if order qualifies for free shipping."""
        if self.free_threshold and subtotal >= self.free_threshold:
            return 0
        return self.price
