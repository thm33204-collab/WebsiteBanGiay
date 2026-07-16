"""
Backend tests: auth, cart, checkout, coupon, order, inventory.
Run: pytest tests/ -v
"""
import pytest
from decimal import Decimal
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status

User = get_user_model()


# ── Fixtures ──────────────────────────────────────────────────────────────

@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def create_user(db):
    def make_user(email='test@test.com', password='Test@12345', is_staff=False, **kwargs):
        user = User.objects.create_user(email=email, password=password, is_staff=is_staff, **kwargs)
        return user
    return make_user


@pytest.fixture
def auth_client(create_user, api_client):
    user = create_user()
    api_client.force_authenticate(user=user)
    api_client.user = user
    return api_client


@pytest.fixture
def admin_client(create_user, api_client):
    admin = create_user(email='admin@test.com', is_staff=True, is_superuser=True)
    api_client.force_authenticate(user=admin)
    return api_client


@pytest.fixture
def warehouse(db):
    from apps.inventory.models import Warehouse
    return Warehouse.objects.create(name='Test Warehouse', is_default=True)


@pytest.fixture
def category(db):
    from apps.catalog.models import Category
    return Category.objects.create(name='Giày Test', slug='giay-test', is_active=True)


@pytest.fixture
def brand(db):
    from apps.catalog.models import Brand
    return Brand.objects.create(name='TestBrand', slug='testbrand', is_active=True)


@pytest.fixture
def product(db, brand, category):
    from apps.products.models import Product
    return Product.objects.create(
        name='Test Shoe',
        slug='test-shoe',
        sku_prefix='TEST001',
        brand=brand,
        category=category,
        base_price=1000000,
        description='Test product',
        gender='unisex',
        sport_type='running',
        product_type='shoes',
        is_active=True,
    )


@pytest.fixture
def variant(db, product, warehouse):
    from apps.products.models import ProductVariant
    from apps.inventory.models import Stock
    v = ProductVariant.objects.create(
        product=product,
        sku='TEST001-41-DEN',
        size='41',
        color='Đen',
        color_hex='#000000',
        is_active=True,
    )
    Stock.objects.create(variant=v, warehouse=warehouse, quantity=20)
    return v


@pytest.fixture
def coupon(db):
    from django.utils import timezone
    from datetime import timedelta
    from apps.coupons.models import Coupon
    return Coupon.objects.create(
        code='TEST10',
        name='Test Coupon',
        discount_type='percent',
        discount_value=10,
        min_order_value=500000,
        start_date=timezone.now() - timedelta(days=1),
        end_date=timezone.now() + timedelta(days=30),
        is_active=True,
        usage_limit=100,
        per_user_limit=1,
    )


# ── Auth Tests ────────────────────────────────────────────────────────────

@pytest.mark.django_db
class TestRegistration:
    def test_register_success(self, api_client):
        response = api_client.post('/api/v1/auth/register/', {
            'email': 'newuser@test.com',
            'first_name': 'Nguyễn',
            'last_name': 'Test',
            'password': 'StrongPass@123',
            'password_confirm': 'StrongPass@123',
        })
        assert response.status_code == status.HTTP_201_CREATED
        assert 'tokens' in response.data
        assert 'user' in response.data
        assert response.data['user']['email'] == 'newuser@test.com'

    def test_register_duplicate_email(self, api_client, create_user):
        create_user(email='existing@test.com')
        response = api_client.post('/api/v1/auth/register/', {
            'email': 'existing@test.com',
            'password': 'StrongPass@123',
            'password_confirm': 'StrongPass@123',
        })
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_register_password_mismatch(self, api_client):
        response = api_client.post('/api/v1/auth/register/', {
            'email': 'newuser@test.com',
            'password': 'StrongPass@123',
            'password_confirm': 'WrongPass@123',
        })
        assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
