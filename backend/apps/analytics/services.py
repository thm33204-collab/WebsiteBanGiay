"""Analytics service."""
from .models import RecentlyViewed


def track_recently_viewed(user, product, max_items=20):
    """Add product to user's recently viewed list (FIFO, max 20)."""
    obj, created = RecentlyViewed.objects.get_or_create(user=user, product=product)
    if not created:
        # Update timestamp by touch
        obj.save(update_fields=['updated_at'])

    # Keep only the latest max_items
    ids_to_keep = (
        RecentlyViewed.objects
        .filter(user=user)
        .order_by('-created_at')
        .values_list('id', flat=True)[:max_items]
    )
    RecentlyViewed.objects.filter(user=user).exclude(id__in=ids_to_keep).delete()
