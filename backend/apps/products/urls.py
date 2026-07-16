from django.urls import path
from . import views

app_name = 'products'

urlpatterns = [
    path('products/', views.ProductListView.as_view(), name='product-list'),
    path('products/featured/', views.featured_products_view, name='product-featured'),
    path('products/new-arrivals/', views.new_arrivals_view, name='product-new-arrivals'),
    path('products/best-sellers/', views.best_sellers_view, name='product-best-sellers'),
    path('products/sale/', views.sale_products_view, name='product-sale'),
    path('products/search/', views.search_products_view, name='product-search'),
    path('products/<slug:slug>/', views.ProductDetailView.as_view(), name='product-detail'),
    path('products/<uuid:pk>/related/', views.related_products_view, name='product-related'),
]
