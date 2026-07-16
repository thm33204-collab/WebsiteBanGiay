"""Reviews models: Review with rating, images, verified purchase, moderation."""
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from apps.core.models import TimeStampedModel


class Review(TimeStampedModel):
    """
    Customer review for a product.
    verified_purchase is set automatically when the review is created
    if the user has a delivered or confirmed order containing this product.
    """
    product = models.ForeignKey('products.Product', on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='reviews')
    order_item = models.ForeignKey(
        'orders.OrderItem', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='review'
    )
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    title = models.CharField(max_length=200, blank=True)
    body = models.TextField()
    verified_purchase = models.BooleanField(default=False)
    is_approved = models.BooleanField(default=True, db_index=True)  # Default approved, moderation can hide it
    helpful_votes = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = 'reviews_review'
        unique_together = [('product', 'user')]
        verbose_name = 'Đánh giá'
        verbose_name_plural = 'Đánh giá'
        indexes = [
            models.Index(fields=['product', 'is_approved']),
        ]

    def __str__(self):
        return f'{self.user.email} - {self.product.name} ({self.rating}★)'


class ReviewImage(TimeStampedModel):
    """Optional uploaded images attached to a review."""
    review = models.ForeignKey(Review, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='reviews/')
    alt_text = models.CharField(max_length=200, blank=True)

    class Meta:
        db_table = 'reviews_reviewimage'
        verbose_name = 'Ảnh đánh giá'
        verbose_name_plural = 'Ảnh đánh giá'
