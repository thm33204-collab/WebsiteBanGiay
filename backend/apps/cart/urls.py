from django.urls import path
from . import views

app_name = 'cart'

urlpatterns = [
    path('cart/', views.cart_view, name='cart'),
    path('cart/items/', views.add_to_cart_view, name='cart-add'),
    path('cart/items/<uuid:item_id>/', views.update_cart_item_view, name='cart-update'),
    path('cart/items/<uuid:item_id>/remove/', views.remove_cart_item_view, name='cart-remove'),
    path('cart/apply-coupon/', views.apply_coupon_view, name='cart-apply-coupon'),
]
