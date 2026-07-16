#!/usr/bin/env python
"""
Script thêm sản phẩm giày Nike thật với ảnh thật từ thư mục media/products/
Chạy: python scripts/seed_real_products.py (từ thư mục backend/)
"""
import os
import sys
import django

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.local')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
django.setup()

from django.core.files import File
from apps.catalog.models import Category, Brand
from apps.products.models import Product, ProductImage, ProductVariant
from apps.inventory.models import Warehouse, Stock

MEDIA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'media', 'products')

print("=== Bat dau them san pham Nike tu anh that ===")

# Lay hoac tao Brand Nike
nike, _ = Brand.objects.get_or_create(
    slug='nike',
    defaults={'name': 'Nike', 'description': 'Just Do It - Thuong hieu the thao so 1 the gioi'}
)

# Lay hoac tao Category
cat_football, _ = Category.objects.get_or_create(
    slug='giay-bong-da',
    defaults={'name': 'Giay Bong Da', 'description': 'Giay bong da chuyen dung san co nhan tao va san co tu nhien'}
)

# Lay warehouse
warehouse = Warehouse.objects.first()
if not warehouse:
    warehouse = Warehouse.objects.create(name='Kho chinh', is_active=True)

def attach_images(product, image_filenames):
    """Gan anh vao san pham tu danh sach ten file."""
    ProductImage.objects.filter(product=product).delete()
    for i, fname in enumerate(image_filenames):
        fpath = os.path.join(MEDIA_DIR, fname)
        if not os.path.exists(fpath):
            print(f"  [!] Khong tim thay file: {fname}")
            continue
        with open(fpath, 'rb') as f:
            img = ProductImage(
                product=product,
                order=i,
                is_primary=(i == 0),
                alt_text=f"{product.name} - anh {i+1}"
            )
            img.image.save(fname, File(f), save=True)
        print(f"  [ok] Da gan anh: {fname}")

def create_variants(product, sizes, price, sku_prefix_local):
    """Tao bien the size cho san pham."""
    ProductVariant.objects.filter(product=product).delete()
    for size in sizes:
        sku = f"{sku_prefix_local}-{size}"
        var, created = ProductVariant.objects.get_or_create(
            product=product, sku=sku,
            defaults={'size': str(size), 'color': '', 'price_override': price, 'is_active': True}
        )
        Stock.objects.get_or_create(
            variant=var, warehouse=warehouse,
            defaults={'quantity': 20, 'reserved_quantity': 0, 'low_stock_threshold': 5}
        )

# ─────────────────────────────────────────────────────────────────────────────
# SAN PHAM 1: Nike Phantom GX1 Pro TF (Vang Neon / Den Do)
# ─────────────────────────────────────────────────────────────────────────────
print("\n[1] Nike Phantom GX1 Pro TF")
p1, created = Product.objects.get_or_create(
    slug='nike-phantom-gx1-pro-tf',
    defaults={
        'name': 'Nike Phantom GX1 Pro TF',
        'sku_prefix': 'NK-PGX1-TF',
        'brand': nike,
        'category': cat_football,
        'description': (
            'Nike Phantom GX1 Pro TF - Giay bong da san co nhan tao cap cao. '
            'Thiet ke voi cong nghe Ghost Lace (day giay an ben trong) cho dien tich tiep xuc bong toi da. '
            'De TF voi cac chot cao su ngan cung cap bam dinh xuat sac tren san co nhan tao va san cung.'
        ),
        'short_description': 'Giay bong da san co nhan tao - Cong nghe Ghost Lace doc dao',
        'base_price': 1850000,
        'sale_price': 1490000,
        'gender': 'men',
        'sport_type': 'football',
        'product_type': 'shoes',
        'is_active': True,
        'is_featured': True,
        'is_new_arrival': True,
        'is_best_seller': False,
        'is_on_sale': True,
    }
)
if not created:
    print("  (Da ton tai, cap nhat lai anh)")
