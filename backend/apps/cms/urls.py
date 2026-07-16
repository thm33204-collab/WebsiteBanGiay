from django.urls import path
from . import views
app_name = 'cms'
urlpatterns = [
    path('banners/', views.BannerListView.as_view(), name='banner-list'),
    path('pages/<slug:slug>/', views.StaticPageDetailView.as_view(), name='page-detail'),
    path('testimonials/', views.TestimonialListView.as_view(), name='testimonial-list'),
    path('newsletter/subscribe/', views.newsletter_subscribe_view, name='newsletter-subscribe'),
]
