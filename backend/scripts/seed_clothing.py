import os
import sys
import django

# Setup django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.local')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
django.setup()

from django.core.files import File
from apps.catalog.models import Category, Brand
from apps.products.models import Product, ProductImage, ProductVariant
from apps.inventory.models import Warehouse, Stock

# Ensure console supports utf-8
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

print("=== Bat dau them san pham Quan Ao Nike ===")

nike, _ = Brand.objects.get_or_create(slug='nike', defaults={'name': 'Nike'})

cat_clothing, _ = Category.objects.get_or_create(
    slug='quan-ao-the-thao',
    defaults={'name': 'Quần Áo Thể Thao', 'description': 'Quần áo thể thao chính hãng'}
)

warehouse = Warehouse.objects.first()
if not warehouse:
    warehouse = Warehouse.objects.create(name='Kho chính', is_active=True)

clothing_items = [
    {
        'name': 'Áo Thun Thể Thao Nike Dri-FIT Trắng',
        'slug': 'ao-thun-the-thao-nike-drifit-trang',
        'sku_prefix': 'NK-TSHIRT-WT',
        'filename': 'nike_tshirt_white.png',
        'price': 890000,
        'sizes': ['S', 'M', 'L', 'XL'],
        'desc': 'Áo thun thể thao Nike Dri-FIT màu trắng. Công nghệ thấm hút mồ hôi siêu tốt, chất liệu thoáng mát. Thiết kế đơn giản sang trọng với logo swoosh trước ngực.'
    },
    {
        'name': 'Áo Khoác Hoodie Nike Sportswear Đen',
        'slug': 'ao-khoac-hoodie-nike-sportswear-den',
        'sku_prefix': 'NK-HOODIE-BK',
        'filename': 'nike_hoodie_black.png',
        'price': 1690000,
        'sizes': ['S', 'M', 'L', 'XL', 'XXL'],
        'desc': 'Áo khoác hoodie nỉ Nike Sportswear màu đen cá tính. Mềm mại, giữ ấm tốt, có phong cách thể thao pha lẫn streetstyle năng động.'
    },
    {
        'name': 'Quần Thể Thao Nike Running Shorts Xám',
        'slug': 'quan-the-thao-nike-running-shorts-xam',
        'sku_prefix': 'NK-SHORTS-GR',
        'filename': 'nike_shorts_grey.png',
        'price': 750000,
        'sizes': ['M', 'L', 'XL'],
        'desc': 'Quần đùi chạy bộ Nike Running Shorts màu xám siêu nhẹ. Thiết kế rộng rãi cho bước đà linh hoạt, có túi nhỏ tiện dụng và chun eo co giãn.'
    }
]

media_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'media', 'products')

for item in clothing_items:
    file_path = os.path.join(media_dir, item['filename'])
    if not os.path.exists(file_path):
        print(f"[!] Khong tim thay anh cho {item['name']}: {item['filename']}")
        continue

    product, created = Product.objects.get_or_create(
        slug=item['slug'],
        defaults={
            'name': item['name'],
            'sku_prefix': item['sku_prefix'],
            'brand': nike,
            'category': cat_clothing,
            'description': item['desc'],
            'short_description': item['name'],
            'base_price': item['price'],
            'sale_price': None,
            'gender': 'men',
            'product_type': 'clothing',
            'is_active': True,
            'is_new_arrival': True,
        }
    )
    
    if created:
        print(f"[+] Tao san pham moi: {item['name']}")
    else:
        print(f"[*] San pham da ton tai, cap nhat anh: {item['name']}")
    
    # Update image
    ProductImage.objects.filter(product=product).delete()
    with open(file_path, 'rb') as f:
        img = ProductImage(product=product, order=0, is_primary=True, alt_text=item['name'])
        img.image.save(item['filename'], File(f), save=True)

    # Update variants
    ProductVariant.objects.filter(product=product).delete()
    for size in item['sizes']:
        var, _ = ProductVariant.objects.get_or_create(
            product=product, sku=f"{item['sku_prefix']}-{size}",
            defaults={'size': size, 'color': '', 'price_override': item['price'], 'is_active': True}
        )
        Stock.objects.get_or_create(
            variant=var, warehouse=warehouse,
            defaults={'quantity': 30, 'reserved_quantity': 0, 'low_stock_threshold': 5}
        )
    
print("HOAN THANH: Da them quan ao Nike!")