attach_images(p1, [
    'Phantom gx1 pro.jpg',
    'Phantom gx1 pro (2).jpg',
    'Phantom gx1 pro (3).jpg',
])
create_variants(p1, [39, 40, 41, 42, 43, 44], 1490000, 'NK-PGX1-TF')
print(f"  -> Hoan thanh: {p1.name}")

# ─────────────────────────────────────────────────────────────────────────────
# SAN PHAM 2: Nike Phantom GX2 Pro TF Xanh Duong
# ─────────────────────────────────────────────────────────────────────────────
print("\n[2] Nike Phantom GX2 Pro TF - Xanh Duong")
p2, created = Product.objects.get_or_create(
    slug='nike-phantom-gx2-pro-tf-xanh',
    defaults={
        'name': 'Nike Phantom GX2 Pro TF Xanh Duong',
        'sku_prefix': 'NK-PGX2-TF-BL',
        'brand': nike,
        'category': cat_football,
        'description': (
            'Nike Phantom GX2 Pro TF mau xanh duong noi bat. '
            'The he thu hai cua dong Phantom GX voi nhieu cai tien vuot troi. '
            'Mu giay Flyknit sieu nhe, ket hop de TF bam chat san nhan tao. '
            'Dai ly chinh hang, bao gom hop va phu kien day du.'
        ),
        'short_description': 'Phantom GX2 Pro TF mau xanh duong - hang chinh hang',
        'base_price': 2200000,
        'sale_price': 1790000,
        'gender': 'men',
        'sport_type': 'football',
        'product_type': 'shoes',
        'is_active': True,
        'is_featured': True,
        'is_new_arrival': True,
        'is_best_seller': True,
        'is_on_sale': True,
    }
)
if not created:
    print("  (Da ton tai, cap nhat lai anh)")
attach_images(p2, [
    'Phantom gx2 Pro 2.jpg',
    'Phantom gx2 Pro 3.jpg',
    'Phantom gx2 Pro 4.jpg',
    'Phantom gx2 Pro 5.jpg',
    'Phantom gx2 Pro 6.jpg',
    'phantom gx2 pro.jpg',
])
create_variants(p2, [39, 40, 41, 42, 43, 44, 45], 1790000, 'NK-PGX2-TF-BL')
print(f"  -> Hoan thanh: {p2.name}")

# ─────────────────────────────────────────────────────────────────────────────
# SAN PHAM 3: Nike Mercurial Vapor 16 Pro TF Xanh Trang
# ─────────────────────────────────────────────────────────────────────────────
print("\n[3] Nike Mercurial Vapor 16 Pro TF - Xanh/Trang")
p3, created = Product.objects.get_or_create(
    slug='nike-mercurial-vapor-16-pro-tf-xanh-trang',
    defaults={
        'name': 'Nike Mercurial Vapor 16 Pro TF',
        'sku_prefix': 'NK-MV16-TF-BW',
        'brand': nike,
        'category': cat_football,
        'description': (
            'Nike Mercurial Vapor 16 Pro TF - Dong giay toc do hang dau cua Nike. '
            'Thiet ke sieu nhe giup tang toc toi da, de Turbospeed TF voi 84 chot cao su '
            'tao luc bam manh me tren moi loai san nhan tao. '
            'Mau xanh/trang chinh hang, san kho so luong co han.'
        ),
        'short_description': 'Mercurial Vapor 16 Pro TF - Giay toc do san nhan tao',
        'base_price': 2500000,
        'sale_price': None,
        'gender': 'men',
        'sport_type': 'football',
        'product_type': 'shoes',
        'is_active': True,
        'is_featured': True,
        'is_new_arrival': True,
        'is_best_seller': False,
        'is_on_sale': False,
    }
)
if not created:
    print("  (Da ton tai, cap nhat lai anh)")
