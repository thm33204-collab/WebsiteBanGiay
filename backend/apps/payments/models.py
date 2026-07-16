"""Payments models: abstract PaymentProvider, Payment, Transaction, Refund."""
from django.db import models
from apps.core.models import TimeStampedModel


class Payment(TimeStampedModel):
    """Tracks a payment attempt for an order."""
    STATUS_CHOICES = [
        ('pending', 'Chờ thanh toán'),
        ('authorized', 'Đã ủy quyền'),
        ('captured', 'Đã thu tiền'),
        ('failed', 'Thất bại'),
        ('cancelled', 'Đã hủy'),
        ('refunded', 'Đã hoàn tiền'),
    ]
    PROVIDER_CHOICES = [
        ('stripe', 'Stripe'),
        ('cod', 'Thanh toán khi nhận hàng'),
        ('bank_transfer', 'Chuyển khoản ngân hàng'),
        ('momo', 'MoMo'),
        ('vnpay', 'VNPay'),
    ]

    order = models.ForeignKey('orders.Order', on_delete=models.CASCADE, related_name='payments')
    provider = models.CharField(max_length=30, choices=PROVIDER_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    amount = models.DecimalField(max_digits=12, decimal_places=0)
    currency = models.CharField(max_length=3, default='VND')
    provider_payment_id = models.CharField(max_length=200, blank=True)  # e.g., Stripe PaymentIntent ID
    provider_metadata = models.JSONField(default=dict, blank=True)  # Raw provider response

    class Meta:
        db_table = 'payments_payment'
        verbose_name = 'Thanh toán'
        verbose_name_plural = 'Thanh toán'

    def __str__(self):
        return f'{self.provider} - {self.amount} ({self.status})'


class Transaction(TimeStampedModel):
    """Individual transaction event for a payment."""
    TRANSACTION_TYPE_CHOICES = [
        ('charge', 'Charge'),
        ('refund', 'Refund'),
        ('chargeback', 'Chargeback'),
        ('authorization', 'Authorization'),
    ]

    payment = models.ForeignKey(Payment, on_delete=models.CASCADE, related_name='transactions')
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPE_CHOICES)
    amount = models.DecimalField(max_digits=12, decimal_places=0)
    provider_transaction_id = models.CharField(max_length=200, blank=True)
    raw_data = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = 'payments_transaction'
        verbose_name = 'Giao dịch'
        verbose_name_plural = 'Giao dịch'


class Refund(TimeStampedModel):
    """Refund for a payment."""
    STATUS_CHOICES = [
        ('pending', 'Đang xử lý'),
        ('approved', 'Đã duyệt'),
        ('completed', 'Hoàn thành'),
        ('rejected', 'Từ chối'),
    ]

    payment = models.ForeignKey(Payment, on_delete=models.CASCADE, related_name='refunds')
    amount = models.DecimalField(max_digits=12, decimal_places=0)
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    provider_refund_id = models.CharField(max_length=200, blank=True)

    class Meta:
        db_table = 'payments_refund'
        verbose_name = 'Hoàn tiền'
        verbose_name_plural = 'Hoàn tiền'
