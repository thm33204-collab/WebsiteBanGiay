"""
Products models: Product, ProductImage, ProductVariant,
ProductAttribute, AttributeValue, ProductSpecification.
"""
from django.db import models
from django.utils.text import slugify
from apps.core.models import TimeStampedModel
from apps.core.models import TimeStampedModel
from apps.catalog.models import Category, Brand, Collection, Tag


class Product(TimeStampedModel):
    """
    Core product model. Price logic:
    - base_price is the original price
    - sale_price is the discounted price (None if not on sale)
    - Final displayed price = sale_price if set, else base_price
    Variants may override price at the variant level.
    """
    GENDER_CHOICES = [
        ('men', 'Nam'),
        ('women', 'Nữ'),
        ('kids', 'Trẻ em'),
        ('unisex', 'Unisex'),
    ]
    SPORT_TYPE_CHOICES = [
        ('running', 'Chạy bộ'),
        ('football', 'Bóng đá'),
        ('basketball', 'Bóng rổ'),
        ('training', 'Tập luyện'),
        ('tennis', 'Tennis'),
        ('swimming', 'Bơi lội'),
        ('cycling', 'Đạp xe'),
        ('hiking', 'Leo núi'),
        ('lifestyle', 'Phong cách sống'),
        ('other', 'Khác'),
    ]
    PRODUCT_TYPE_CHOICES = [
        ('shoes', 'Giày'),
    ]

    name = models.CharField(max_length=300, db_index=True)
    slug = models.SlugField(max_length=300, unique=True, db_index=True)
    sku_prefix = models.CharField(max_length=50, unique=True)  # e.g., 'NK-AIR-001'
    description = models.TextField()
    short_description = models.CharField(max_length=500, blank=True)
    features = models.TextField(blank=True)  # Key features, stored as newline-separated points
    brand = models.ForeignKey(Brand, on_delete=models.SET_NULL, null=True, related_name='products')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='products')
    collections = models.ManyToManyField(Collection, blank=True, related_name='products')
    tags = models.ManyToManyField(Tag, blank=True, related_name='products')

    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, default='unisex')
    sport_type = models.CharField(max_length=20, choices=SPORT_TYPE_CHOICES, default='lifestyle')
    product_type = models.CharField(max_length=20, choices=PRODUCT_TYPE_CHOICES, default='shoes')
    material = models.CharField(max_length=200, blank=True)

    base_price = models.DecimalField(max_digits=12, decimal_places=0)  # VND has no decimals in practice
    sale_price = models.DecimalField(max_digits=12, decimal_places=0, null=True, blank=True)
    cost_price = models.DecimalField(max_digits=12, decimal_places=0, null=True, blank=True)

    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False, db_index=True)
    is_new_arrival = models.BooleanField(default=False, db_index=True)
    is_best_seller = models.BooleanField(default=False, db_index=True)
    is_on_sale = models.BooleanField(default=False, db_index=True)

    weight = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)  # grams
    shipping_info = models.TextField(blank=True)

    # SEO
    meta_title = models.CharField(max_length=200, blank=True)
    meta_description = models.TextField(blank=True)

    # Analytics
    view_count = models.PositiveIntegerField(default=0)

    # Full-text search vector removed for SQLite compatibility

    class Meta:
        db_table = 'products_product'
        verbose_name = 'Sản phẩm'
        verbose_name_plural = 'Sản phẩm'
        indexes = [
            models.Index(fields=['is_active', 'is_featured']),
            models.Index(fields=['is_active', 'is_new_arrival']),
            models.Index(fields=['is_active', 'is_best_seller']),
            models.Index(fields=['is_active', 'is_on_sale']),
            models.Index(fields=['category', 'is_active']),
            models.Index(fields=['brand', 'is_active']),
        ]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name, allow_unicode=True)
        if self.sale_price and self.sale_price < self.base_price:
            self.is_on_sale = True
        elif not self.sale_price:
            self.is_on_sale = False
        super().save(*args, **kwargs)

    @property
    def effective_price(self):
        """Price customer sees and pays."""
        return self.sale_price if self.sale_price else self.base_price

    @property
    def discount_percentage(self):
        if self.sale_price and self.base_price:
            return int((1 - self.sale_price / self.base_price) * 100)
        return 0

    @property
    def primary_image(self):
        return self.images.filter(is_primary=True).first() or self.images.first()

    @property
    def average_rating(self):
        from apps.reviews.models import Review
        result = Review.objects.filter(product=self, is_approved=True).aggregate(
            avg=models.Avg('rating')
        )
        return round(result['avg'] or 0, 1)

    @property
    def review_count(self):
        from apps.reviews.models import Review
        return Review.objects.filter(product=self, is_approved=True).count()

    @property
    def is_in_stock(self):
        return self.variants.filter(stock_set__quantity__gt=0).exists()


