import os
import sys
import django
import random
import re

# Setup django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.local')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
django.setup()

from django.core.files import File
from apps.catalog.models import Category, Brand
from apps.products.models import Product, ProductImage, ProductVariant
from apps.inventory.models import Warehouse, Stock

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

media_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'media', 'products')
files = os.listdir(media_dir)

# Pattern to detect django hash duplicates (e.g. _aBcDeF1.jpg)
django_hash_pattern = re.compile(r'_[a-zA-Z0-9]{7}\.(jpg|jpeg|png|webp)$', re.IGNORECASE)

user_files = []
for f in files:
    # Filter out generated seeds and old seeds
    if f.startswith(('gen', 'nike_', 'wc_', 'mc_', 'ms_', 'ws_', 'w_set_', 'mens_set', 'womens_set', 'Phantom', 'Giày', 'media__')):
        continue
    # Filter out files that look like django duplicate hashes
    if django_hash_pattern.search(f):
        continue
    # Only images
    if not f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')):
        continue
    if f.startswith(('z', 'Áo', 'Quần', 'phantom')):
        user_files.append(f)

print(f"=== Đang nạp {len(user_files)} sản phẩm thật từ User ===")

nike, _ = Brand.objects.get_or_create(slug='nike', defaults={'name': 'Nike'})
cat_clothing, _ = Category.objects.get_or_create(slug='quan-ao-the-thao', defaults={'name': 'Quần Áo Thể Thao'})
warehouse = Warehouse.objects.first()
sizes = ['S', 'M', 'L', 'XL']

added_count = 0

for idx, f in enumerate(user_files):
    # Parse name from file
    base_name = os.path.splitext(f)[0]
    
    # Heuristics for gender and sport
    gender = 'women' if 'nữ' in base_name.lower() else 'men'
    
    sport_type = 'lifestyle'
    if 'bóng đá' in base_name.lower() or 'football' in base_name.lower():
        sport_type = 'football'
    elif 'chạy bộ' in base_name.lower() or 'run' in base_name.lower():
        sport_type = 'running'
    elif 'gym' in base_name.lower() or 'tập' in base_name.lower():
        sport_type = 'gym'
    
    if base_name.startswith('z7'):
        display_name = f"Sản Phẩm Thể Thao Nike Bổ Sung #{idx+1}"
    else:
        # User named the file nicely
        display_name = base_name.replace(' - Sao chép', '')
        
    slug = f"user-added-{random.randint(1000, 9999)}-{idx}"
    
    product, created = Product.objects.get_or_create(
        slug=slug,
        defaults={
            'name': display_name,
            'sku_prefix': f"NKUSER-{idx+1:03d}",
            'brand': nike,
            'category': cat_clothing,
            'description': f"Sản phẩm {display_name} chính hãng tuyệt đẹp.",
            'short_description': f"Sản phẩm do admin thêm.",
            'base_price': random.randint(800, 2500) * 1000,
            'gender': gender,
            'product_type': 'clothing',
            'sport_type': sport_type,
            'is_active': True,
        }
    )
    
    if created:
        # Attach image
        file_path = os.path.join(media_dir, f)
        with open(file_path, 'rb') as fp:
            img = ProductImage(product=product, order=0, is_primary=True)
            img.image.save(f, File(fp), save=True)
            
        # Variants
        for sz in sizes:
            var, _ = ProductVariant.objects.get_or_create(
                product=product, sku=f"{product.sku_prefix}-{sz}",
                defaults={'size': sz, 'color': 'Original', 'is_active': True}
            )
            Stock.objects.get_or_create(
                variant=var, warehouse=warehouse,
                defaults={'quantity': random.randint(15, 50)}
            )
        added_count += 1
        print(f"[+] Đã thêm sản phẩm: {display_name}")

print(f"\nHOÀN THÀNH! Đã upload thành công {added_count} sản phẩm do User tự tay mang vào!")
