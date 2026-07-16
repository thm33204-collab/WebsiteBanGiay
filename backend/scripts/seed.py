#!/usr/bin/env python
"""
SportX Store Seed Script
Populates the database with realistic sports ecommerce data.
Run with: python manage.py shell < scripts/seed.py
Or: python scripts/seed.py (from backend/ directory)
"""
import os
import sys
import django

# Fix windows terminal emoji prints
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.local')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
django.setup()

from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
import random
import urllib.request
from django.core.files.base import ContentFile

from apps.catalog.models import Category, Brand, Collection, Tag
from apps.products.models import Product, ProductVariant, ProductSpecification
from apps.inventory.models import Warehouse, Stock
from apps.coupons.models import Coupon
from apps.shipping.models import ShippingMethod
from apps.cms.models import Banner, StaticPage, Testimonial, SiteSetting
from apps.reviews.models import Review
from apps.accounts.models import UserProfile, Address

User = get_user_model()

print('🚀 SportX Store Seed Script Starting...')


# ── Users ─────────────────────────────────────────────────────────────────

def seed_users():
    print('👤 Creating users...')

    # Admin
    admin, _ = User.objects.get_or_create(email='admin@sportx.com')
    admin.set_password('Admin@12345')
    admin.first_name = 'Admin'
    admin.last_name = 'SportX'
    admin.is_staff = True
    admin.is_superuser = True
    admin.is_verified = True
    admin.save()
    UserProfile.objects.get_or_create(user=admin)

    # Customers
    customers_data = [
        ('nguyen.van.a@gmail.com', 'Nguyễn', 'Văn A', '0901234567'),
        ('tran.thi.b@gmail.com', 'Trần', 'Thị B', '0912345678'),
        ('le.van.c@gmail.com', 'Lê', 'Văn C', '0923456789'),
        ('pham.thu.d@gmail.com', 'Phạm', 'Thu D', '0934567890'),
        ('hoang.van.e@gmail.com', 'Hoàng', 'Văn E', '0945678901'),
    ]
    customers = []
    for email, first, last, phone in customers_data:
        user, created = User.objects.get_or_create(email=email)
        if created:
            user.set_password('Customer@123')
            user.first_name = first
            user.last_name = last
            user.is_verified = True
            user.save()
        profile, _ = UserProfile.objects.get_or_create(user=user)
        profile.phone = phone
        profile.save()
        Address.objects.get_or_create(
            user=user,
            defaults={
                'full_name': f'{first} {last}',
                'phone': phone,
                'address_line1': f'{random.randint(1, 200)} Đường Lê Lợi',
                'ward': 'Phường Bến Nghé',
                'district': 'Quận 1',
                'city': 'TP. Hồ Chí Minh',
                'is_default': True,
            }
        )
        customers.append(user)
    print(f'  ✅ {len(customers) + 1} users created')
    return admin, customers


# ── Catalog ───────────────────────────────────────────────────────────────

