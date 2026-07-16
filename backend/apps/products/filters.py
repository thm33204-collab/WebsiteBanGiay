"""Products filters for DjangoFilterBackend."""
import django_filters
from .models import Product


class ProductFilter(django_filters.FilterSet):
    """Comprehensive filtering for product listings."""
    min_price = django_filters.NumberFilter(field_name='base_price', lookup_expr='gte')
    max_price = django_filters.NumberFilter(field_name='base_price', lookup_expr='lte')
    category = django_filters.CharFilter(field_name='category__slug', lookup_expr='exact')
    brand = django_filters.CharFilter(field_name='brand__slug', lookup_expr='exact')
    collection = django_filters.CharFilter(field_name='collections__slug', lookup_expr='exact')
    tag = django_filters.CharFilter(field_name='tags__slug', lookup_expr='exact')
    gender = django_filters.CharFilter(field_name='gender', lookup_expr='exact')
    sport_type = django_filters.CharFilter(field_name='sport_type', lookup_expr='exact')
    product_type = django_filters.CharFilter(field_name='product_type', lookup_expr='exact')
    is_featured = django_filters.BooleanFilter(field_name='is_featured')
    is_new_arrival = django_filters.BooleanFilter(field_name='is_new_arrival')
    is_best_seller = django_filters.BooleanFilter(field_name='is_best_seller')
    is_on_sale = django_filters.BooleanFilter(field_name='is_on_sale')
    size = django_filters.CharFilter(method='filter_by_size')
    color = django_filters.CharFilter(method='filter_by_color')
    in_stock = django_filters.BooleanFilter(method='filter_in_stock')

    class Meta:
        model = Product
        fields = [
            'gender', 'sport_type', 'product_type',
            'is_featured', 'is_new_arrival', 'is_best_seller', 'is_on_sale',
        ]

    def filter_by_size(self, queryset, name, value):
        return queryset.filter(variants__size=value, variants__is_active=True).distinct()

    def filter_by_color(self, queryset, name, value):
        return queryset.filter(variants__color__icontains=value, variants__is_active=True).distinct()

    def filter_in_stock(self, queryset, name, value):
        if value:
            return queryset.filter(variants__stock__quantity__gt=0).distinct()
        return queryset
