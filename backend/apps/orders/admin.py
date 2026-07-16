from django.contrib import admin
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['product_name', 'sku', 'size', 'color', 'quantity', 'unit_price', 'line_total']
    can_delete = False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = [
        'order_number', 'user', 'status', 'payment_status',
        'total', 'shipping_city', 'tracking_number', 'created_at'
    ]
    list_filter = ['status', 'payment_status', 'created_at']
    search_fields = ['order_number', 'user__email', 'shipping_full_name', 'tracking_number']
    list_editable = ['status', 'payment_status']
    readonly_fields = ['order_number', 'subtotal', 'discount_amount', 'shipping_fee', 'tax_amount', 'total', 'created_at']
    inlines = [OrderItemInline]
    fieldsets = (
        ('Thông tin đơn hàng', {
            'fields': ('order_number', 'user', 'status', 'payment_status')
        }),
        ('Địa chỉ giao hàng', {
            'fields': (
                'shipping_full_name', 'shipping_phone',
                'shipping_address_line1', 'shipping_address_line2',
                'shipping_ward', 'shipping_district', 'shipping_city', 'shipping_country'
            )
        }),
        ('Giá tiền', {
            'fields': ('subtotal', 'discount_amount', 'shipping_fee', 'tax_amount', 'total', 'coupon_code')
        }),
        ('Vận chuyển', {
            'fields': ('shipping_method_name', 'tracking_number')
        }),
        ('Ghi chú', {
            'fields': ('note', 'staff_note')
        }),
    )
    actions = ['mark_confirmed', 'mark_shipped', 'mark_delivered']

    def mark_confirmed(self, request, queryset):
        queryset.filter(status='pending').update(status='confirmed')
    mark_confirmed.short_description = 'Xác nhận đơn hàng'

    def mark_shipped(self, request, queryset):
        queryset.filter(status__in=['confirmed', 'processing']).update(status='shipped')
    mark_shipped.short_description = 'Đánh dấu đang giao'

    def mark_delivered(self, request, queryset):
        queryset.filter(status='shipped').update(status='delivered')
    mark_delivered.short_description = 'Đánh dấu đã giao'
