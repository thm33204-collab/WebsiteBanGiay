"""
Account service layer — business logic separated from views.
"""
from datetime import timedelta
from django.utils import timezone
from django.conf import settings
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User, UserProfile, EmailVerificationToken, PasswordResetToken


def generate_tokens_for_user(user):
    """Generate JWT access and refresh tokens for a user."""
    refresh = RefreshToken.for_user(user)
    return {
        'access': str(refresh.access_token),
        'refresh': str(refresh),
    }


def register_user(email, password, first_name='', last_name=''):
    """Create a new user and their profile, send verification email."""
    user = User.objects.create_user(
        email=email,
        password=password,
        first_name=first_name,
        last_name=last_name,
    )
    UserProfile.objects.get_or_create(user=user)
    send_verification_email(user)
    return user


def send_verification_email(user):
    """Create token and send verification email (async via Celery if available)."""
    expires_at = timezone.now() + timedelta(hours=24)
    token = EmailVerificationToken.objects.create(user=user, expires_at=expires_at)
    try:
        from apps.notifications.tasks import send_email_verification
        send_email_verification.delay(user.id, str(token.token))
    except Exception:
        # Fallback: log only if Celery not available
        import logging
        logging.getLogger('apps').info(f'Verification token for {user.email}: {token.token}')


def verify_email(token_uuid):
    """Verify a user's email with the provided token."""
    try:
        token = EmailVerificationToken.objects.get(token=token_uuid)
        if not token.is_valid():
            return False, 'Token đã hết hạn hoặc đã được sử dụng.'
        token.user.is_verified = True
        token.user.save(update_fields=['is_verified'])
        token.is_used = True
        token.save(update_fields=['is_used'])
        return True, 'Email đã được xác nhận thành công.'
    except EmailVerificationToken.DoesNotExist:
        return False, 'Token không hợp lệ.'


def initiate_password_reset(email):
    """Create reset token and send password reset email."""
    try:
        user = User.objects.get(email=email, is_active=True)
    except User.DoesNotExist:
        # Don't reveal if email exists
        return True
    expires_at = timezone.now() + timedelta(hours=2)
    token = PasswordResetToken.objects.create(user=user, expires_at=expires_at)
    try:
        from apps.notifications.tasks import send_password_reset
        send_password_reset.delay(user.id, str(token.token))
    except Exception:
        import logging
        logging.getLogger('apps').info(f'Reset token for {user.email}: {token.token}')
    return True


def reset_password(token_uuid, new_password):
    """Reset user password after validating the token."""
    try:
        token = PasswordResetToken.objects.select_related('user').get(token=token_uuid)
        if not token.is_valid():
            return False, 'Token đã hết hạn hoặc đã được sử dụng.'
        token.user.set_password(new_password)
        token.user.save(update_fields=['password'])
        token.is_used = True
        token.save(update_fields=['is_used'])
        return True, 'Mật khẩu đã được thay đổi thành công.'
    except PasswordResetToken.DoesNotExist:
        return False, 'Token không hợp lệ.'


def merge_guest_cart(guest_session_key, user):
    """Merge guest cart items into authenticated user's cart after login."""
    from apps.cart.models import Cart
    try:
        guest_cart = Cart.objects.get(session_key=guest_session_key, user=None)
        user_cart, _ = Cart.objects.get_or_create(user=user)
        for item in guest_cart.items.select_related('variant'):
            # Add to user cart, checking stock
            from apps.cart.services import add_to_cart
            add_to_cart(user_cart, item.variant, item.quantity)
        guest_cart.delete()
    except Cart.DoesNotExist:
        pass
