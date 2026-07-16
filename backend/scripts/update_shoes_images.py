import os
import sys
import django

# Setup django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.local')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
django.setup()

from django.core.files import File
from apps.products.models import Product, ProductImage

# Ensure console supports utf-8
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

print("=== Dang cap nhat anh moi cho 20 doi giay nu ===")

# All 20 images
image_filenames = [
    'nike_women_shoe_1.png',
    'nike_women_shoe_2.png',
    'ws_red.png',
    'ws_mint.png',
    'ws_white.png',
    'ws_black.png',
    'ws_yellow.png',
    'ws_blue.png',
    'ws_orange.png',
    'ws_rosegold.png',
    'ws_burgundy.png',
    'ws_navypink.png',
    'ws_grey.png',
    'ws_turquoise.png',
    'ws_olive.png',
    'ws_peach.png',
    'ws_multicolor.png',
    'ws_blackgold.png',
    'ws_beige.png',
    'ws_lavender.png',
]

media_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'media', 'products')

# Get the 20 women's shoes
womens_shoes = Product.objects.filter(gender='women', product_type='shoes').order_by('id')

for i, product in enumerate(womens_shoes):
    img_filename = image_filenames[i % len(image_filenames)]
    file_path = os.path.join(media_dir, img_filename)
    
    if not os.path.exists(file_path):
        print(f"[!] Khong tim thay anh: {img_filename}")
        continue
        
    ProductImage.objects.filter(product=product).delete()
    
    with open(file_path, 'rb') as f:
        img = ProductImage(product=product, order=0, is_primary=True, alt_text=product.name)
        img.image.save(img_filename, File(f), save=True)
        print(f"[+] Da cap nhat {product.name} voi kich thuoc {img_filename}")

print("\nHOAN THANH: Da cap nhat tu dong 20 hinh anh doc nhat cho 20 giay nu!")
