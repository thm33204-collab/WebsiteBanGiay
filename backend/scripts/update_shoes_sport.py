import os
import sys
import django

# Setup django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.local')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
django.setup()

from apps.products.models import Product

# Ensure console supports utf-8
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

print("=== Dang cap nhat mon the thao cho tat ca cac loai giay ===")

def determine_sport(name):
    name = name.lower()
    if 'bóng đá' in name or 'football' in name or 'mercurial' in name or 'phantom' in name or 'tiempo' in name or 'tf' in name or 'fg' in name:
        return 'football'
    if 'chạy bộ' in name or 'run' in name or 'zoom' in name or 'pegasus' in name or 'downshifter' in name or 'quest' in name or 'winflo' in name or 'juniper' in name:
        return 'running'
    if 'bóng rổ' in name or 'basketball' in name or 'lebron' in name or 'jordan' in name:
        return 'basketball'
    if 'gym' in name or 'tập luyện' in name or 'training' in name or 'metcon' in name or 'superrep' in name:
        return 'gym'
    if 'tennis' in name or 'court' in name:
        return 'tennis'
    return 'lifestyle'

all_shoes = Product.objects.filter(product_type='shoes')
updated = 0

for product in all_shoes:
    old_sport = product.sport_type
    new_sport = determine_sport(product.name)
    
    if old_sport != new_sport:
        product.sport_type = new_sport
        product.save()
        updated += 1
        print(f"[+] Cap nhat thoi trang: {product.name} -> {new_sport}")

print(f"\nHOAN THANH: Da cap nhat {updated} doi giay!")
