from django.contrib import admin
from .models import Product, ProductImage, ProductVariant, ProductSpecification, ProductAttribute, AttributeValue


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1


class ProductVariantInline(admin.TabularInline):
    model = ProductVariant
    extra = 1
    fields = ['sku', 'size', 'color', 'color_hex', 'price_override', 'is_active']


class ProductSpecInline(admin.TabularInline):
    model = ProductSpecification
    extra = 1


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'brand', 'category', 'base_price', 'sale_price',
        'is_active', 'is_featured', 'is_new_arrival', 'is_best_seller', 'is_on_sale',
        'view_count', 'created_at'
    ]
    list_filter = [
        'is_active', 'is_featured', 'is_new_arrival', 'is_best_seller', 'is_on_sale',
        'gender', 'sport_type', 'product_type', 'brand', 'category'
    ]
    search_fields = ['name', 'slug', 'sku_prefix', 'brand__name']
    list_editable = ['is_active', 'is_featured', 'is_new_arrival', 'is_best_seller', 'is_on_sale']
    prepopulated_fields = {'slug': ('name',)}
    inlines = [ProductImageInline, ProductVariantInline, ProductSpecInline]
    raw_id_fields = ['brand', 'category']
    filter_horizontal = ['collections', 'tags']
    readonly_fields = ['view_count', 'created_at', 'updated_at']
    fieldsets = (
        ('Thông tin cơ bản', {
            'fields': ('name', 'slug', 'sku_prefix', 'brand', 'category', 'collections', 'tags')
        }),
        ('Mô tả', {
            'fields': ('description', 'short_description', 'features', 'shipping_info')
        }),
        ('Phân loại', {
            'fields': ('gender', 'sport_type', 'product_type', 'material', 'weight')
        }),
        ('Giá', {
            'fields': ('base_price', 'sale_price', 'cost_price')
        }),
        ('Trạng thái', {
            'fields': ('is_active', 'is_featured', 'is_new_arrival', 'is_best_seller', 'is_on_sale')
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description'),
            'classes': ('collapse',)
        }),
        ('Thống kê', {
            'fields': ('view_count', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    actions = ['mark_featured', 'unmark_featured', 'mark_on_sale', 'mark_new_arrival']

    def mark_featured(self, request, queryset):
        queryset.update(is_featured=True)
    mark_featured.short_description = 'Đánh dấu nổi bật'

    def unmark_featured(self, request, queryset):
        queryset.update(is_featured=False)
    unmark_featured.short_description = 'Bỏ đánh dấu nổi bật'

    def mark_on_sale(self, request, queryset):
        queryset.update(is_on_sale=True)
    mark_on_sale.short_description = 'Đánh dấu đang giảm giá'

    def mark_new_arrival(self, request, queryset):
        queryset.update(is_new_arrival=True)
    mark_new_arrival.short_description = 'Đánh dấu sản phẩm mới'


@admin.register(ProductAttribute)
class ProductAttributeAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}


class AttributeValueInline(admin.TabularInline):
    model = AttributeValue
    extra = 1


@admin.register(AttributeValue)
class AttributeValueAdmin(admin.ModelAdmin):
    list_display = ['attribute', 'value', 'color_hex']
    list_filter = ['attribute']
    search_fields = ['value', 'attribute__name']
