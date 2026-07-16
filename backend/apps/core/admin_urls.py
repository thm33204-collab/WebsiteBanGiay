"""Admin API URL namespace: /api/v1/admin/"""
from django.urls import path
from .admin_views import (
    admin_dashboard_view,
    AdminProductListCreateView, AdminProductDetailView,
    AdminOrderListView, AdminOrderDetailView,
    AdminCategoryListCreateView, AdminCategoryDetailView,
    AdminBrandListCreateView, AdminBrandDetailView,
    AdminUserListView,
    AdminInventoryListView, admin_update_stock_view,
    AdminReviewListView, admin_moderate_review_view,
)

urlpatterns = [
    # Dashboard
    path('dashboard/', admin_dashboard_view, name='admin-dashboard'),

    # Products
    path('products/', AdminProductListCreateView.as_view(), name='admin-product-list'),
    path('products/<uuid:pk>/', AdminProductDetailView.as_view(), name='admin-product-detail'),

    # Orders
    path('orders/', AdminOrderListView.as_view(), name='admin-order-list'),
    path('orders/<uuid:pk>/', AdminOrderDetailView.as_view(), name='admin-order-detail'),

    # Categories
    path('categories/', AdminCategoryListCreateView.as_view(), name='admin-category-list'),
    path('categories/<int:pk>/', AdminCategoryDetailView.as_view(), name='admin-category-detail'),

    # Brands
    path('brands/', AdminBrandListCreateView.as_view(), name='admin-brand-list'),
    path('brands/<uuid:pk>/', AdminBrandDetailView.as_view(), name='admin-brand-detail'),

    # Users
    path('users/', AdminUserListView.as_view(), name='admin-user-list'),

    # Inventory
    path('inventory/', AdminInventoryListView.as_view(), name='admin-inventory-list'),
    path('inventory/<uuid:pk>/', admin_update_stock_view, name='admin-inventory-update'),

    # Reviews
    path('reviews/', AdminReviewListView.as_view(), name='admin-review-list'),
    path('reviews/<uuid:pk>/moderate/', admin_moderate_review_view, name='admin-review-moderate'),
]