class TestLogin:
    def test_login_success(self, api_client, create_user):
        create_user(email='login@test.com', password='Test@12345')
        response = api_client.post('/api/v1/auth/login/', {
            'email': 'login@test.com',
            'password': 'Test@12345',
        })
        assert response.status_code == status.HTTP_200_OK
        assert 'tokens' in response.data
        assert 'access' in response.data['tokens']

    def test_login_wrong_password(self, api_client, create_user):
        create_user(email='login2@test.com', password='Correct@123')
        response = api_client.post('/api/v1/auth/login/', {
            'email': 'login2@test.com',
            'password': 'WrongPassword',
        })
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_me_endpoint(self, auth_client):
        response = auth_client.get('/api/v1/auth/me/')
        assert response.status_code == status.HTTP_200_OK
        assert 'email' in response.data


# ── Product Tests ─────────────────────────────────────────────────────────

@pytest.mark.django_db
class TestProducts:
    def test_list_products(self, api_client, product):
        response = api_client.get('/api/v1/products/')
        assert response.status_code == status.HTTP_200_OK
        assert response.data['count'] >= 1

    def test_product_detail(self, api_client, product):
        response = api_client.get(f'/api/v1/products/{product.slug}/')
        assert response.status_code == status.HTTP_200_OK
        assert response.data['slug'] == product.slug

    def test_product_not_found(self, api_client):
        response = api_client.get('/api/v1/products/nonexistent-slug/')
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_product_search(self, api_client, product):
        response = api_client.get('/api/v1/products/search/?q=Test')
        assert response.status_code == status.HTTP_200_OK


# ── Cart Tests ────────────────────────────────────────────────────────────

@pytest.mark.django_db
class TestCart:
    def test_get_empty_cart(self, auth_client):
        response = auth_client.get('/api/v1/cart/')
        assert response.status_code == status.HTTP_200_OK
        assert response.data['total_items'] == 0

    def test_add_to_cart(self, auth_client, variant):
        response = auth_client.post('/api/v1/cart/items/', {
            'variant_id': str(variant.id),
            'quantity': 2,
        })
        assert response.status_code == status.HTTP_200_OK
        assert response.data['total_items'] == 2

    def test_add_to_cart_exceeds_stock(self, auth_client, variant):
        response = auth_client.post('/api/v1/cart/items/', {
            'variant_id': str(variant.id),
            'quantity': 100,  # Stock is 20
        })
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_remove_from_cart(self, auth_client, variant):
        # Add item
        auth_client.post('/api/v1/cart/items/', {'variant_id': str(variant.id), 'quantity': 1})
        # Get cart to find item ID
        cart_response = auth_client.get('/api/v1/cart/')
        item_id = cart_response.data['items'][0]['id']
        # Remove
        response = auth_client.delete(f'/api/v1/cart/items/{item_id}/remove/')
        assert response.status_code == status.HTTP_200_OK
        assert response.data['total_items'] == 0


# ── Coupon Tests ──────────────────────────────────────────────────────────

@pytest.mark.django_db
class TestCoupon:
    def test_validate_valid_coupon(self, auth_client, variant, coupon):
        # Add enough to cart to meet minimum order
        auth_client.post('/api/v1/cart/items/', {'variant_id': str(variant.id), 'quantity': 1})
        response = auth_client.post('/api/v1/cart/apply-coupon/', {'coupon_code': 'TEST10'})
        assert response.status_code == status.HTTP_200_OK
        assert response.data['code'] == 'TEST10'

    def test_invalid_coupon_code(self, auth_client, variant):
        auth_client.post('/api/v1/cart/items/', {'variant_id': str(variant.id), 'quantity': 1})
        response = auth_client.post('/api/v1/cart/apply-coupon/', {'coupon_code': 'INVALIDCODE'})
        assert response.status_code == status.HTTP_400_BAD_REQUEST


# ── Inventory Tests ───────────────────────────────────────────────────────

