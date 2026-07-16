import os
import sys
import django
import re

# Setup django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.local')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
django.setup()

from apps.products.models import Product, ProductImage

# Ensure console supports utf-8
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

print("=== Dang xoa cac san pham co hinh anh thi giac giong nhau ===")

# Danh sách các tiền tố ảnh (tên file gốc)
unique_image_bases = set()
deleted_count = 0

all_products = Product.objects.all().order_by('id')

for product in all_products:
    primary_image = ProductImage.objects.filter(product=product, is_primary=True).first()
    if primary_image and primary_image.image:
        # Django file name looks like "products/ws_red_A12Bcd.png" or "products/ws_red.png"
        full_name = primary_image.image.name
        base_name = os.path.basename(full_name) # "ws_red_A12Bcd.png"
        
        # Bỏ đi phần hash do Django tự thêm dính bằng underscore ở cuối
        # Ví dụ: "ws_red_1234abcd.png" -> "ws_red"
        # Hoặc dùng regex để extract clean base filename
        match = re.match(r'^(.*?)_[a-zA-Z0-9]{7}\.\w+$', base_name)
        if match:
            clean_base = match.group(1)
        else:
            # Thuần "ws_red.png"
            clean_base = os.path.splitext(base_name)[0]
            
        # Thêm một chút cẩn thận nếu clean_base vẫn còn hậu tố lạ thì tách lần nữa
        clean_base = re.sub(r'_[a-zA-Z0-9]{7}$', '', clean_base)
        
        if clean_base in unique_image_bases:
            print(f"[-] Xoa san pham trung thi giac {product.name} (Hinh: {clean_base})")
            product.delete()
            deleted_count += 1
        else:
            unique_image_bases.add(clean_base)

print(f"\nHOAN THANH: Đã giữ lại {len(unique_image_bases)} sản phẩm có ảnh độc nhất, và đã xoá {deleted_count} sản phẩm bị lặp hình!")