def seed_catalog():
    print('📂 Creating categories, brands, collections...')

    # Root categories
    shoes_cat, _ = Category.objects.get_or_create(
        slug='giay-the-thao',
        defaults={'name': 'Giày Thể Thao', 'is_active': True, 'is_featured': True, 'icon': '👟'}
    )
    clothing_cat, _ = Category.objects.get_or_create(
        slug='quan-ao-the-thao',
        defaults={'name': 'Quần Áo Thể Thao', 'is_active': True, 'is_featured': True, 'icon': '👕'}
    )
    accessories_cat, _ = Category.objects.get_or_create(
        slug='phu-kien-the-thao',
        defaults={'name': 'Phụ Kiện Thể Thao', 'is_active': True, 'is_featured': True, 'icon': '🎒'}
    )

    # Sub-categories
    sub_cats = [
        ('Giày Chạy Bộ', 'giay-chay-bo', shoes_cat, 'running'),
        ('Giày Bóng Đá', 'giay-bong-da', shoes_cat, 'football'),
        ('Giày Bóng Rổ', 'giay-bong-ro', shoes_cat, 'basketball'),
        ('Giày Tập Gym', 'giay-tap-gym', shoes_cat, 'training'),
        ('Sneakers', 'sneakers', shoes_cat, 'lifestyle'),
        ('Áo Hoodie', 'ao-hoodie', clothing_cat, None),
        ('Áo Thể Thao', 'ao-the-thao', clothing_cat, None),
        ('Quần Short', 'quan-short', clothing_cat, None),
        ('Tất Thể Thao', 'tat-the-thao', accessories_cat, None),
        ('Mũ Thể Thao', 'mu-the-thao', accessories_cat, None),
        ('Túi Tập Gym', 'tui-tap-gym', accessories_cat, None),
    ]
    category_map = {
        'giay-the-thao': shoes_cat,
        'quan-ao-the-thao': clothing_cat,
        'phu-kien-the-thao': accessories_cat,
    }
    for name, slug, parent, _ in sub_cats:
        cat, _ = Category.objects.get_or_create(
            slug=slug,
            defaults={'name': name, 'parent': parent, 'is_active': True}
        )
        category_map[slug] = cat

    # Brands
    brands_data = [
        ('Nike', 'nike', 'USA'),
        ('Adidas', 'adidas', 'Germany'),
        ('Puma', 'puma', 'Germany'),
        ('New Balance', 'new-balance', 'USA'),
        ('Under Armour', 'under-armour', 'USA'),
        ('Asics', 'asics', 'Japan'),
        ('Mizuno', 'mizuno', 'Japan'),
        ('Converse', 'converse', 'USA'),
        ('Vans', 'vans', 'USA'),
        ('Reebok', 'reebok', 'UK'),
    ]
    brand_map = {}
    for name, slug, country in brands_data:
        brand, _ = Brand.objects.get_or_create(
            slug=slug,
            defaults={'name': name, 'country': country, 'is_active': True, 'is_featured': True}
        )
        brand_map[slug] = brand

    # Collections
    collections_data = [
        ('Summer Collection 2024', 'summer-2024', True),
        ('Running Essentials', 'running-essentials', True),
        ('Basketball Classics', 'basketball-classics', False),
        ('Sale Cuối Năm', 'sale-cuoi-nam', True),
        ('New Arrivals', 'new-arrivals-2024', True),
    ]
    collection_map = {}
    for name, slug, featured in collections_data:
        col, _ = Collection.objects.get_or_create(
            slug=slug,
            defaults={'name': name, 'is_active': True, 'is_featured': featured}
        )
        collection_map[slug] = col

    print(f'  ✅ Categories, brands, collections created')
    return category_map, brand_map, collection_map


# ── Warehouse ─────────────────────────────────────────────────────────────

def seed_warehouse():
    warehouse, _ = Warehouse.objects.get_or_create(
        is_default=True,
        defaults={'name': 'Kho Hà Nội', 'address': '123 Giải Phóng, Hà Nội', 'is_active': True}
    )
    return warehouse


# ── Products ─────────────────────────────────────────────────────────────

SIZES_SHOES = ['38', '39', '40', '41', '42', '43', '44', '45']
SIZES_CLOTHING = ['XS', 'S', 'M', 'L', 'XL', 'XXL']
COLORS = [
    ('Đen', '#1a1a1a'), ('Trắng', '#FFFFFF'), ('Đỏ', '#DC2626'),
    ('Xanh Dương', '#2563EB'), ('Xanh Lá', '#16A34A'), ('Cam', '#EA580C'),
    ('Xám', '#6B7280'), ('Hồng', '#EC4899'), ('Vàng', '#EAB308'),
]


def create_product(name, slug_prefix, brand, category, base_price, sale_price,
                   description, sport_type, gender, product_type,
                   sizes, colors, is_featured=False, is_new_arrival=False,
                   is_best_seller=False, collection=None, warehouse=None, image_urls=None):
    """Helper to create a product with variants and stock."""
    slug = slug_prefix
    counter = 1
    while Product.objects.filter(slug=slug).exists():
        slug = f'{slug_prefix}-{counter}'
        counter += 1

    product, created = Product.objects.get_or_create(
        slug=slug,
        defaults={
            'name': name,
            'sku_prefix': slug_prefix.upper().replace('-', '')[:10],
            'brand': brand,
            'category': category,
            'base_price': base_price,
            'sale_price': sale_price,
            'description': description,
            'short_description': description[:200],
            'gender': gender,
            'sport_type': sport_type,
            'product_type': product_type,
            'is_active': True,
            'is_featured': is_featured,
            'is_new_arrival': is_new_arrival,
            'is_best_seller': is_best_seller,
            'features': '\n'.join([
                'Công nghệ đệm cao cấp',
                'Đế giày chống trơn trượt',
                'Thiết kế thoáng khí',
                'Trọng lượng nhẹ',
                'Phù hợp nhiều địa hình',
            ]),
            'shipping_info': 'Giao hàng trong 2-5 ngày làm việc. Miễn phí vận chuyển cho đơn hàng từ 500.000đ.',
        }
    )

    if collection:
        product.collections.add(collection)

    if created and image_urls:
        from apps.products.models import ProductImage
        for idx, img_url in enumerate(image_urls):
            try:
                req = urllib.request.Request(img_url, headers={'User-Agent': 'Mozilla/5.0'})
                img_data = urllib.request.urlopen(req).read()
                img_obj = ProductImage(product=product, order=idx, is_primary=(idx==0))
                img_obj.image.save(f"{product.slug}-{idx}.jpg", ContentFile(img_data), save=True)
                print(f"      + Downloaded image {idx+1}/{len(image_urls)} for {product.name}")
            except Exception as e:
                print(f"      ⚠️ Failed to download {img_url}: {e}")

    if not created:
        return product

    # Add specifications
    specs = [
        ('Chất liệu', f'{brand.name} Premium'),
        ('Đế giày', 'Cao su tổng hợp'),
        ('Trọng lượng', f'{random.randint(250, 400)}g'),
        ('Xuất xứ', brand.country or 'Vietnam'),
    ]
    for i, (key, val) in enumerate(specs):
        ProductSpecification.objects.create(product=product, name=key, value=val, order=i)

    # Create variants
    sku_base = product.sku_prefix
    for size in sizes:
        for color_name, color_hex in colors[:3]:  # 3 colors per product
            sku = f'{sku_base}-{size}-{color_name[:2].upper()}'
            if not ProductVariant.objects.filter(sku=sku).exists():
                variant = ProductVariant.objects.create(
                    product=product,
                    sku=sku,
                    size=size,
                    color=color_name,
                    color_hex=color_hex,
                    is_active=True,
                )
                # Stock
                if warehouse:
                    qty = random.randint(0, 50)
                    Stock.objects.get_or_create(
                        variant=variant, warehouse=warehouse,
                        defaults={'quantity': qty, 'low_stock_threshold': 5}
                    )
    return product


