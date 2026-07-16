import os
import sys
import django
import random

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

print("=== Bat dau them 60 san pham Nike vao Database ===\n")

nike, _ = Brand.objects.get_or_create(slug='nike', defaults={'name': 'Nike'})

cat_clothing, _ = Category.objects.get_or_create(slug='quan-ao-the-thao', defaults={'name': 'Quần Áo Thể Thao'})
cat_shoes, _ = Category.objects.get_or_create(slug='giay-the-thao', defaults={'name': 'Giày Thể Thao'})
warehouse = Warehouse.objects.first()

clothing_sizes = ['XS', 'S', 'M', 'L', 'XL']
women_shoe_sizes = ['36', '37', '38', '39', '40']

# 20 Women's Shoes
women_shoes_names = [
    "Nike Air Force 1 Shadow Nữ", "Nike React Infinity Run Flyknit Nữ", "Nike Air Max 270 React Nữ",
    "Nike ZoomX Invincible Run Nữ", "Nike Air Zoom Pegasus 39 Nữ", "Nike Waffle Debut Nữ",
    "Nike Court Vision Low Nữ", "Nike Blazer Mid 77 Nữ", "Nike Air Max 90 Futura Nữ",
    "Nike Revolution 6 Next Nature Nữ", "Nike Downshifter 12 Nữ", "Nike SuperRep Go 3 Nữ",
    "Nike Zoom Span 4 Nữ", "Nike Winflo 9 Nữ", "Nike Quest 5 Nữ", "Nike Renew Ride 3 Nữ",
    "Nike Flex Experience Run 11 Nữ", "Nike Juniper Trail Nữ", "Nike Metcon 8 Nữ", "Nike Free Run 5.0 Nữ"
]

# 20 Women's Clothing
women_clothes_names = [
    "Áo Bra Thể Thao Nữ Nike Swoosh", "Áo Thun Tập Luyện Nữ Nike Dri-FIT", "Quần Legging Nữ Nike Pro",
    "Áo Khoác Nữ Nike Sportswear Windrunner", "Quần Short Chạy Bộ Nữ Nike Tempo", "Áo Ba Lỗ Nữ Nike Yoga",
    "Quần Jogger Nữ Nike Tech Fleece", "Áo Nữ Nike Therma-FIT", "Đầm Thể Thao Nữ Nike Sportswear",
    "Áo Crop Top Nữ Nike Air", "Quần Bó Nữ Nike One", "Áo Hoodie Nữ Nike Club Fleece",
    "Áo Thun Nữ Nike Essential", "Váy Tennis Nữ NikeCourt", "Quần Dài Nữ Nike Bliss Victory",
    "Áo Lót Nữ Nike Indy Bra", "Áo Gió Nữ Nike Essential Jacket", "Quần Tập Nữ Nike Epic Fast",
    "Áo Cộc Tay Nữ Nike Miler", "Áo Len Thể Thao Nữ Nike Sportswear"
]

# 20 Men's Clothing
men_clothes_names = [
    "Áo Thun Nam Nike Dri-FIT Legend", "Quần Short Nam Nike Challenger", "Áo Hoodie Nam Nike Club Fleece",
    "Quần Jogger Nam Nike Sportswear", "Áo Polo Nam Nike Victory", "Quần Dài Nam Nike Therma-FIT",
    "Áo Gile Nam Nike Aeroloft", "Áo Khoác Nam Nike Windrunner", "Quần Bó Chạy Bộ Nam Nike Pro",
    "Áo Ba Lỗ Nam Nike AeroSwift", "Quần Lót Nam Nike Everyday", "Áo Len Thể Thao Nam Nike Tech",
    "Quần Bơi Nam Nike Swim", "Áo Khoác Chống Nước Nam Nike Storm-FIT", "Áo Nỉ Nam Nike Standard Issue",
    "Quần Short Cầu Lông Nam NikeCourt", "Áo Bóng Đá Nam Nike Strike", "Quần Dài Luyện Tập Nam Nike TF",
    "Áo Lông Cừu Nam Nike ACG", "Quần Short Nỉ Nam Nike Alumni"
]

media_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'media', 'products')

def seed_category(name_list, cat, gender, prod_type, size_list, image_files):
    for i, name in enumerate(name_list):
        price = random.randint(500, 3900) * 1000
        slug_prefix = f"nk-{gender}-{prod_type}-{i}"
        
        # Determine the image to use for this item
        img_filename = image_files[i % len(image_files)]
        file_path = os.path.join(media_dir, img_filename)

        product, created = Product.objects.get_or_create(
            slug=f"{slug_prefix}-{(hash(name) % 9999)}",
            defaults={
                'name': name,
                'sku_prefix': f"NK-{gender[:1].upper()}-{prod_type[:2].upper()}-{i}",
                'brand': nike,
                'category': cat,
                'description': f"Sản phẩm {name} chất lượng cao, thiết kế độc đáo dành riêng cho bạn.",
                'short_description': name,
                'base_price': price,
                'sale_price': price * 0.85 if random.random() > 0.5 else None,
                'gender': gender,
                'product_type': prod_type,
                'is_active': True,
                'is_new_arrival': True if random.random() > 0.5 else False,
            }
        )
        
        if created:
            # Update image
            ProductImage.objects.filter(product=product).delete()
            if os.path.exists(file_path):
                with open(file_path, 'rb') as f:
                    img = ProductImage(product=product, order=0, is_primary=True, alt_text=name)
                    img.image.save(img_filename, File(f), save=True)

            # Update variants
            ProductVariant.objects.filter(product=product).delete()
            for size in size_list:
                var, _ = ProductVariant.objects.get_or_create(
                    product=product, sku=f"{product.sku_prefix}-{size}",
                    defaults={'size': size, 'color': 'Default', 'price_override': None, 'is_active': True}
                )
                Stock.objects.get_or_create(
                    variant=var, warehouse=warehouse,
                    defaults={'quantity': random.randint(10, 50), 'reserved_quantity': 0, 'low_stock_threshold': 5}
                )

# Seed Women's Shoes
print("Dang tao 20 giay nu...")
seed_category(women_shoes_names, cat_shoes, 'women', 'shoes', women_shoe_sizes, ['nike_women_shoe_1.png', 'nike_women_shoe_2.png'])

# Seed Women's Clothing
print("Dang tao 20 quan ao nu...")
seed_category(women_clothes_names, cat_clothing, 'women', 'clothing', clothing_sizes, ['nike_women_clothing_1.png', 'nike_women_clothing_2.png'])

# Seed Men's Clothing
print("Dang tao 20 quan ao nam...")
seed_category(men_clothes_names, cat_clothing, 'men', 'clothing', clothing_sizes, ['nike_men_clothing_1.png', 'nike_men_clothing_2.png'])

print("\nHOAN THANH: Da them tong cong 60 san pham Nike moi (Giay Nu, Quan Ao Nu, Quan Ao Nam)!")
