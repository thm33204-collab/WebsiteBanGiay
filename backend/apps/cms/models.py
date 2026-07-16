"""CMS models: Banner, StaticPage, Testimonial, Newsletter, SiteSetting."""
from django.db import models
from apps.core.models import TimeStampedModel


class Banner(TimeStampedModel):
    """Homepage hero banners and promotional banners."""
    POSITION_CHOICES = [
        ('hero', 'Hero Banner'),
        ('promo_top', 'Promo Strip (top)'),
        ('homepage_mid', 'Homepage Middle'),
        ('homepage_bottom', 'Homepage Bottom'),
        ('category_top', 'Category Page Top'),
    ]

    title = models.CharField(max_length=200)
    subtitle = models.CharField(max_length=300, blank=True)
    image = models.ImageField(upload_to='banners/')
    image_mobile = models.ImageField(upload_to='banners/mobile/', null=True, blank=True)
    cta_text = models.CharField(max_length=100, blank=True)
    cta_url = models.CharField(max_length=255, blank=True)
    position = models.CharField(max_length=30, choices=POSITION_CHOICES, default='hero')
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    bg_color = models.CharField(max_length=7, blank=True)  # e.g., '#000000'
    text_color = models.CharField(max_length=7, blank=True)

    class Meta:
        db_table = 'cms_banner'
        ordering = ['position', 'order']
        verbose_name = 'Banner'
        verbose_name_plural = 'Banner'

    def __str__(self):
        return self.title


class StaticPage(TimeStampedModel):
    """CMS pages: about, contact, FAQ, shipping policy, etc."""
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    content = models.TextField()
    is_active = models.BooleanField(default=True)
    meta_title = models.CharField(max_length=200, blank=True)
    meta_description = models.TextField(blank=True)

    class Meta:
        db_table = 'cms_staticpage'
        verbose_name = 'Trang tĩnh'
        verbose_name_plural = 'Trang tĩnh'

    def __str__(self):
        return self.title


class Testimonial(TimeStampedModel):
    """Customer testimonials displayed on homepage."""
    name = models.CharField(max_length=200)
    avatar = models.ImageField(upload_to='testimonials/', null=True, blank=True)
    position = models.CharField(max_length=100, blank=True)
    body = models.TextField()
    rating = models.PositiveSmallIntegerField(default=5)
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = 'cms_testimonial'
        ordering = ['order']
        verbose_name = 'Nhận xét khách hàng'
        verbose_name_plural = 'Nhận xét khách hàng'

    def __str__(self):
        return f'{self.name}: {self.body[:60]}'


class NewsletterSubscriber(TimeStampedModel):
    """Newsletter email subscribers."""
    email = models.EmailField(unique=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'cms_newslettersubscriber'
        verbose_name = 'Đăng ký nhận tin'
        verbose_name_plural = 'Đăng ký nhận tin'

    def __str__(self):
        return self.email


class SiteSetting(TimeStampedModel):
    """Key-value store for site-wide configuration."""
    key = models.CharField(max_length=100, unique=True)
    value = models.TextField(blank=True)
    description = models.CharField(max_length=300, blank=True)

    class Meta:
        db_table = 'cms_sitesetting'
        verbose_name = 'Cài đặt hệ thống'
        verbose_name_plural = 'Cài đặt hệ thống'

    def __str__(self):
        return f'{self.key} = {self.value[:50]}'
