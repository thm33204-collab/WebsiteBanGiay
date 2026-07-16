"""Abstract payment provider interface + Stripe implementation."""
from abc import ABC, abstractmethod
import logging

logger = logging.getLogger('apps')


class PaymentProvider(ABC):
    """Abstract base for all payment providers. Easy to swap or extend."""

    @abstractmethod
    def create_payment_intent(self, amount, currency, metadata=None):
        """Create a payment intent and return provider-specific data."""
        pass

    @abstractmethod
    def handle_webhook(self, payload, signature):
        """Process a webhook event from the provider."""
        pass


class StripeProvider(PaymentProvider):
    """Stripe payment integration."""

    def __init__(self):
        from django.conf import settings
        self.secret_key = settings.STRIPE_SECRET_KEY
        self.webhook_secret = settings.STRIPE_WEBHOOK_SECRET

    def create_payment_intent(self, amount, currency='vnd', metadata=None):
        """Create a Stripe PaymentIntent. Amount in smallest unit (xu for VND)."""
        try:
            import stripe
            stripe.api_key = self.secret_key
            intent = stripe.PaymentIntent.create(
                amount=int(amount),  # VND is a zero-decimal currency
                currency=currency,
                metadata=metadata or {},
                automatic_payment_methods={'enabled': True},
            )
            return {
                'client_secret': intent.client_secret,
                'payment_intent_id': intent.id,
            }
        except Exception as e:
            logger.error(f'Stripe create_payment_intent error: {e}')
            raise

    def handle_webhook(self, payload, signature):
        """Verify and parse a Stripe webhook event."""
        try:
            import stripe
            stripe.api_key = self.secret_key
            event = stripe.Webhook.construct_event(payload, signature, self.webhook_secret)
            return event
        except Exception as e:
            logger.error(f'Stripe webhook error: {e}')
            raise


class CODProvider(PaymentProvider):
    """Cash on delivery — no external API needed."""

    def create_payment_intent(self, amount, currency='vnd', metadata=None):
        return {'provider': 'cod', 'status': 'pending', 'client_secret': None}

    def handle_webhook(self, payload, signature):
        return None


def get_payment_provider(provider_name='cod'):
    """Factory function returning the appropriate payment provider."""
    providers = {
        'stripe': StripeProvider,
        'cod': CODProvider,
        'bank_transfer': CODProvider,  # Manual verification
    }
    cls = providers.get(provider_name, CODProvider)
    return cls()
