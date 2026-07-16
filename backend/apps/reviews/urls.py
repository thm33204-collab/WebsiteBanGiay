from django.urls import path
from . import views
app_name = 'reviews'
urlpatterns = [
    path('products/<uuid:product_id>/reviews/', views.ProductReviewListView.as_view(), name='product-reviews'),
    path('products/<uuid:product_id>/reviews/create/', views.CreateReviewView.as_view(), name='create-review'),
    path('reviews/<uuid:pk>/', views.UpdateDeleteReviewView.as_view(), name='review-detail'),
]
