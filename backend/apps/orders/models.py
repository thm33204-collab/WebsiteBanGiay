"""
Orders models: Order and OrderItem with full status machine.
All prices are snapshots at time of order placement.
"""
import uuid
from django.db import models
from django.conf import settings
from apps.core.models import TimeStampedModel


class Order(TimeStampedModel):
    """
    Customer order with complete price breakdown.
    Prices are frozen at order creation time (snapshot pattern).
    """
    STATUS_PENDING = 'pending'
    STATUS_CONFIRMED = 'confirmed'
    STATUS_PROCESSING = 'processing'
    STATUS_SHIPPED = 'shipped'
    STATUS_DELIVERED = 'delivered'
    STATUS_CANCELLED = 'cancelled'
    STATUS_RETURNED = 'returned'
    STATUS_REFUNDED = 'refunded'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Chờ xác nhận'),
        (STATUS_CONFIRMED, 'Đã xác nhận'),
        (STATUS_PROCESSING, 'Đang xử lý'),
        (STATUS_SHIPPED, 'Đang giao hàng'),
        (STATUS_DELIVERED, 'Đã giao hàng'),
        (STATUS_CANCELLED, 'Đã hủy'),
        (STATUS_RETURNED, 'Đã trả hàng'),
        (STATUS_REFUNDED, 'Đã hoàn tiền'),
    ]

    PAYMENT_STATUS_CHOICES = [
        ('unpaid', 'Chưa thanh toán'),
        ('paid', 'Đã thanh toán'),
        ('partial', 'Thanh toán một phần'),
        ('refunded', 'Đã hoàn tiền'),
        ('failed', 'Thanh toán thất bại'),
    ]

    CANCELLABLE_STATUSES = [STATUS_PENDING, STATUS_CONFIRMED]

    # Identification
    order_number = models.CharField(max_length=20, unique=True, db_index=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='orders'
    )

    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING, db_index=True)
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='unpaid')

    # Shipping address snapshot
    shipping_full_name = models.CharField(max_length=200)
    shipping_phone = models.CharField(max_length=20)
    shipping_address_line1 = models.CharField(max_length=255)
    shipping_address_line2 = models.CharField(max_length=255, blank=True)
    shipping_ward = models.CharField(max_length=100, blank=True)
    shipping_district = models.CharField(max_length=100)
    shipping_city = models.CharField(max_length=100)
    shipping_country = models.CharField(max_length=100, default='Việt Nam')

    # Price breakdown (all frozen at order time)
    subtotal = models.DecimalField(max_digits=12, decimal_places=0)
    discount_amount = models.DecimalField(max_digits=12, decimal_places=0, default=0)
    shipping_fee = models.DecimalField(max_digits=10, decimal_places=0, default=0)
    tax_amount = models.DecimalField(max_digits=10, decimal_places=0, default=0)
    total = models.DecimalField(max_digits=12, decimal_places=0)

    # Coupon/discount
    coupon_code = models.CharField(max_length=50, blank=True)

    # Shipping
    shipping_method_name = models.CharField(max_length=200, blank=True)
    tracking_number = models.CharField(max_length=100, blank=True)

    # Internal
    note = models.TextField(blank=True)
    staff_note = models.TextField(blank=True)

    class Meta:
        db_table = 'orders_order'
        verbose_name = 'Đơn hàng'
        verbose_name_plural = 'Đơn hàng'
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['order_number']),
        ]

    def __str__(self):
        return f'Order #{self.order_number}'

    def save(self, *args, **kwargs):
        if not self.order_number:
            self.order_number = self._generate_order_number()
        super().save(*args, **kwargs)

    @staticmethod
    def _generate_order_number():
        import random
        import string
        from django.utils import timezone
        prefix = timezone.now().strftime('%y%m')
        suffix = ''.join(random.choices(string.digits, k=6))
        return f'SX{prefix}{suffix}'

    @property
    def can_cancel(self):
        return self.status in self.CANCELLABLE_STATUSES

    @property
    def shipping_address_full(self):
        parts = [self.shipping_address_line1]
        if self.shipping_address_line2:
            parts.append(self.shipping_address_line2)
        if self.shipping_ward:
            parts.append(self.shipping_ward)
        parts.extend([self.shipping_district, self.shipping_city, self.shipping_country])
        return ', '.join(parts)


class OrderItem(TimeStampedModel):
    """
    A single line item in an order.
    All prices are snapshots from the moment the order was placed.
    """
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    variant = models.ForeignKey(
        'products.ProductVariant', on_delete=models.SET_NULL, null=True, related_name='order_items'
    )
    product_name = models.CharField(max_length=300)  # Snapshot
    product_slug = models.CharField(max_length=300, blank=True)  # For link back
    sku = models.CharField(max_length=100)           # Snapshot
    size = models.CharField(max_length=20, blank=True)
    color = models.CharField(max_length=50, blank=True)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=12, decimal_places=0)  # Snapshot
    line_total = models.DecimalField(max_digits=12, decimal_places=0)  # Snapshot
    primary_image_url = models.URLField(blank=True)  # Snapshot for order display

    class Meta:
        db_table = 'orders_orderitem'
        verbose_name = 'Sản phẩm trong đơn'
        verbose_name_plural = 'Sản phẩm trong đơn'

    def __str__(self):
        return f'{self.product_name} x{self.quantity} @ {self.unit_price}'
