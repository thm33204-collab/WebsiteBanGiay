
# backend/config/api_urls.py
from django.urls import path, include
from apps.products import views as product_views

urlpatterns = [
    # Auth
    path('auth/', include('apps.accounts.urls')),

    # Catalog
    path('', include('apps.catalog.urls')),

    # Products
    path('', include('apps.products.urls')),

    # API endpoints for home sections
    path('products/new-arrivals/', product_views.new_arrivals_view, name='new-arrivals'),
    path('products/featured/', product_views.featured_products_view, name='featured-products'),
    path('products/best-sellers/', product_views.best_sellers_view, name='best-sellers'),
    path('products/on-sale/', product_views.sale_products_view, name='sale-products'),

    # Cart, Wishlist, Checkout, Orders, Payments, Reviews, Shipping, CMS, Analytics …
    path('', include('apps.cart.urls')),
    path('', include('apps.wishlist.urls')),
    path('', include('apps.checkout.urls')),
    path('', include('apps.orders.urls')),
    path('', include('apps.payments.urls')),
    path('', include('apps.reviews.urls')),
    path('', include('apps.shipping.urls')),
    path('', include('apps.cms.urls')),
    path('', include('apps.analytics.urls')),

    # Admin API namespace
    path('admin/', include('apps.core.admin_urls')),
]

