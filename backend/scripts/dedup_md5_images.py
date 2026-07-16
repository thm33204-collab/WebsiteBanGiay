import os
import sys
import django
import hashlib

# Setup django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.local')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
django.setup()

from apps.products.models import Product, ProductImage

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

print("=== Đang quét và ĐỒNG NHẤT SẢN PHẨM dựa trên MÃ BĂM HÌNH ẢNH (MD5) ===")

def get_md5(file_path):
    if not os.path.exists(file_path):
        return None
    hash_md5 = hashlib.md5()
    try:
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    except Exception:
        return None

seen_hashes = set()
duplicates_removed = 0

all_products = Product.objects.all().order_by('id')
media_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) # points to backend

for product in all_products:
    primary_image = ProductImage.objects.filter(product=product, is_primary=True).first()
    
    if primary_image and primary_image.image:
        file_path = os.path.join(media_dir, 'media', primary_image.image.name)
        img_hash = get_md5(file_path)
        
        if img_hash:
            if img_hash in seen_hashes:
                print(f"[-] Xóa sản phẩm trùng lặp: {product.name} (File: {primary_image.image.name})")
                product.delete()
                duplicates_removed += 1
            else:
                seen_hashes.add(img_hash)
        else:
            # Missing image, maybe keep it but flag it
            pass
    else:
        # No image
        pass

print(f"\nHOÀN THÀNH! Đã giữ lại {len(seen_hashes)} sản phẩm độc nhất, và KHAI TỬ {duplicates_removed} sản phẩm bị trùng ảnh y hệt nhau!")