def seed_products(category_map, brand_map, collection_map, warehouse):
    print('👟 Creating 30+ products...')

    nike = brand_map['nike']
    adidas = brand_map['adidas']
    puma = brand_map['puma']
    nb = brand_map['new-balance']
    asics = brand_map['asics']
    ua = brand_map['under-armour']
    mizuno = brand_map['mizuno']
    converse = brand_map['converse']
    vans = brand_map['vans']
    reebok = brand_map['reebok']

    running_cat = category_map.get('giay-chay-bo')
    football_cat = category_map.get('giay-bong-da')
    basketball_cat = category_map.get('giay-bong-ro')
    gym_cat = category_map.get('giay-tap-gym')
    sneakers_cat = category_map.get('sneakers')
    hoodie_cat = category_map.get('ao-hoodie')
    socks_cat = category_map.get('tat-the-thao')
    cap_cat = category_map.get('mu-the-thao')
    bag_cat = category_map.get('tui-tap-gym')

    summer_col = collection_map.get('summer-2024')
    running_col = collection_map.get('running-essentials')
    sale_col = collection_map.get('sale-cuoi-nam')
    new_col = collection_map.get('new-arrivals-2024')

    products_data = [
        # NIKE REAL IMAGE DATA (SHOES, CLOTHING, SOCKS)
        ('Nike Air Max 270 (Bản đặc biệt có ảnh thật)', 'nike-air-max-270-real', nike, sneakers_cat,
         3500000, 3100000, 'Thiết kế Max Air 270 đình đám với đệm gót siêu dày mang đến khả năng trợ lực và làm nhẹ chân tuyệt vời.',
         'lifestyle', 'unisex', 'shoes', SIZES_SHOES, COLORS[:3], True, True, True, new_col,
         ['https://images.unsplash.com/photo-1542291026-7eec264c27ff?q=80&w=800', 'https://images.unsplash.com/photo-1605348532760-6753d2c43329?q=80&w=800']),
         
        ('Áo Khoác Nike Sportswear Club Fleece (Ảnh thật)', 'nike-club-fleece-real', nike, hoodie_cat,
         1490000, 1290000, 'Áo Nỉ Nike siêu ấm, phong cách thể thao mạnh mẽ. Thiết kế trơn tối giản cho ngày đông hoàn hảo.',
         'lifestyle', 'men', 'clothing', SIZES_CLOTHING, COLORS[:2], True, False, True, sale_col,
         ['https://images.unsplash.com/photo-1556821840-3a63f95609a7?q=80&w=800']),

        ('Set 3 Đôi Tất Nike Everyday Plus (Ảnh thật)', 'nike-plus-socks-real', nike, socks_cat,
         380000, None, 'Set tất thể thao Nike cổ cao dày dặn, hỗ trợ phần gót chân và mũi. Co giãn thoải mái tuyệt đối cho tập luyện.',
         'lifestyle', 'unisex', 'accessories', ['S/M', 'L/XL'], COLORS[:2], False, True, True, None,
         ['https://images.unsplash.com/photo-1582966772680-860e3715ec71?q=80&w=800']),

        # RUNNING SHOES
        ('Nike Air Zoom Pegasus 40', 'pegasus-40', nike, running_cat,
         2890000, 2390000, 'Nike Air Zoom Pegasus 40 — đôi giày chạy bộ huyền thoại với đệm không khí React, phù hợp mọi cự ly từ 5K đến marathon. Thiết kế nhẹ, bề mặt thoáng khí, đế Waffle traction tối ưu bám đường.',
         'running', 'unisex', 'shoes', SIZES_SHOES[:6], COLORS[:4], True, False, True, running_col),

        ('Nike React Infinity Run 4', 'react-infinity-4', nike, running_cat,
         3490000, None, 'Nike React Infinity Run Flyknit 4 giảm nguy cơ chấn thương nhờ đế rộng hơn và đệm React mềm mại. Lựa chọn hoàn hảo cho runner dài hạn.',
         'running', 'men', 'shoes', SIZES_SHOES, COLORS[:3], False, True, False, running_col),

        ('Adidas Ultraboost 23', 'ultraboost-23', adidas, running_cat,
         4200000, 3490000, 'Adidas Ultraboost 23 với công nghệ BOOST mang lại năng lượng phản hồi tối đa. Phần trên Primeknit+ ôm chân hoàn hảo.',
         'running', 'unisex', 'shoes', SIZES_SHOES, COLORS[:5], True, False, True, running_col),

        ('Asics Gel-Nimbus 25', 'gel-nimbus-25', asics, running_cat,
         3800000, 3200000, 'Asics Gel-Nimbus 25 — flagship cushioning với GEL silicone ở gót và mũi giày, Flytefoam Propel mang lại cảm giác đệm êm ái nhất.',
         'running', 'unisex', 'shoes', SIZES_SHOES, COLORS[:3], False, True, False, running_col),

        ('New Balance Fresh Foam X 1080 v13', 'nb-1080-v13', nb, running_cat,
         3950000, None, 'New Balance 1080 v13 với Fresh Foam X mang lại cảm giác chạy cực kỳ êm. Được thiết kế cho những buổi chạy dài, phục hồi.',
         'running', 'unisex', 'shoes', SIZES_SHOES, COLORS[:4], False, False, True, running_col),

        ('Mizuno Wave Rider 27', 'wave-rider-27', mizuno, running_cat,
         2950000, 2490000, 'Mizuno Wave Rider 27 với Wave Plate hấp thụ lực tác động tuyệt vời, mang lại bước chạy ổn định và bảo vệ tối ưu.',
         'running', 'unisex', 'shoes', SIZES_SHOES, COLORS[:3], False, True, False, running_col),

        # FOOTBALL BOOTS
        ('Nike Mercurial Superfly 9 Elite', 'superfly-9-elite', nike, football_cat,
         5500000, 4800000, 'Nike Mercurial Superfly 9 Elite FG — giày bóng đá siêu nhẹ cho cầu thủ tốc độ. Vật liệu Vaporposite+ ôm chân, đế Mercurial 3D traction.',
         'football', 'men', 'shoes', ['39', '40', '41', '42', '43', '44'], COLORS[:2], True, False, True, None),

        ('Adidas Predator Accuracy.1 FG', 'predator-accuracy-1', adidas, football_cat,
         4900000, None, 'Adidas Predator Accuracy.1 FG với Hybrid Touch clamping vân nổi cho kiểm soát bóng hoàn hảo. Đế Soleplato FG bám cỏ tự nhiên tốt.',
         'football', 'men', 'shoes', ['40', '41', '42', '43', '44', '45'], COLORS[:2], False, True, False, None),

        ('Puma Future 7 Ultimate FG/AG', 'puma-future-7', puma, football_cat,
         3800000, 3200000, 'Puma Future 7 Ultimate với GripControl Pro vân nổi texture rèn luyện kỹ năng kiểm soát bóng đỉnh cao.',
         'football', 'men', 'shoes', ['39', '40', '41', '42', '43', '44'], COLORS[:2], False, False, True, None),

        # BASKETBALL SHOES
        ('Nike Air Jordan 1 Retro High OG', 'jordan-1-high-og', nike, basketball_cat,
         4500000, None, 'Nike Air Jordan 1 Retro High OG — biểu tượng bóng rổ kinh điển. Độ cushion vừa phải, cổ giày cao hỗ trợ mắt cá.',
         'basketball', 'men', 'shoes', SIZES_SHOES, COLORS[:4], True, True, True, summer_col),

        ('Adidas Dame 8 EXTPLY', 'dame-8', adids := adidas, basketball_cat,
         3200000, 2800000, 'Adidas Dame 8 EXTPLY — giày bóng rổ thực chiến với LIGHTLOCK công nghệ khóa chân. Đế ngoài full-rubber bám sàn tốt.',
         'basketball', 'men', 'shoes', SIZES_SHOES, COLORS[:3], False, False, True, None),

        ('Nike LeBron XXI', 'lebron-21', nike, basketball_cat,
         6200000, 5500000, 'Nike LeBron XXI — giày signature của LeBron James với Air Max cushion. Thiết kế hầm hố, hỗ trợ hoàn hảo cho cầu thủ thể hình to.',
         'basketball', 'men', 'shoes', SIZES_SHOES, COLORS[:3], True, True, False, new_col),

        # TRAINING / GYM SHOES
        ('Nike Metcon 9', 'metcon-9', nike, gym_cat,
         2890000, None, 'Nike Metcon 9 — giày tập gym đa năng với đế phẳng cho Squat, kéo xà, Box Jump. Ổn định cao, bền bỉ với mọi buổi tập.',
         'training', 'unisex', 'shoes', SIZES_SHOES, COLORS[:4], False, True, True, None),

        ('Adidas Powerlift 5', 'powerlift-5', adidas, gym_cat,
         2200000, 1890000, 'Adidas Powerlift 5 — giày cử tạ với gót nâng cao 19mm, QuadFit mesh ôm chân. Lý tưởng cho Olympic weightlifting.',
         'training', 'men', 'shoes', SIZES_SHOES, COLORS[:2], False, False, True, None),

        ('Reebok Nano X4', 'nano-x4', reebok, gym_cat,
         2400000, 2000000, 'Reebok Nano X4 — vua CrossFit. Linh hoạt, ổn định, bền với Flexweave+ upper và đế Lift & Run outsole.',
         'training', 'unisex', 'shoes', SIZES_SHOES, COLORS[:3], True, True, False, None),

        # SNEAKERS
        ('Nike Air Force 1 \'07', 'af1-07', nike, sneakers_cat,
         2200000, None, 'Nike Air Force 1 \'07 — classic trắng tinh khôi không bao giờ lỗi mốt. Air-Sole cushioning êm ái, đế cao su bền.',
         'lifestyle', 'unisex', 'shoes', SIZES_SHOES, COLORS, True, False, True, summer_col),

        ('Adidas Stan Smith', 'stan-smith', adidas, sneakers_cat,
         1890000, 1590000, 'Adidas Stan Smith — sneaker lịch sử từ 1973. Da tự nhiên mềm mại, 3 sọc iconic. Phong cách tối giản vĩnh cửu.',
         'lifestyle', 'unisex', 'shoes', SIZES_SHOES, [COLORS[0], COLORS[1]], False, False, True, None),

        ('Converse Chuck Taylor All Star', 'chuck-taylor-classic', converse, sneakers_cat,
         1490000, 1290000, 'Converse Chuck Taylor All Star — canvas gốc bất hủ. Đơn giản, cá tính, phù hợp mọi phong cách.',
         'lifestyle', 'unisex', 'shoes', SIZES_SHOES, COLORS[:5], False, False, True, sale_col),

        ('Vans Old Skool', 'vans-old-skool', vans, sneakers_cat,
         1690000, None, 'Vans Old Skool với Sidestripe kinh điển. Bề mặt canvas + suede, đế Waffle bám.',
         'lifestyle', 'unisex', 'shoes', SIZES_SHOES, COLORS[:4], False, True, False, None),

        ('New Balance 574 Classic', 'nb-574-classic', nb, sneakers_cat,
         2100000, 1790000, 'New Balance 574 — sneaker cổ điển với đế ENCAP thoải mái cả ngày. Phong cách retro được yêu thích.',
         'lifestyle', 'unisex', 'shoes', SIZES_SHOES, COLORS[:4], True, False, True, summer_col),

        ('Puma Suede Classic XXI', 'puma-suede-classic', puma, sneakers_cat,
         1590000, 1350000, 'Puma Suede XXI — biểu tượng streetwear từ năm 1968. Chất suede mềm mịn, đế SoftFoam+ thoải mái.',
         'lifestyle', 'unisex', 'shoes', SIZES_SHOES, COLORS[:4], False, False, False, sale_col),

        ('Under Armour HOVR Phantom 3', 'ua-hovr-phantom-3', ua, sneakers_cat,
         2950000, 2490000, 'UA HOVR Phantom 3 — sneaker thể thao với HOVR foam energy return. Kiểu dáng hiện đại, phong cách cao.',
         'lifestyle', 'unisex', 'shoes', SIZES_SHOES, COLORS[:3], False, True, False, new_col),

        # CLOTHING
        ('Nike Tech Fleece Hoodie', 'nike-tech-fleece-hoodie', nike, hoodie_cat,
         2490000, 1990000, 'Nike Tech Fleece Hoodie — áo hoodie với vải Tech Fleece độc quyền nhẹ, ấm, thoáng khí. Phong cách athleisure hiện đại.',
         'lifestyle', 'unisex', 'clothing', SIZES_CLOTHING, COLORS[:4], True, True, False, summer_col),

        ('Adidas Essentials Hoodie', 'adidas-essentials-hoodie', adidas, hoodie_cat,
         1890000, 1590000, 'Adidas Essentials Hoodie — áo hoodie cotton French Terry thoải mái. Logo 3 sọc trên tay. Lý tưởng mọi hoạt động.',
         'lifestyle', 'unisex', 'clothing', SIZES_CLOTHING, COLORS[:5], False, False, True, None),

        ('Under Armour Rival Fleece Hoodie', 'ua-rival-fleece-hoodie', ua, hoodie_cat,
         1690000, None, 'UA Rival Fleece Hoodie — vải fleece brushed mềm mật, độ bền cao. Chống tĩnh điện, kháng mùi.',
         'training', 'men', 'clothing', SIZES_CLOTHING, COLORS[:3], False, True, False, None),

        # ACCESSORIES
        ('Nike Everyday Cushioned Socks (3-pack)', 'nike-everyday-socks', nike, socks_cat,
         390000, None, 'Nike Everyday Cushioned Socks — bộ 3 đôi với đệm nhẹ tại mũi và gót, vải Dri-FIT thấm mồ hôi. Thiết kế ôm chân.',
         'lifestyle', 'unisex', 'accessories', ['S/M', 'M/L', 'L/XL'], COLORS[:3], False, False, True, None),

        ('Adidas Running Socks (2-pair)', 'adidas-run-socks', adidas, socks_cat,
         290000, 240000, 'Adidas Running Socks 2-pair với AEROREADY công nghệ thấm mồ hôi, đệm gót giảm va chạm.',
         'running', 'unisex', 'accessories', ['S', 'M', 'L'], COLORS[:2], False, False, False, sale_col),

        ('Nike Heritage86 Dri-FIT Cap', 'nike-heritage-cap', nike, cap_cat,
         590000, None, 'Nike Heritage86 Dri-FIT Cap với vải thấm mồ hôi, vành mũ cứng. Dây điều chỉnh sau gáy.',
         'lifestyle', 'unisex', 'accessories', ['One Size'], COLORS[:5], False, True, False, None),

        ('Adidas Running Cap', 'adidas-run-cap', adidas, cap_cat,
         490000, 390000, 'Adidas Running Cap AEROREADY với lưỡi trai cứng, thân thoáng khí. Phù hợp chạy bộ ngoài trời.',
         'running', 'unisex', 'accessories', ['One Size'], COLORS[:4], False, False, True, sale_col),

        ('Nike Brasilia Duffel Bag 9.5', 'nike-brasilia-duffel', nike, bag_cat,
         890000, 750000, 'Nike Brasilia Duffel Bag 9.5 — túi gym 60L với ngăn giày riêng biệt, dây đeo vai êm. Chất liệu polyester bền.',
         'training', 'unisex', 'accessories', ['Standard'], COLORS[:4], True, True, False, new_col),

        ('Adidas Linear Duffel Bag', 'adidas-linear-duffel', adidas, bag_cat,
         790000, None, 'Adidas Linear Duffel Bag 49L — túi thể thao cổ điển với logo 3 sọc. Dây đeo điều chỉnh, nhiều ngăn tiện dụng.',
         'lifestyle', 'unisex', 'accessories', ['Standard'], COLORS[:3], False, False, True, None),

        ('Puma Phase Backpack', 'puma-phase-backpack', puma, bag_cat,
         690000, 580000, 'Puma Phase Backpack 21L — ba lô thể thao nhỏ gọn, phù hợp đi học, tập gym. Nhiều ngăn tiện ích.',
         'lifestyle', 'unisex', 'accessories', ['Standard'], COLORS[:4], False, True, False, sale_col),
    ]

    created_products = []
    for data in products_data:
        try:
            if len(data) == 17:
                p = create_product(*data[:16], image_urls=data[16], warehouse=warehouse)
            else:
                p = create_product(*data, warehouse=warehouse)
            created_products.append(p)
        except Exception as e:
            print(f'  ⚠️ Error creating product {data[0]}: {e}')

    print(f'  ✅ {len(created_products)} products created')
    return created_products