class ProductImage(TimeStampedModel):
    """Product gallery images. One is marked as primary."""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='products/')
    alt_text = models.CharField(max_length=200, blank=True)
    order = models.PositiveIntegerField(default=0)
    is_primary = models.BooleanField(default=False)

    class Meta:
        db_table = 'products_productimage'
        ordering = ['order', '-is_primary']
        verbose_name = 'Ảnh sản phẩm'
        verbose_name_plural = 'Ảnh sản phẩm'

    def __str__(self):
        return f'{self.product.name} - Image {self.order}'


class ProductAttribute(TimeStampedModel):
    """Attribute definition (e.g., 'Size', 'Color', 'Material')."""
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)

    class Meta:
        db_table = 'products_productattribute'
        verbose_name = 'Thuộc tính'
        verbose_name_plural = 'Thuộc tính'

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class AttributeValue(TimeStampedModel):
    """Specific value for an attribute (e.g., 'Red', '42', 'Mesh')."""
    attribute = models.ForeignKey(ProductAttribute, on_delete=models.CASCADE, related_name='values')
    value = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100)
    color_hex = models.CharField(max_length=7, blank=True)  # For color attributes: '#FF0000'

    class Meta:
        db_table = 'products_attributevalue'
        unique_together = [('attribute', 'value')]
        verbose_name = 'Giá trị thuộc tính'
        verbose_name_plural = 'Giá trị thuộc tính'

    def __str__(self):
        return f'{self.attribute.name}: {self.value}'

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.value)
        super().save(*args, **kwargs)


class ProductVariant(TimeStampedModel):
    """
    A specific product variant identified by size + color combination.
    Each variant has its own SKU and optional price override.
    Stock is tracked at the variant level via the Inventory app.
    """
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='variants')
    sku = models.CharField(max_length=100, unique=True, db_index=True)
    size = models.CharField(max_length=20, blank=True)        # e.g., '42', 'L', 'XL'
    color = models.CharField(max_length=50, blank=True)       # e.g., 'Đen', 'Trắng'
    color_hex = models.CharField(max_length=7, blank=True)    # e.g., '#000000'
    color_image = models.ImageField(upload_to='variants/', null=True, blank=True)  # swatch image
    price_override = models.DecimalField(max_digits=12, decimal_places=0, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    attributes = models.ManyToManyField(AttributeValue, blank=True, related_name='variants')

    class Meta:
        db_table = 'products_productvariant'
        verbose_name = 'Biến thể sản phẩm'
        verbose_name_plural = 'Biến thể sản phẩm'
        unique_together = [('product', 'size', 'color')]
        indexes = [
            models.Index(fields=['product', 'is_active']),
        ]

    def __str__(self):
        parts = [self.product.name]
        if self.size:
            parts.append(f'Size {self.size}')
        if self.color:
            parts.append(self.color)
        return ' - '.join(parts)

    @property
    def effective_price(self):
        """Variant price: uses override if set, else product price."""
        if self.price_override:
            return self.price_override
        return self.product.effective_price

    @property
    def stock_quantity(self):
        """Total stock across all warehouses for this variant."""
        from apps.inventory.models import Stock
        result = Stock.objects.filter(variant=self).aggregate(
            total=models.Sum('quantity')
        )
        return result['total'] or 0

    @property
    def is_in_stock(self):
        return self.stock_quantity > 0


class ProductSpecification(TimeStampedModel):
    """Key-value specification pairs for a product (e.g., 'Đế giày': 'Cao su')."""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='specifications')
    name = models.CharField(max_length=100)
    value = models.CharField(max_length=200)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = 'products_productspecification'
        ordering = ['order']
        verbose_name = 'Thông số kỹ thuật'
        verbose_name_plural = 'Thông số kỹ thuật'
