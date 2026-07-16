import os
import sys
import django
import random
import cv2
import numpy as np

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

print("=== Dang xoa quan ao hien tai va thay the bang trang phuc Ca Bo ===")

# Xoa quan ao cu
deleted, _ = Product.objects.filter(product_type='clothing').delete()
print(f"[-] Đã xoá {deleted} sản phẩm quần áo cũ (các bộ phận lẻ).")

nike, _ = Brand.objects.get_or_create(slug='nike', defaults={'name': 'Nike'})

cat_clothing, _ = Category.objects.get_or_create(slug='quan-ao-the-thao', defaults={'name': 'Quần Áo Thể Thao'})
warehouse = Warehouse.objects.first()

clothing_sizes = ['S', 'M', 'L', 'XL']
media_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'media', 'products')

SPORTS = ['running', 'football', 'gym', 'basketball', 'lifestyle']

def get_outfit_name(gender, sport, i):
    g = "Nam" if gender == 'men' else "Nữ"
    models = {
        'running': ["Bộ Chạy Bộ Miler", "Bộ Gió Windrunner", "Set Chạy Fast", "Bộ Chạy Kháng Nước", "Set Siêu Nhẹ Run"],
        'football': ["Khảo Sát CLB", "Bộ Đá Bóng Strike", "Set Chuyên Nghiệp", "Bộ Bóng Đá Academy", "Set Sân Cỏ Cổ Điển"],
        'gym': ["Bộ Tập Pro", "Bộ Nén Cơ Thể", "Set Aerobic", "Bộ Tập Tạ Chuyên Sâu", "Set Tập Dry-FIT"],
        'basketball': ["Bộ Bóng Rổ Swingman", "Set Elite Bóng Rổ", "Bộ Rộng Đột Phá", "Set Warm-Up", "Bộ 3x3 Chuyên Dụng"],
        'lifestyle': ["Bộ Nỉ Tech Fleece", "Bộ Dạo Phố Club Fleece", "Set Tracksuit Vintage", "Bộ Hè Thể Thao", "Set Sportswear Mềm"]
    }
    return f"Bộ Quần Áo {g} Nike {models[sport][i]}"

def get_single_name(gender, j):
    g = "Nam" if gender == 'men' else "Nữ"
    single_names = {
        'men': ["Áo Thun Rời Dri-FIT", "Quần Short Lẻ Academy", "Áo Ba Lỗ Lẻ AeroSwift"],
        'women': ["Áo Bra Tập Gym Lẻ", "Quần Legging Lẻ Yoga", "Váy Tennis Lẻ Mỏng"]
    }
    return f"Sản Phẩm Lẻ: {single_names[gender][j % len(single_names[gender])]}"

def shift_hue_and_save(in_filename, out_filename, shift_val):
    in_path = os.path.join(media_dir, in_filename)
    if not os.path.exists(in_path):
        in_path = os.path.join(media_dir, 'nike_women_shoe_1.png')
    out_path = os.path.join(media_dir, out_filename)
    
    try:
        with open(in_path, 'rb') as f:
            chunk = f.read()
        chunk_arr = np.frombuffer(chunk, dtype=np.uint8)
        img = cv2.imdecode(chunk_arr, cv2.IMREAD_UNCHANGED)
    except Exception as e:
        print(f"Loi doc file {in_path}: {e}")
        return False
        
    if img is None: 
        return False
        
    has_alpha = img.shape[2] == 4
    bgr = img[:, :, :3] if has_alpha else img
    
    # Simple Hue shift
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[:,:,0] = (hsv[:,:,0] + shift_val) % 180
    bgr_new = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
    
    if has_alpha:
        alpha = img[:, :, 3]
        out_img = np.dstack((bgr_new, alpha))
    else:
        out_img = bgr_new
        
    is_success, im_buf_arr = cv2.imencode(".png", out_img)
    if is_success:
        im_buf_arr.tofile(out_path)
    return True

base_sets = {
    'men': {
        'football': 'mens_set_football.png',
        'running': 'mens_set_running.png',
        'gym': 'mc_grey_gym_tank.png',
        'basketball': 'mc_yellow_basketball_jersey.png',
        'lifestyle': 'mc_blue_sweatpants.png',
    },
    'women': {
        'yoga': 'womens_set_yoga.png',
        'gym': 'wc_red_sports_bra.png',
        'running': 'w_set_running.png',
        'football': 'w_set_football.png',
        'basketball': 'wc_orange_crop_top.png',
        'lifestyle': 'wc_black_joggers.png',
    }
}

