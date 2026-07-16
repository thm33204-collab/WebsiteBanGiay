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
    # Men Gym (Greyscale Base)
    "Bộ Quần Áo Nam Nike Bộ Nén Cơ Thể",
    "Bộ Quần Áo Nam Nike Set Aerobic",
    "Bộ Quần Áo Nam Nike Bộ Tập Tạ Chuyên Sâu",
    "Bộ Quần Áo Nam Nike Set Tập Dry-FIT",
    
    # Women Lifestyle (Black Base)
    "Bộ Quần Áo Nữ Nike Bộ Dạo Phố Club Fleece",
    "Bộ Quần Áo Nữ Nike Set Tracksuit Vintage",
    "Bộ Quần Áo Nữ Nike Bộ Hè Thể Thao",
    "Bộ Quần Áo Nữ Nike Set Sportswear Mềm"
]

all_prods = Product.objects.filter(name__in=to_delete)
count = all_prods.count()

print("Dang xoa cac san pham trung thi giac do loi phoi mau OpenCV tren anh xam/den...")

for p in all_prods:
    print(f"[-] Deleting: {p.name}")
    p.delete()

print(f"Hoan thanh: Da xoa {count} san pham trung!")
