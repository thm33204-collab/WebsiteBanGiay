"""Wishlist models."""
from django.db import models
from apps.core.models import TimeStampedModel


class WishlistItem(TimeStampedModel):
    """A product saved to a user's wishlist."""
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='wishlist_items')
    product = models.ForeignKey('products.Product', on_delete=models.CASCADE, related_name='wishlisted_by')

    class Meta:
        db_table = 'wishlist_wishlistitem'
        unique_together = [('user', 'product')]
        verbose_name = 'Sản phẩm yêu thích'
        verbose_name_plural = 'Sản phẩm yêu thích'

    def __str__(self):
        return f'{self.user.email} - {self.product.name}'
