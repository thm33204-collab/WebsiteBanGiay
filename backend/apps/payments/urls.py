from django.urls import path
from . import views
app_name = 'payments'
urlpatterns = [
    path('payments/create-intent/', views.create_payment_intent_view, name='payment-create-intent'),
    path('payments/webhook/stripe/', views.stripe_webhook_view, name='stripe-webhook'),
]
