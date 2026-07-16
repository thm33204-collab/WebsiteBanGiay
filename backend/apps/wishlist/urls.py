from django.urls import path
from . import views
app_name = 'wishlist'
urlpatterns = [
    path('wishlist/', views.wishlist_view, name='wishlist'),
    path('wishlist/<uuid:product_id>/', views.toggle_wishlist_view, name='wishlist-toggle'),
]