# ── Reviews ───────────────────────────────────────────────────────────────

def seed_reviews(products, customers):
    print('⭐ Creating sample reviews...')
    review_texts = [
        ('Sản phẩm rất tốt!', 'Giày đẹp, đúng size, giao hàng nhanh. Rất hài lòng với chất lượng.'),
        ('Chất lượng tuyệt vời', 'Mang vào rất êm chân, nhẹ. Đây là lần thứ 3 tôi mua sản phẩm này.'),
        ('Xứng đáng với giá tiền', 'Đế giày bám tốt, thiết kế hiện đại. Sẽ giới thiệu cho bạn bè.'),
        ('Hơi chật một chút', 'Sản phẩm đẹp nhưng size hơi nhỏ, nên order size lớn hơn bình thường.'),
        ('Tuyệt vời!', 'Đúng như mô tả, đóng gói cẩn thận. Shop uy tín, sẽ quay lại mua thêm.'),
        ('Giày thể thao tốt', 'Mang chạy bộ sáng rất thoải mái. Độ thoáng khí cũng ổn.'),
    ]
    count = 0
    for product in random.sample(products, min(15, len(products))):
        for customer in random.sample(customers, min(2, len(customers))):
            if not Review.objects.filter(product=product, user=customer).exists():
                title, body = random.choice(review_texts)
                Review.objects.create(
                    product=product,
                    user=customer,
                    rating=random.randint(3, 5),
                    title=title,
                    body=body,
                    is_approved=True,
                    verified_purchase=False,
                )
                count += 1
    print(f'  ✅ {count} reviews created')


