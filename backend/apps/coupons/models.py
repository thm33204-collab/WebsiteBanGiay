"""Coupon models: Coupon and CouponUsage with full validation rules."""
from django.db import models
from django.utils import timezone
from apps.core.models import TimeStampedModel


class Coupon(TimeStampedModel):
    """
    Discount coupon with full business rules:
    - percent or fixed amount discount
    - date range validity
    - usage limits (total and per user)
    - minimum order value
    - optional category/product restrictions
    """
    DISCOUNT_TYPE_CHOICES = [
        ('percent', 'Phần trăm (%)'),
        ('fixed', 'Số tiền cố định (VND)'),
        ('free_shipping', 'Miễn phí vận chuyển'),
    ]

    code = models.CharField(max_length=50, unique=True, db_index=True)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    discount_type = models.CharField(max_length=20, choices=DISCOUNT_TYPE_CHOICES, default='percent')
    discount_value = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    min_order_value = models.DecimalField(max_digits=12, decimal_places=0, default=0)
    max_discount_amount = models.DecimalField(max_digits=12, decimal_places=0, null=True, blank=True)  # Cap for percent

    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    is_active = models.BooleanField(default=True)

    usage_limit = models.PositiveIntegerField(null=True, blank=True)  # Total uses allowed
    per_user_limit = models.PositiveIntegerField(default=1)
    used_count = models.PositiveIntegerField(default=0)

    # Optional product/category restrictions
    applicable_categories = models.ManyToManyField(
        'catalog.Category', blank=True, related_name='coupons'
    )
    applicable_products = models.ManyToManyField(
        'products.Product', blank=True, related_name='coupons'
    )

    class Meta:
        db_table = 'coupons_coupon'
        verbose_name = 'Mã giảm giá'
        verbose_name_plural = 'Mã giảm giá'

    def __str__(self):
        return self.code

    @property
    def is_valid_now(self):
        now = timezone.now()
        return (
            self.is_active and
            self.start_date <= now <= self.end_date and
            (self.usage_limit is None or self.used_count < self.usage_limit)
        )


class CouponUsage(TimeStampedModel):
    """Tracks how many times each user has used a coupon."""
    coupon = models.ForeignKey(Coupon, on_delete=models.CASCADE, related_name='usages')
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='coupon_usages')
    order = models.ForeignKey(
        'orders.Order', on_delete=models.SET_NULL, null=True, blank=True, related_name='coupon_usages'
    )

    class Meta:
        db_table = 'coupons_couponusage'
        verbose_name = 'Lịch sử sử dụng mã'
        verbose_name_plural = 'Lịch sử sử dụng mã'

    def __str__(self):
        return f'{self.coupon.code} by {self.user.email}'
