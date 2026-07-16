from django.urls import path
from . import views
app_name = 'analytics'
urlpatterns = [
    path('recently-viewed/', views.recently_viewed_view, name='recently-viewed'),
]
