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

print("=== Dang tao 100 san pham doc dao bang xu ly anh thong minh ===")

nike, _ = Brand.objects.get_or_create(slug='nike', defaults={'name': 'Nike'})

cat_clothing, _ = Category.objects.get_or_create(slug='quan-ao-the-thao', defaults={'name': 'Quần Áo Thể Thao'})
cat_shoes, _ = Category.objects.get_or_create(slug='giay-the-thao', defaults={'name': 'Giày Thể Thao'})
warehouse = Warehouse.objects.first()

clothing_sizes = ['S', 'M', 'L', 'XL']
shoe_sizes = ['39', '40', '41', '42']
women_shoe_sizes = ['36', '37', '38', '39']

media_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'media', 'products')

# The exact 5 sports
SPORTS = ['running', 'football', 'gym', 'basketball', 'lifestyle']

# Names arrays for each specific combination generated to preserve distinctness
def get_name(gender, ptype, sport, i):
    g = "Nam" if gender == 'men' else "Nữ"
    if ptype == 'shoes':
        base = "Giày"
        models = {
            'running': ["Pegasus", "React", "ZoomX", "Downshifter", "Winflo"],
            'football': ["Mercurial Vapor", "Phantom GX", "Tiempo Legend", "Premier", "Streetgato"],
            'gym': ["Metcon", "SuperRep", "Free Metcon", "Air Max Alpha", "Defy All Day"],
            'basketball': ["LeBron", "KD", "Kyrie", "Zoom Freak", "PG"],
            'lifestyle': ["Air Force 1", "Air Max 90", "Dunk Low", "Blazer Mid", "Cortez"]
        }
    else:
        base = "Áo/Quần"
        models = {
            'running': ["Chạy Bộ Dri-FIT", "Gió Windrunner", "Cộc Tay Miler", "Short Tempo", "Bó Cơ Fast"],
            'football': ["Tập Strike", "Đá Bóng CLB", "Polo Đá Bóng", "Quần Đùi Academy", "Khoác Sideline"],
            'gym': ["Tập Luyện Pro", "Sát Nách Training", "Quần Legging", "Áo Bra Tập Luyện", "Short Gym"],
            'basketball': ["Bóng Rổ Swingman", "Short Bóng Rổ", "Khoác Warm-up", "Áo Thun Cổ Lọ", "Ba Lỗ Elite"],
            'lifestyle': ["Thun Sportswear", "Nỉ Tech Fleece", "Khoác Nỉ Club Fleece", "Jogger", "Polo Sang Trọng"]
        }
    return f"{base} {g} Nike {models[sport][i]} {i}"

def shift_hue_and_save(in_filename, out_filename, shift_val):
    in_path = os.path.join(media_dir, in_filename)
    if not os.path.exists(in_path): # fallback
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

base_images_map = {
    'men': {
        'shoes': {
            'running': 'ms_run_2.png',
            'football': 'nike_men_clothing_2.png', # Placeholder in case missing, will hue shift
            'gym': 'ms_run_3.png',
            'basketball': 'ms_run_1.png',
            'lifestyle': 'ws_black.png'
        },
        'clothing': {
            'running': 'mc_orange_running_shorts.png',
            'football': 'mc_red_football_top.png',
            'gym': 'mc_neon_training_tee.png',
            'basketball': 'mc_yellow_basketball_jersey.png',
            'lifestyle': 'mc_white_polo.png'
        }
    },
    'women': {
        'shoes': {
            'running': 'ws_multicolor.png',
            'football': 'ws_peach.png',
            'gym': 'ws_orange.png',
            'basketball': 'ws_red.png',
            'lifestyle': 'ws_white.png'
        },
        'clothing': {
            'running': 'wc_white_running_jacket.png',
            'football': 'wc_black_joggers.png',
            'gym': 'wc_red_sports_bra.png',
            'basketball': 'wc_green_tank_top.png',
            'lifestyle': 'wc_blue_yoga_leggings.png'
        }
    }
}

count = 0
for gender in ['men', 'women']:
    for ptype in ['shoes', 'clothing']:
        category = cat_shoes if ptype == 'shoes' else cat_clothing
        sizes = clothing_sizes if ptype == 'clothing' else (women_shoe_sizes if gender == 'women' else shoe_sizes)
        
        for sport in SPORTS:
            # Look up base image
            base_img = base_images_map[gender][ptype][sport]
            
            for i in range(5):
                name = get_name(gender, ptype, sport, i)
                slug = f"v2-nk-{gender}-{ptype}-{sport}-{i}"
                
                # Hue shift calculation
                shift_val = i * 35 # Huge jump in color!
                out_img_name = f"gen100_{slug}.png"
                
                # Generate custom image!
                shift_hue_and_save(base_img, out_img_name, shift_val)
                
                # Store product
                price = random.randint(800, 4500) * 1000
                product, _ = Product.objects.update_or_create(
                    slug=slug,
                    defaults={
                        'name': name,
                        'sku_prefix': f"NK100-{gender[:1].upper()}{ptype[:1].upper()}-{sport[:2].upper()}-{i}",
                        'brand': nike,
                        'category': category,
                        'description': f"Sản phẩm {name} ({sport}) hoàn hảo.",
                        'short_description': f"Thiết kế siêu vượt trội.",
                        'base_price': price,
                        'gender': gender,
                        'product_type': ptype,
                        'sport_type': sport,
                        'is_active': True,
                    }
                )
                
                # Assign Image
                ProductImage.objects.filter(product=product).delete()
                file_path = os.path.join(media_dir, out_img_name)
                if os.path.exists(file_path):
                    with open(file_path, 'rb') as f:
                        img = ProductImage(product=product, order=0, is_primary=True)
                        img.image.save(out_img_name, File(f), save=True)
                
                # Build variants
                ProductVariant.objects.filter(product=product).delete()
                for sz in sizes:
                    var, _ = ProductVariant.objects.get_or_create(
                        product=product, sku=f"{product.sku_prefix}-{sz}",
                        defaults={'size': sz, 'color': 'Custom', 'is_active': True}
                    )
                    Stock.objects.get_or_create(
                        variant=var, warehouse=warehouse,
                        defaults={'quantity': random.randint(5, 20)}
                    )
                    
                print(f"[+] Dã tao moi: {name} (Color Shift: {shift_val})")
                count += 1

print(f"\nHOAN THANH: Da tao thanh cong {count} san pham nguyen ban voi hinh anh phoi mau doc nhat!")