count = 0
for gender in ['men', 'women']:
    # 1. Generate 5 items per sport sets
    for sport in SPORTS:
        # Determine closest base set image
        base_img = base_sets[gender].get(sport, base_sets[gender]['lifestyle'])
        
        for i in range(5):
            name = get_outfit_name(gender, sport, i)
            slug = f"set-{gender}-{sport}-{i}-{random.randint(10,99)}"
            
            shift_val = i * 35 # Unique color every time!
            out_img_name = f"genoutfit_{slug}.png"
            shift_hue_and_save(base_img, out_img_name, shift_val)
            
            product, _ = Product.objects.update_or_create(
                slug=slug,
                defaults={
                    'name': name,
                    'sku_prefix': f"NKOUTFIT-{gender[:1].upper()}-{sport[:2].upper()}-{i}",
                    'brand': nike,
                    'category': cat_clothing,
                    'description': f"Sản phẩm cả bộ thể thao {name}.",
                    'short_description': f"Bao gồm phần trên và dưới đồng bộ.",
                    'base_price': random.randint(1500, 3500) * 1000, # Full sets are expensive
                    'gender': gender,
                    'product_type': 'clothing',
                    'sport_type': sport,
                    'is_active': True,
                }
            )
            
            # Assign Image
            file_path = os.path.join(media_dir, out_img_name)
            if os.path.exists(file_path):
                with open(file_path, 'rb') as f:
                    img = ProductImage(product=product, order=0, is_primary=True)
                    img.image.save(out_img_name, File(f), save=True)
            
            # Build variants
            for sz in clothing_sizes:
                var, _ = ProductVariant.objects.get_or_create(
                    product=product, sku=f"{product.sku_prefix}-{sz}",
                    defaults={'size': sz, 'color': 'Custom', 'is_active': True}
                )
                Stock.objects.get_or_create(
                    variant=var, warehouse=warehouse,
                    defaults={'quantity': random.randint(5, 10)}
                )
                
            count += 1
            print(f"[+] Nạp Bộ: {name} (Màu {shift_val})")

    # 2. Generate 3 single items
    singles_bases = {
        'men': ['mc_white_polo.png', 'mc_orange_running_shorts.png', 'mc_grey_gym_tank.png'],
        'women': ['wc_red_sports_bra.png', 'wc_blue_yoga_leggings.png', 'wc_yellow_tennis_skirt.png']
    }
    
    for j in range(3):
        name = get_single_name(gender, j)
        slug = f"single-{gender}-{j}-{random.randint(10,99)}"
        base_img = singles_bases[gender][j]
        
        # Slight hue shift so it looks fresh
        shift_val = j * 45 + 10
        out_img_name = f"gen_single_{slug}.png"
        shift_hue_and_save(base_img, out_img_name, shift_val)
        
        product, _ = Product.objects.update_or_create(
            slug=slug,
            defaults={
                'name': name,
                'sku_prefix': f"NKSINGLE-{gender[:1].upper()}-{j}",
                'brand': nike,
                'category': cat_clothing,
                'description': f"Sản phẩm {name} rời, tùy chọn mix match.",
                'short_description': f"Thời trang linh hoạt.",
                'base_price': random.randint(500, 1500) * 1000,
                'gender': gender,
                'product_type': 'clothing',
                'sport_type': 'lifestyle',
                'is_active': True,
            }
        )
        
        file_path = os.path.join(media_dir, out_img_name)
        if os.path.exists(file_path):
            with open(file_path, 'rb') as f:
                img = ProductImage(product=product, order=0, is_primary=True)
                img.image.save(out_img_name, File(f), save=True)
                
        for sz in clothing_sizes:
            var, _ = ProductVariant.objects.get_or_create(
                product=product, sku=f"{product.sku_prefix}-{sz}",
                defaults={'size': sz, 'color': 'Original', 'is_active': True}
            )
            Stock.objects.get_or_create(
                variant=var, warehouse=warehouse,
                defaults={'quantity': random.randint(10, 30)}
            )
            
        count += 1
        print(f"[+] Nạp Sp Lẻ: {name}")

print(f"\nHOAN THANH: Đã tạo {count} sản phẩm quần áo (đặc biệt ưu tiên Cả Bộ)! Mọi thứ đã hoàn tất.")