attach_images(p3, [
    'z7728689462139_121232923566af7ef71704ab00ddc325.jpg',
    'z7728689469906_c71336aa7aff3e9ae8aaae85a5f4ce81.jpg',
    'z7728689470634_f37cc95f983af7745614ddd47753ebd5.jpg',
])
create_variants(p3, [39, 40, 41, 42, 43, 44], 2500000, 'NK-MV16-TF-BW')
print(f"  -> Hoan thanh: {p3.name}")

# ─────────────────────────────────────────────────────────────────────────────
# SAN PHAM 4: Nike Mercurial Vapor TF Den
# ─────────────────────────────────────────────────────────────────────────────
print("\n[4] Nike Mercurial Vapor TF - Den")
p4, created = Product.objects.get_or_create(
    slug='nike-mercurial-vapor-tf-den',
    defaults={
        'name': 'Nike Mercurial Vapor TF Den Huyen Bi',
        'sku_prefix': 'NK-MV-TF-BK',
        'brand': nike,
        'category': cat_football,
        'description': (
            'Nike Mercurial Vapor TF phien ban den - Shadow Pack. '
            'Thiet ke all-black cuc ky khong gian, phu hop ca san bong va phong cach hang ngay. '
            'De gai ngan bam san nhan tao, boc thu toc de ben tren.'
        ),
        'short_description': 'Mercurial Vapor TF Den - Shadow Pack doc dao',
        'base_price': 2100000,
        'sale_price': 1750000,
        'gender': 'men',
        'sport_type': 'football',
        'product_type': 'shoes',
        'is_active': True,
        'is_featured': False,
        'is_new_arrival': False,
        'is_best_seller': True,
        'is_on_sale': True,
    }
)
if not created:
    print("  (Da ton tai, cap nhat lai anh)")
attach_images(p4, [
    'z7728689475032_0c2ff1fe6dae47cad92daf3d8bbd60d5.jpg',
    'z7728689489156_76388a2d9b486ddb8110da5291b33eb2.jpg',
    'z7728689495205_6b9ce911a47e9a391f7813b024e3a482.jpg',
])
create_variants(p4, [39, 40, 41, 42, 43, 44], 1750000, 'NK-MV-TF-BK')
print(f"  -> Hoan thanh: {p4.name}")

# ─────────────────────────────────────────────────────────────────────────────
# SAN PHAM 5: Nike Mercurial Vapor TF Vang Neon
# ─────────────────────────────────────────────────────────────────────────────
print("\n[5] Nike Mercurial Vapor TF - Vang Neon")
p5, created = Product.objects.get_or_create(
    slug='nike-mercurial-vapor-tf-vang-neon',
    defaults={
        'name': 'Nike Mercurial Vapor TF Air Zoom Vang',
        'sku_prefix': 'NK-MV-TF-YL',
        'brand': nike,
        'category': cat_football,
        'description': (
            'Nike Mercurial Vapor Air Zoom TF mau xanh neon doc dao. '
            'Tich hop cong nghe Air Zoom Unit o phan truoc ban chan cho cam giac bung no toc do. '
            'Mau vang/neon lap lanh noi bat tren san, chinh hang Nike.'
        ),
        'short_description': 'Mercurial Vapor Air Zoom TF - Vang Neon xuat hien',
        'base_price': 2800000,
        'sale_price': 2290000,
        'gender': 'men',
        'sport_type': 'football',
        'product_type': 'shoes',
        'is_active': True,
        'is_featured': True,
        'is_new_arrival': True,
        'is_best_seller': False,
        'is_on_sale': True,
    }
)
if not created:
    print("  (Da ton tai, cap nhat lai anh)")
attach_images(p5, [
    'z7728689499546_2fb13d7ec1aaa6bf5c141091a9d13d27.jpg',
    'z7728689500453_7ed76a02276aea572b7d2400b2a12b6e.jpg',
    'z7728689509577_f338910e37e2e1058dcfc51ed6eeba34.jpg',
    'z7728689512398_f11b4c4d300b2bfaf0e0ae0a7cedf224.jpg',
])
create_variants(p5, [39, 40, 41, 42, 43, 44], 2290000, 'NK-MV-TF-YL')
print(f"  -> Hoan thanh: {p5.name}")

