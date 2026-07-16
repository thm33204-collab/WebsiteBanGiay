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

to_delete = [
    # White Women's Lifestyle shoes
    "Giày Nữ Nike Blazer Mid 3",
    "Giày Nữ Nike Dunk Low 2",
    "Giày Nữ Nike Air Max 90 1",
    "Giày Nữ Nike Cortez 4",
    
    # Black Men's Lifestyle shoes
    "Giày Nam Nike Blazer Mid 3",
    "Giày Nam Nike Dunk Low 2",
    "Giày Nam Nike Air Max 90 1",
    "Giày Nam Nike Cortez 4",
]

all_prods = Product.objects.filter(name__in=to_delete)
count = all_prods.count()

print("Dang xoa cac san pham Giay trung thi giac do loi phoi mau OpenCV tren anh Trang/Den...")

for p in all_prods:
    print(f"[-] Deleting: {p.name}")
    p.delete()

print(f"Hoan thanh: Da xoa {count} san pham giay trung!")
