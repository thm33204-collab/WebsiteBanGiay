import os
import sys
import django

# Setup django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.local')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
django.setup()

from apps.products.models import Product, ProductImage

# Ensure console supports utf-8
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

print("=== Dang xoa cac san pham trung hinh anh ===")

# Giữ lại danh sách các image_name đã duyệt qua
seen_images = set()

# Chúng ta lấy tất cả sản phẩm
all_products = Product.objects.all().order_by('id')
deleted_count = 0

for product in all_products:
    # Lấy ảnh đại diện của sản phẩm
    primary_image = ProductImage.objects.filter(product=product, is_primary=True).first()
    
    if primary_image and primary_image.image:
        image_name = primary_image.image.name
        
        # Nếu ảnh tên này đã được dùng cho 1 sản phẩm trước đó
        if image_name in seen_images:
            print(f"[-] Xoa san pham {product.name} vi trung anh: {image_name}")
            product.delete()
            deleted_count += 1
        else:
            # Ghi nhận ảnh
            seen_images.add(image_name)
    else:
        # Nếu không có ảnh, để cho an toàn ta sẽ giữ lại hoặc xoá tuỳ thuộc (tạm thời xoá nếu ko có ảnh)
        # print(f"[*] Xoa san pham khong co anh: {product.name}")
        # product.delete()
        # deleted_count += 1
        pass

print(f"\nHOAN THANH: Đã xoá {deleted_count} sản phẩm bị lặp ảnh! Số lượng ảnh duy nhất giữ lại: {len(seen_images)}")
