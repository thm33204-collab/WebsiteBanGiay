from django.urls import path
from . import views
app_name = 'orders'
urlpatterns = [
    path('orders/', views.OrderListView.as_view(), name='order-list'),
    path('orders/<uuid:pk>/', views.OrderDetailView.as_view(), name='order-detail'),
    path('orders/<uuid:pk>/cancel/', views.cancel_order_view, name='order-cancel'),
    path('orders/<uuid:pk>/reorder/', views.reorder_view, name='order-reorder'),
    path('orders/track/', views.track_order_view, name='order-track'),
]
