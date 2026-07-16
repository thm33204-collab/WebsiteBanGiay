"""Celery tasks for sending emails."""
from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
import logging

logger = logging.getLogger('apps')


@shared_task(bind=True, max_retries=3)
def send_email_verification(self, user_id, token):
    """Send email verification link to new user."""
    from apps.accounts.models import User
    try:
        user = User.objects.get(pk=user_id)
        verification_url = f"{settings.FRONTEND_URL}/verify-email?token={token}"
        send_mail(
            subject='Xác nhận email - SportX Store',
            message=f'Xin chào {user.full_name or user.email},\n\nVui lòng click link sau để xác nhận email:\n{verification_url}\n\nLink hết hạn sau 24 giờ.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )
        logger.info(f'Verification email sent to {user.email}')
    except Exception as exc:
        logger.error(f'Failed to send verification email to user {user_id}: {exc}')
        self.retry(exc=exc, countdown=60)


@shared_task(bind=True, max_retries=3)
def send_password_reset(self, user_id, token):
    """Send password reset email."""
    from apps.accounts.models import User
    try:
        user = User.objects.get(pk=user_id)
        reset_url = f"{settings.FRONTEND_URL}/reset-password?token={token}"
        send_mail(
            subject='Đặt lại mật khẩu - SportX Store',
            message=f'Xin chào {user.full_name or user.email},\n\nClick link để đặt lại mật khẩu:\n{reset_url}\n\nLink hết hạn sau 2 giờ.\n\nNếu bạn không yêu cầu, vui lòng bỏ qua email này.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )
    except Exception as exc:
        logger.error(f'Failed to send password reset email: {exc}')
        self.retry(exc=exc, countdown=60)


@shared_task(bind=True, max_retries=3)
def send_order_confirmation(self, order_id):
    """Send order confirmation email."""
    from apps.orders.models import Order
    try:
        order = Order.objects.select_related('user').prefetch_related('items').get(pk=order_id)
        if not order.user:
            return
        order_url = f"{settings.FRONTEND_URL}/account/orders/{order.id}"
        send_mail(
            subject=f'Xác nhận đơn hàng #{order.order_number} - SportX Store',
            message=f'Cảm ơn bạn đã đặt hàng tại SportX Store!\n\nMã đơn hàng: {order.order_number}\nTổng tiền: {int(order.total):,}đ\n\nXem chi tiết: {order_url}',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[order.user.email],
            fail_silently=False,
        )
    except Exception as exc:
        logger.error(f'Failed to send order confirmation: {exc}')
        self.retry(exc=exc, countdown=60)