# ── Shipping Methods ──────────────────────────────────────────────────────

def seed_shipping():
    print('🚚 Creating shipping methods...')
    methods = [
        ('Giao Hàng Nhanh (GHN)', 'GHN', 30000, 500000, 1, 3),
        ('Giao Hàng Tiết Kiệm (GHTK)', 'GHTK', 20000, 500000, 3, 5),
        ('J&T Express', 'J&T', 25000, 500000, 2, 4),
        ('Giao Hàng Hỏa Tốc', 'GHN Express', 60000, 1000000, 0, 1),
    ]
    for name, carrier, price, free_threshold, min_days, max_days in methods:
        ShippingMethod.objects.get_or_create(
            name=name,
            defaults={
                'carrier': carrier, 'price': price, 'free_threshold': free_threshold,
                'estimated_days_min': min_days, 'estimated_days_max': max_days, 'is_active': True
            }
        )
    print('  ✅ Shipping methods created')


# ── Coupons ───────────────────────────────────────────────────────────────

def seed_coupons():
    print('🎁 Creating coupons...')
    now = timezone.now()
    coupons = [
        ('WELCOME10', 'Chào mừng thành viên mới', 'percent', 10, 200000, None, now - timedelta(days=1), now + timedelta(days=365)),
        ('SALE20', 'Giảm 20% cuối năm', 'percent', 20, 500000, 500000, now - timedelta(days=1), now + timedelta(days=30)),
        ('FREESHIP', 'Miễn phí vận chuyển', 'free_shipping', 0, 300000, None, now - timedelta(days=1), now + timedelta(days=60)),
        ('GIAY100K', 'Giảm 100,000đ', 'fixed', 100000, 800000, None, now - timedelta(days=1), now + timedelta(days=90)),
        ('FLASHSALE', 'Flash Sale 30%', 'percent', 30, 1000000, 300000, now - timedelta(days=1), now + timedelta(days=7)),
    ]
    for code, name, dtype, value, min_order, max_discount, start, end in coupons:
        Coupon.objects.get_or_create(
            code=code,
            defaults={
                'name': name, 'discount_type': dtype, 'discount_value': value,
                'min_order_value': min_order, 'max_discount_amount': max_discount,
                'start_date': start, 'end_date': end, 'is_active': True,
                'usage_limit': 1000, 'per_user_limit': 1,
            }
        )
    print('  ✅ Coupons created')