# ─────────────────────────────────────────────────────────────────────────────
# SAN PHAM 6: Nike Zoom Mercurial TF Trang/Xanh
# ─────────────────────────────────────────────────────────────────────────────
print("\n[6] Nike Zoom Mercurial TF - Trang/Xanh")
p6, created = Product.objects.get_or_create(
    slug='nike-zoom-mercurial-tf-trang-xanh',
    defaults={
        'name': 'Nike Zoom Mercurial TF Trang Xanh',
        'sku_prefix': 'NK-ZM-TF-WB',
        'brand': nike,
        'category': cat_football,
        'description': (
            'Nike Zoom Mercurial TF phien ban trang phoi xanh duong tuoi mat. '
            'Mu giay kni co gian giup om chan tu nhien, long trong sieu nhe. '
            'Phu hop ca thi dau va tap luyen tren san nhan tao.'
        ),
        'short_description': 'Zoom Mercurial TF Trang/Xanh - phu hop tap luyen hang ngay',
        'base_price': 1950000,
        'sale_price': None,
        'gender': 'men',
        'sport_type': 'football',
        'product_type': 'shoes',
        'is_active': True,
        'is_featured': False,
        'is_new_arrival': True,
        'is_best_seller': False,
        'is_on_sale': False,
    }
)
if not created:
    print("  (Da ton tai, cap nhat lai anh)")
attach_images(p6, [
    'z7728703372847_10ec38082666b54c1428031319802d42.jpg',
    'z7728703379838_6b44fb13c8fc13f0fcd9fdf42b233541.jpg',
    'z7728703392977_5e0b82df54ae9e265ce04aa8948c777b.jpg',
])
create_variants(p6, [39, 40, 41, 42, 43, 44], 1950000, 'NK-ZM-TF-WB')
print(f"  -> Hoan thanh: {p6.name}")

# ─────────────────────────────────────────────────────────────────────────────
# SAN PHAM 7: Nike Premier 3 TF Trang/Xanh/Hong
# ─────────────────────────────────────────────────────────────────────────────
print("\n[7] Nike Premier 3 TF - Trang/Hong")
p7, created = Product.objects.get_or_create(
    slug='nike-premier-3-tf-trang-hong',
    defaults={
        'name': 'Nike Premier 3 TF Trang Hong',
        'sku_prefix': 'NK-PM3-TF-PK',
        'brand': nike,
        'category': cat_football,
        'description': (
            'Nike Premier 3 TF - Dong giay bong da da nang voi chat lieu da tong hop cao cap. '
            'Duong may noi tang cam giac bong chinh xac, de TF bam chat san nhan tao. '
            'Mau trang phoi xanh va hong noi bat, thiet ke thanh lich.'
        ),
        'short_description': 'Premier 3 TF - Chat lieu da cao cap, bam san tot',
        'base_price': 1650000,
        'sale_price': 1390000,
        'gender': 'men',
        'sport_type': 'football',
        'product_type': 'shoes',
        'is_active': True,
        'is_featured': False,
        'is_new_arrival': False,
        'is_best_seller': True,
        'is_on_sale': True,
    }
)
if not created:
    print("  (Da ton tai, cap nhat lai anh)")
attach_images(p7, [
    'z7728732751342_c4a79f0d5cf4cdfccc93735e5f9298c7.jpg',
    'z7728703393267_c555e281cc8d3a1ce8af7b268fa587c2.jpg',
    'z7728703398404_e4645bac8411d9fb713a6f2f42e8e812.jpg',
])
create_variants(p7, [39, 40, 41, 42, 43, 44], 1390000, 'NK-PM3-TF-PK')
print(f"  -> Hoan thanh: {p7.name}")

