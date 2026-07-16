import os
import sys
import django
import random

# Setup django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.local')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
django.setup()

from django.core.files import File
from apps.products.models import Product, ProductImage
from apps.catalog.models import Category

# Ensure console supports utf-8
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

print("=== Dang cap nhat quan ao Nam va Nu ===")

media_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'media', 'products')

# 8 Men's images
mens_images = [
    'mc_red_football_top.png',
    'mc_black_running_jacket.png',
    'mc_grey_gym_tank.png',
    'mc_white_polo.png',
    'mc_yellow_basketball_jersey.png',
    'mc_blue_sweatpants.png',
    'mc_orange_running_shorts.png',
    'mc_neon_training_tee.png'
]

# 8 Women's images
womens_images = [
    'wc_blue_yoga_leggings.png',
    'wc_red_sports_bra.png',
    'wc_white_running_jacket.png',
    'wc_purple_gym_shorts.png',
    'wc_yellow_tennis_skirt.png',
    'wc_green_tank_top.png',
    'wc_black_joggers.png',
    'wc_orange_crop_top.png'
]

def determine_sport(name):
    name = name.lower()
    if 'bóng đá' in name or 'football' in name or 'strike' in name:
        return 'football'
    if 'chạy bộ' in name or 'running' in name or 'windrunner' in name or 'tempo' in name or 'miler' in name:
        return 'running'
    if 'gym' in name or 'tập luyện' in name or 'pro' in name or 'training' in name or 'bra' in name:
        return 'gym'
    if 'yoga' in name or 'one' in name:
        return 'yoga'
    if 'tennis' in name or 'court' in name or 'polo' in name:
        return 'tennis'
    if 'bóng rổ' in name or 'basketball' in name:
        return 'basketball'
    return 'lifestyle'

mens_clothes = Product.objects.filter(gender='men', product_type='clothing').order_by('id')
womens_clothes = Product.objects.filter(gender='women', product_type='clothing').order_by('id')

# Update Men's Clothes
for i, product in enumerate(mens_clothes):
    img_filename = mens_images[i % len(mens_images)]
    file_path = os.path.join(media_dir, img_filename)
    
    # Update sport type
    product.sport_type = determine_sport(product.name)
    product.save()
    
    if os.path.exists(file_path):
        ProductImage.objects.filter(product=product).delete()
        with open(file_path, 'rb') as f:
            img = ProductImage(product=product, order=0, is_primary=True, alt_text=product.name)
            img.image.save(img_filename, File(f), save=True)
            print(f"[+] Nam: Cap nhat {product.name} (Sport: {product.sport_type}) voi {img_filename}")

# Update Women's Clothes
for i, product in enumerate(womens_clothes):
    img_filename = womens_images[i % len(womens_images)]
    file_path = os.path.join(media_dir, img_filename)
    
    # Update sport type
    product.sport_type = determine_sport(product.name)
    product.save()
    
    if os.path.exists(file_path):
        ProductImage.objects.filter(product=product).delete()
        with open(file_path, 'rb') as f:
            img = ProductImage(product=product, order=0, is_primary=True, alt_text=product.name)
            img.image.save(img_filename, File(f), save=True)
            print(f"[+] Nu: Cap nhat {product.name} (Sport: {product.sport_type}) voi {img_filename}")

print("\nHOAN THANH: Da cap nhat tu dong hinh anh va chia danh muc mon the thao!")