@pytest.mark.django_db
class TestInventory:
    def test_deduct_stock(self, variant, warehouse):
        from apps.inventory.services import deduct_stock, get_available_stock
        initial = get_available_stock(variant)
        deduct_stock(variant, 5, reason='sale', reference='TEST-001')
        assert get_available_stock(variant) == initial - 5

    def test_deduct_stock_insufficient(self, variant):
        from apps.inventory.services import deduct_stock
        from django.core.exceptions import ValidationError
        with pytest.raises(ValidationError):
            deduct_stock(variant, 999, reason='sale')

    def test_add_stock(self, variant, warehouse):
        from apps.inventory.services import add_stock, get_available_stock
        initial = get_available_stock(variant)
        add_stock(variant, 10, reason='purchase')
        assert get_available_stock(variant) == initial + 10


# ── Checkout Tests ────────────────────────────────────────────────────────

@pytest.mark.django_db
class TestCheckout:
    def test_checkout_preview(self, auth_client, variant):
        auth_client.post('/api/v1/cart/items/', {'variant_id': str(variant.id), 'quantity': 1})
        response = auth_client.post('/api/v1/checkout/preview/', {})
        assert response.status_code == status.HTTP_200_OK
        assert 'total' in response.data
        assert 'subtotal' in response.data

    def test_create_order(self, auth_client, variant):
        auth_client.post('/api/v1/cart/items/', {'variant_id': str(variant.id), 'quantity': 1})
        response = auth_client.post('/api/v1/checkout/create-order/', {
            'shipping_address': {
                'full_name': 'Nguyễn Văn A',
                'phone': '0901234567',
                'address_line1': '123 Lê Lợi',
                'district': 'Quận 1',
                'city': 'TP. Hồ Chí Minh',
            },
            'payment_method': 'cod',
        })
        assert response.status_code == status.HTTP_201_CREATED
        assert 'order_number' in response.data

    def test_create_order_empty_cart(self, auth_client):
        response = auth_client.post('/api/v1/checkout/create-order/', {
            'shipping_address': {
                'full_name': 'Test',
                'phone': '0901234567',
                'address_line1': '123 Test',
                'district': 'Q1',
                'city': 'HCM',
            },
            'payment_method': 'cod',
        })
        assert response.status_code == status.HTTP_400_BAD_REQUEST


# ── Order Tests ───────────────────────────────────────────────────────────

@pytest.mark.django_db
class TestOrders:
    def _place_order(self, auth_client, variant):
        auth_client.post('/api/v1/cart/items/', {'variant_id': str(variant.id), 'quantity': 1})
        response = auth_client.post('/api/v1/checkout/create-order/', {
            'shipping_address': {
                'full_name': 'Test User',
                'phone': '0901234567',
                'address_line1': '123 Test',
                'district': 'Q1',
                'city': 'HCM',
            },
            'payment_method': 'cod',
        })
        return response.data

    def test_list_orders(self, auth_client, variant):
        self._place_order(auth_client, variant)
        response = auth_client.get('/api/v1/orders/')
        assert response.status_code == status.HTTP_200_OK
        assert response.data['count'] >= 1

    def test_cancel_order(self, auth_client, variant):
        order_data = self._place_order(auth_client, variant)
        response = auth_client.post(f'/api/v1/orders/{order_data["id"]}/cancel/')
        assert response.status_code == status.HTTP_200_OK
        assert response.data['status'] == 'cancelled'


# ── Admin Tests ───────────────────────────────────────────────────────────

@pytest.mark.django_db
class TestAdminAPI:
    def test_dashboard_requires_admin(self, api_client):
        response = api_client.get('/api/v1/admin/dashboard/')
        assert response.status_code in [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN]

    def test_dashboard_accessible_by_admin(self, admin_client):
        response = admin_client.get('/api/v1/admin/dashboard/')
        assert response.status_code == status.HTTP_200_OK
        assert 'summary' in response.data

    def test_admin_product_list(self, admin_client, product):
        response = admin_client.get('/api/v1/admin/products/')
        assert response.status_code == status.HTTP_200_OK

    def test_customer_cannot_access_admin(self, auth_client):
        response = auth_client.get('/api/v1/admin/dashboard/')
        assert response.status_code == status.HTTP_403_FORBIDDEN