# ── CMS Content ───────────────────────────────────────────────────────────

def seed_cms():
    print('📄 Creating CMS content...')

    # Testimonials
    testimonials = [
        ('Nguyễn Hoàng Nam', 'VĐV Marathon', 5, 'SportX là nơi tôi tin tưởng nhất khi mua giày chạy bộ. Sản phẩm chính hãng, giao hàng nhanh và đội ngũ tư vấn nhiệt tình.'),
        ('Trần Thị Minh', 'Huấn luyện viên Fitness', 5, 'Tôi đã mua nhiều đôi giày ở SportX và chưa bao giờ thất vọng. Chất lượng đỉnh, giá tốt.'),
        ('Lê Quang Huy', 'Cầu thủ bóng đá phong trào', 5, 'Giày bóng đá Nike Mercurial mua ở SportX chuẩn 100%, bám sân tốt, thi đấu rất tin tưởng.'),
        ('Phạm Thu Hà', 'Runner', 4, 'Chất lượng sản phẩm tốt, thỉnh thoảng có ưu đãi rất hấp dẫn. Sẽ tiếp tục ủng hộ SportX!'),
    ]
    for name, pos, rating, body in testimonials:
        Testimonial.objects.get_or_create(
            name=name,
            defaults={'position': pos, 'rating': rating, 'body': body, 'is_active': True}
        )

    # Static pages
    pages = [
        ('Về Chúng Tôi', 've-chung-toi', '# Về SportX Store\n\nSportX Store là cửa hàng thể thao hàng đầu Việt Nam với hơn 1000+ sản phẩm từ các thương hiệu nổi tiếng thế giới như Nike, Adidas, Puma...\n\nChúng tôi cam kết:\n- **100% hàng chính hãng**\n- Giao hàng toàn quốc trong 2-5 ngày\n- Đổi trả dễ dàng trong 30 ngày\n- Tư vấn chuyên nghiệp 24/7'),
        ('Chính Sách Vận Chuyển', 'chinh-sach-van-chuyen', '# Chính Sách Vận Chuyển\n\n## Thời gian giao hàng\n- **Nội thành Hà Nội, TP.HCM**: 1-2 ngày làm việc\n- **Các tỉnh thành khác**: 3-5 ngày làm việc\n\n## Phí vận chuyển\n- **Miễn phí** cho đơn hàng từ 500,000đ\n- Đơn dưới 500,000đ: 20,000đ - 30,000đ\n\n## Đối tác vận chuyển\nGHN, GHTK, J&T Express'),
        ('Chính Sách Đổi Trả', 'chinh-sach-doi-tra', '# Chính Sách Đổi Trả\n\n## Điều kiện đổi trả\n- Trong vòng **30 ngày** kể từ ngày nhận hàng\n- Sản phẩm còn nguyên hộp, chưa qua sử dụng\n- Có hóa đơn mua hàng\n\n## Quy trình đổi trả\n1. Liên hệ CSKH qua hotline 1800-xxxx\n2. Gửi sản phẩm về địa chỉ kho của SportX\n3. Nhận sản phẩm mới hoặc hoàn tiền trong 3-5 ngày'),
        ('Câu Hỏi Thường Gặp', 'cau-hoi-thuong-gap', '# Câu Hỏi Thường Gặp\n\n**Q: Làm sao biết sản phẩm có phải hàng chính hãng?**\nA: SportX cam kết 100% hàng chính hãng. Mỗi sản phẩm đều có tem chính hãng và hóa đơn VAT.\n\n**Q: Size giày nên chọn như thế nào?**\nA: Tham khảo bảng size của từng thương hiệu trên trang sản phẩm. Nên chọn lớn hơn size thường đi 0.5cm.\n\n**Q: Có thể đổi trả không?**\nA: Có, trong vòng 30 ngày với điều kiện sản phẩm chưa qua sử dụng.'),
    ]
    for title, slug, content in pages:
        StaticPage.objects.get_or_create(slug=slug, defaults={'title': title, 'content': content, 'is_active': True})

    # Site settings
    settings_data = [
        ('site_name', 'SportX Store'),
        ('site_phone', '1800-xxxx'),
        ('site_email', 'support@sportxstore.com'),
        ('site_address', '123 Nguyễn Du, Quận 1, TP.HCM'),
        ('free_shipping_threshold', '500000'),
        ('facebook_url', 'https://facebook.com/sportxstore'),
        ('instagram_url', 'https://instagram.com/sportxstore'),
    ]
    for key, value in settings_data:
        SiteSetting.objects.get_or_create(key=key, defaults={'value': value})

    print('  ✅ CMS content created')


# ── Main ──────────────────────────────────────────────────────────────────

def run():
    admin, customers = seed_users()
    category_map, brand_map, collection_map = seed_catalog()
    warehouse = seed_warehouse()
    products = seed_products(category_map, brand_map, collection_map, warehouse)
    seed_reviews(products, customers)
    seed_shipping()
    seed_coupons()
    seed_cms()

    print('')
    print('=' * 50)
    print('✅ SportX Store seeding complete!')
    print('=' * 50)
    print(f'  Admin: admin@sportx.com / Admin@12345')
    print(f'  Customer: nguyen.van.a@gmail.com / Customer@123')
    print(f'  Products: {len(products)} created')
    print(f'  Coupons: WELCOME10, SALE20, FREESHIP, GIAY100K, FLASHSALE')
    print('=' * 50)


if __name__ == '__main__':
    run()