# ─────────────────────────────────────────────────────────────────────────────
# SAN PHAM 8: Nike Premier 3 TF Den/Xanh Nhat
# ─────────────────────────────────────────────────────────────────────────────
print("\n[8] Nike Premier 3 TF - Den/Xanh Nhat")
p8, created = Product.objects.get_or_create(
    slug='nike-premier-3-tf-den-xanh',
    defaults={
        'name': 'Nike Premier 3 TF Den Xanh Nhat',
        'sku_prefix': 'NK-PM3-TF-BG',
        'brand': nike,
        'category': cat_football,
        'description': (
            'Nike Premier 3 TF phien ban den phoi xanh nhat sang trong. '
            'Day giay giu chat, trong cung cap mo hinh bia duoc nang cao, '
            'phoi mau den-xanh nhat thanh lich phu hop ca san bong thi dau va mac di choi.'
        ),
        'short_description': 'Premier 3 TF Den/Xanh - thanh lich ca san bong lan pho',
        'base_price': 1650000,
        'sale_price': None,
        'gender': 'men',
        'sport_type': 'football',
        'product_type': 'shoes',
        'is_active': True,
        'is_featured': False,
        'is_new_arrival': False,
        'is_best_seller': False,
        'is_on_sale': False,
    }
)
if not created:
    print("  (Da ton tai, cap nhat lai anh)")
attach_images(p8, [
    'z7728732761658_135d7b4857acd65833c1353a664ed8c0.jpg',
    'z7728732765532_136313db900e1ca4e4162b81bd31ba1f.jpg',
    'z7728703406048_8f8c1ecc2136f6fde1d22d03094ce154.jpg',
    'z7728703409050_bd209870c56bd248a76789e5517de0a4.jpg',
])
create_variants(p8, [39, 40, 41, 42, 43, 44], 1650000, 'NK-PM3-TF-BG')
print(f"  -> Hoan thanh: {p8.name}")

# ─────────────────────────────────────────────────────────────────────────────
# SAN PHAM 9: Nike Mercurial Vapor TF Xanh Mint/Hong
# ─────────────────────────────────────────────────────────────────────────────
print("\n[9] Nike Mercurial Vapor Elite TF - Xanh Mint/Hong")
p9, created = Product.objects.get_or_create(
    slug='nike-mercurial-vapor-elite-tf-mint-hong',
    defaults={
        'name': 'Nike Mercurial Vapor Elite TF Xanh Mint Hong',
        'sku_prefix': 'NK-MVE-TF-MH',
        'brand': nike,
        'category': cat_football,
        'description': (
            'Nike Mercurial Vapor Elite TF phien ban dac biet mau xanh mint phoi hong fuchsia. '
            'Dong giay dinh cao cua Nike Mercurial, voi cong nghe Flyknit dat cao cap '
            'va he thong de Turbospeed TF. Mau sac doc dao, gioi han so luong.'
        ),
        'short_description': 'Mercurial Vapor Elite TF - Xanh Mint/Hong gioi han',
        'base_price': 3200000,
        'sale_price': 2790000,
        'gender': 'men',
        'sport_type': 'football',
        'product_type': 'shoes',
        'is_active': True,
        'is_featured': True,
        'is_new_arrival': True,
        'is_best_seller': False,
        'is_on_sale': True,
    }
)
if not created:
    print("  (Da ton tai, cap nhat lai anh)")
attach_images(p9, [
    'z7728689489156_76388a2d9b486ddb8110da5291b33eb2.jpg',
])
create_variants(p9, [39, 40, 41, 42, 43, 44], 2790000, 'NK-MVE-TF-MH')
print(f"  -> Hoan thanh: {p9.name}")

print("\n" + "="*50)
print("HOAN THANH! Da them 9 san pham Nike bong da vao he thong.")
print("Truy cap http://localhost:8000/admin de kiem tra.")
print("="*50)
