from django.contrib import admin
from .models import Coupon, CouponUsage


class CouponUsageInline(admin.TabularInline):
    model = CouponUsage
    extra = 0
    readonly_fields = ['user', 'order', 'created_at']
    can_delete = False


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = [
        'code', 'name', 'discount_type', 'discount_value', 'min_order_value',
        'start_date', 'end_date', 'is_active', 'used_count', 'usage_limit'
    ]
    list_filter = ['is_active', 'discount_type']
    search_fields = ['code', 'name']
    list_editable = ['is_active']
    inlines = [CouponUsageInline]
    filter_horizontal = ['applicable_categories', 'applicable_products']
    readonly_fields = ['used_count']


@admin.register(CouponUsage)
class CouponUsageAdmin(admin.ModelAdmin):
    list_display = ['coupon', 'user', 'order', 'created_at']
    raw_id_fields = ['coupon', 'user', 'order']
