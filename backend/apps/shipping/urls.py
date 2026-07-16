from django.urls import path
from . import views
app_name = 'shipping'
urlpatterns = [
    path('shipping-methods/', views.ShippingMethodListView.as_view(), name='shipping-methods'),
]
