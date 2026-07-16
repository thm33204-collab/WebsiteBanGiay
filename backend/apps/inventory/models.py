"""Inventory models: Warehouse, Stock, StockMovement."""
from django.db import models
from apps.core.models import TimeStampedModel
from apps.products.models import ProductVariant


class Warehouse(TimeStampedModel):
    """Warehouse location. Single default warehouse for now, extensible."""
    name = models.CharField(max_length=200, default='Kho chính')
    address = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    is_default = models.BooleanField(default=True)

    class Meta:
        db_table = 'inventory_warehouse'
        verbose_name = 'Kho hàng'
        verbose_name_plural = 'Kho hàng'

    def __str__(self):
        return self.name


class Stock(TimeStampedModel):
    """
    Stock level for a specific product variant in a specific warehouse.
    This is the single source of truth for inventory.
    """
    variant = models.ForeignKey(ProductVariant, on_delete=models.CASCADE, related_name='stock_set')
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, related_name='stocks')
    quantity = models.PositiveIntegerField(default=0)
    reserved_quantity = models.PositiveIntegerField(default=0)  # Reserved in pending orders
    low_stock_threshold = models.PositiveIntegerField(default=5)

    class Meta:
        db_table = 'inventory_stock'
        unique_together = [('variant', 'warehouse')]
        verbose_name = 'Tồn kho'
        verbose_name_plural = 'Tồn kho'

    def __str__(self):
        return f'{self.variant} - {self.warehouse.name}: {self.quantity}'

    @property
    def available_quantity(self):
        return max(0, self.quantity - self.reserved_quantity)

    @property
    def is_low_stock(self):
        return 0 < self.quantity <= self.low_stock_threshold


class StockMovement(TimeStampedModel):
    """Audit trail for every inventory change."""
    REASON_CHOICES = [
        ('purchase', 'Nhập hàng'),
        ('sale', 'Bán hàng'),
        ('return', 'Trả hàng'),
        ('adjustment', 'Điều chỉnh'),
        ('damage', 'Hư hỏng'),
        ('transfer', 'Chuyển kho'),
    ]

    stock = models.ForeignKey(Stock, on_delete=models.CASCADE, related_name='movements')
    reason = models.CharField(max_length=20, choices=REASON_CHOICES)
    quantity_delta = models.IntegerField()  # Positive = in, Negative = out
    quantity_before = models.PositiveIntegerField()
    quantity_after = models.PositiveIntegerField()
    reference = models.CharField(max_length=100, blank=True)  # e.g., order number
    note = models.TextField(blank=True)
    created_by = models.ForeignKey(
        'accounts.User', on_delete=models.SET_NULL, null=True, blank=True
    )

    class Meta:
        db_table = 'inventory_stockmovement'
        ordering = ['-created_at']
        verbose_name = 'Chuyển động kho'
        verbose_name_plural = 'Chuyển động kho'
