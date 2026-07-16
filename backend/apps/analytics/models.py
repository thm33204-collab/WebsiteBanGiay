"""Analytics models: RecentlyViewed, AuditLog."""
from django.db import models
from django.conf import settings
from apps.core.models import TimeStampedModel


class RecentlyViewed(TimeStampedModel):
    """Tracks recently viewed products per user (max 20 per user)."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='recently_viewed')
    product = models.ForeignKey('products.Product', on_delete=models.CASCADE, related_name='recent_views')

    class Meta:
        db_table = 'analytics_recentlyviewed'
        unique_together = [('user', 'product')]
        ordering = ['-created_at']
        verbose_name = 'Đã xem gần đây'


class AuditLog(TimeStampedModel):
    """Logs important admin actions for audit trail."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=100)
    model_name = models.CharField(max_length=100)
    object_id = models.CharField(max_length=100, blank=True)
    data = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = 'analytics_auditlog'
        ordering = ['-created_at']
        verbose_name = 'Nhật ký hành động'
