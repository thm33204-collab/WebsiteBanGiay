from django.urls import path
from . import views
app_name = 'checkout'
urlpatterns = [
    path('checkout/preview/', views.checkout_preview_view, name='checkout-preview'),
    path('checkout/create-order/', views.create_order_view, name='checkout-create-order'),
]
