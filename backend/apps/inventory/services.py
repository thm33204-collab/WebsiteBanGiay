"""Inventory service: stock operations with safety."""
from django.db import transaction
from django.core.exceptions import ValidationError
from .models import Stock, StockMovement, Warehouse


def get_or_create_default_stock(variant):
    """Get stock for variant in default warehouse, creating if needed."""
    warehouse, _ = Warehouse.objects.get_or_create(is_default=True, defaults={'name': 'Kho chính'})
    stock, _ = Stock.objects.get_or_create(variant=variant, warehouse=warehouse)
    return stock


def get_available_stock(variant):
    """Return total available (non-reserved) stock for a variant."""
    from django.db.models import Sum
    result = Stock.objects.filter(variant=variant).aggregate(
        total=Sum('quantity'), reserved=Sum('reserved_quantity')
    )
    return max(0, (result['total'] or 0) - (result['reserved'] or 0))


@transaction.atomic
def deduct_stock(variant, quantity, reason='sale', reference='', created_by=None):
    """
    Deduct stock for a variant. Raises ValidationError if insufficient stock.
    Uses SELECT FOR UPDATE to prevent race conditions (anti-oversell).
    """
    stock = (
        Stock.objects
        .select_for_update()
        .filter(variant=variant)
        .order_by('-quantity')
        .first()
    )
    if not stock:
        raise ValidationError(f'Không tìm thấy tồn kho cho sản phẩm {variant}')
    if stock.quantity < quantity:
        raise ValidationError(f'Số lượng tồn kho không đủ. Còn {stock.quantity} sản phẩm.')

    before = stock.quantity
    stock.quantity -= quantity
    stock.save(update_fields=['quantity'])

    StockMovement.objects.create(
        stock=stock,
        reason=reason,
        quantity_delta=-quantity,
        quantity_before=before,
        quantity_after=stock.quantity,
        reference=reference,
        created_by=created_by,
    )
    return stock


@transaction.atomic
def add_stock(variant, quantity, reason='purchase', reference='', note='', created_by=None):
    """Add stock for a variant."""
    stock = get_or_create_default_stock(variant)
    stock = Stock.objects.select_for_update().get(pk=stock.pk)
    before = stock.quantity
    stock.quantity += quantity
    stock.save(update_fields=['quantity'])

    StockMovement.objects.create(
        stock=stock,
        reason=reason,
        quantity_delta=quantity,
        quantity_before=before,
        quantity_after=stock.quantity,
        reference=reference,
        note=note,
        created_by=created_by,
    )
    return stock
