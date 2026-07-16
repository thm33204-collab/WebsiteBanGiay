from django.contrib import admin
from .models import Warehouse, Stock, StockMovement


class StockInline(admin.TabularInline):
    model = Stock
    extra = 0
    readonly_fields = ['available_quantity']


@admin.register(Warehouse)
class WarehouseAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_active', 'is_default']
    inlines = [StockInline]


@admin.register(Stock)
class StockAdmin(admin.ModelAdmin):
    list_display = ['variant', 'warehouse', 'quantity', 'reserved_quantity', 'low_stock_threshold', 'is_low_stock']
    list_filter = ['warehouse']
    search_fields = ['variant__sku', 'variant__product__name']
    list_editable = ['quantity', 'low_stock_threshold']

    def is_low_stock(self, obj):
        return obj.is_low_stock
    is_low_stock.boolean = True
    is_low_stock.short_description = 'Sắp hết hàng'


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = ['stock', 'reason', 'quantity_delta', 'quantity_before', 'quantity_after', 'reference', 'created_at']
    list_filter = ['reason']
    readonly_fields = ['quantity_before', 'quantity_after', 'created_at']
