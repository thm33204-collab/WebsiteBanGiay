import os
import sys
import django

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

print("=== Bat dau them 12 san pham Quan Ao Nike ===\n")

nike, _ = Brand.objects.get_or_create(slug='nike', defaults={'name': 'Nike'})

cat_clothing, _ = Category.objects.get_or_create(
    slug='quan-ao-the-thao',
    defaults={'name': 'Quần Áo Thể Thao', 'description': 'Quần áo thể thao chính hãng'}
)

warehouse = Warehouse.objects.first()
if not warehouse:
    warehouse = Warehouse.objects.create(name='Kho chính', is_active=True)

clothing_items = [
    {
        'name': 'Quần Nỉ Thể Thao Nike Tech Fleece Joggers Xám',
        'slug': 'quan-ni-nike-tech-fleece-joggers-xam',
        'sku_prefix': 'NK-TF-JOGGERS-GRY',
        'filename': 'nike_tech_fleece_joggers.png',
        'price': 2290000,
        'sizes': ['S', 'M', 'L', 'XL', 'XXL'],
        'desc': 'Quần nỉ thể thao Nike Tech Fleece Joggers màu xám nhạt với thiết kế ôm gót và túi zip lớn tiện lợi. Phù hợp cho những ngày se lạnh hoặc sử dụng đi làm, dạo phố.',
        'gender': 'men'
    },
    {
        'name': 'Quần Tập Luyện Dài Nike Pro Tights Đen',
        'slug': 'quan-tap-dai-nike-pro-tights-den',
        'sku_prefix': 'NK-PRO-TIGHTS-BLK',
        'filename': 'nike_pro_tights.png',
        'price': 1190000,
        'sizes': ['S', 'M', 'L', 'XL'],
        'desc': 'Quần legging tập luyện nam Nike Pro Tights siêu ôm sát hỗ trợ phục hồi cơ bắp. Chất liệu co giãn mạnh mẽ, công nghệ thoát mồ hôi tối tân.',
        'gender': 'men'
    },
    {
        'name': 'Áo Khoác Gió Nike Windrunner Xanh Trắng',
        'slug': 'ao-khoac-gio-nike-windrunner-xanh-trang',
        'sku_prefix': 'NK-WR-JACKET-BLW',
        'filename': 'nike_windrunner_jacket.png',
        'price': 2590000,
        'sizes': ['M', 'L', 'XL'],
        'desc': 'Áo khoác gió Nike Windrunner kinh điển phối màu xanh trắng. Nổi bật với đường cắt vòng chữ V giữa ngực, chất liệu cản gió siêu việt và chống thấm nhẹ.',
        'gender': 'men'
    },
    {
        'name': 'Áo Đá Bóng Dài Tay Nike Dri-FIT Strike Đen',
        'slug': 'ao-da-bong-nike-drifit-strike-den',
        'sku_prefix': 'NK-STRIKE-TOP-BLK',
        'filename': 'nike_drill_top.png',
        'price': 1390000,
        'sizes': ['S', 'M', 'L', 'XL'],
        'desc': 'Áo dài tay luyện tập bóng đá Nike Dri-FIT Strike với đường cắt tinh tế, tay áo có ngón xỏ để tối đa hóa độ giữ ấm trong buổi tập mùa đông.',
        'gender': 'men'
    },
    {
        'name': 'Áo Nỉ Trơn Cổ Tròn Nike Club Fleece Xanh Dương',
        'slug': 'ao-ni-tron-nike-club-fleece-xanh',
        'sku_prefix': 'NK-CLUB-CREW-NVY',
        'filename': 'nike_club_crew.png',
        'price': 1290000,
        'sizes': ['M', 'L', 'XL', 'XXL'],
        'desc': 'Áo sweater nỉ cổ tròn Nike Club Fleece Xanh Dương đậm (Navy). Chất liệu mềm mịn với logo đính nhỏ ở ngực cực thanh lịch.',
        'gender': 'unisex'
    },
    {
        'name': 'Áo Tập Yoga Nam Nike Dri-FIT Xanh Lợt',
        'slug': 'ao-tap-yoga-nike-drifit-xanh-ma',
        'sku_prefix': 'NK-YOGA-TOP-LGR',
        'filename': 'nike_yoga_top.png',
        'price': 990000,
        'sizes': ['S', 'M', 'L'],
        'desc': 'Áo thun ngắn tay tập Yoga mềm mại thoáng mát màu xanh lợt. Phom dáng hơi suông giúp người mặc dễ dàng chuyển động từ tư thế này sang tư thế khác.',
        'gender': 'men'
    },
    {
        'name': 'Áo Khoác Nỉ Thể Thao Nike Therma-FIT Xám Đậm',
        'slug': 'ao-khoac-ni-nike-therma-fit-xam',
        'sku_prefix': 'NK-THERMA-HD-DGR',
        'filename': 'nike_therma_hoodie.png',
        'price': 1890000,
        'sizes': ['M', 'L', 'XL'],
        'desc': 'Áo hoodie tập luyện mùa đông Nike Therma-FIT màu xám đậm. Công nghệ quản lý nhiệt lượng cơ thể giúp bạn luôn ấm áp ngay cả khi thời tiết giảm sâu.',
        'gender': 'men'
    },
    {
        'name': 'Quần Đùi Chạy Bộ Nam Nike Challenger Đỏ',
        'slug': 'quan-dui-chay-bo-nike-challenger-do',
        'sku_prefix': 'NK-CHAL-SHORT-RED',
        'filename': 'nike_challenger_shorts.png',
        'price': 890000,
        'sizes': ['S', 'M', 'L', 'XL'],
        'desc': 'Quần đùi chạy bộ Nike Challenger siêu nhẹ màu đỏ. Thiết kế có lưới thoát khí hai bên hông và túi nhỏ phía sau để đựng chìa khóa.',
        'gender': 'men'
    },
    {
        'name': 'Quần Đùi Thể Thao Nữ Nike Tempo Hồng',
        'slug': 'quan-dui-the-thao-nu-nike-tempo-hong',
        'sku_prefix': 'NK-TEMPO-SHORTS-PNK',
        'filename': 'nike_tempo_shorts.png',
        'price': 690000,
        'sizes': ['XS', 'S', 'M', 'L'],
        'desc': 'Quần đùi thể thao nữ Nike Tempo phối viền hiện đại, màu hồng phấn nữ tính. Thích hợp cho chạy bộ, tập gym hoặc mặc thả lỏng ở nhà.',
        'gender': 'women'
    },
    {
        'name': 'Áo Thun Thể Thao Nữ Nike Essential Đen',
        'slug': 'ao-thun-nu-nike-essential-den',
        'sku_prefix': 'NK-ESSENTIAL-TEE-BLK',
        'filename': 'nike_essential_tee.png',
        'price': 790000,
        'sizes': ['S', 'M', 'L'],
        'desc': 'Áo thun ngắn tay phom body gọn gàng Nike Sportswear Essential cho nữ. Màu đen cơ bản, chất vải cotton mềm co giãn nhẹ nhàng.',
        'gender': 'women'
    },
    {
        'name': 'Áo Bra Tập Luyện Nữ Nike Indy Trắng',
        'slug': 'ao-bra-nu-nike-indy-trang',
        'sku_prefix': 'NK-INDY-BRA-WHT',
        'filename': 'nike_indy_bra.png',
        'price': 1050000,
        'sizes': ['XS', 'S', 'M', 'L'],
        'desc': 'Áo ngực thể thao nâng đỡ nhẹ Nike Indy Sports Bra màu trắng tinh khiết. Dây đai mỏng thanh mảnh phù hợp các môn cường độ thấp như Yoga và Pilates.',
        'gender': 'women'
    },
    {
        'name': 'Quần Legging Bó Cơ Nữ Nike One Tím',
        'slug': 'quan-legging-nu-nike-one-tim',
        'sku_prefix': 'NK-ONE-LEG-PURP',
        'filename': 'nike_one_leggings.png',
        'price': 1490000,
        'sizes': ['S', 'M', 'L', 'XL'],
        'desc': 'Quần bó tập luyện Nike One Mid-Rise màu tím sang trọng. Che khuyết điểm cực tốt, chất liệu không nhìn thấu mang lại cảm giác cực kỳ tự tin.',
        'gender': 'women'
    }
]

media_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'media', 'products')

for item in clothing_items:
    file_path = os.path.join(media_dir, item['filename'])
    if not os.path.exists(file_path):
        print(f"[!] Khong tim thay anh cho {item['name']}: {item['filename']}")
        continue

    product, created = Product.objects.get_or_create(
        slug=item['slug'],
        defaults={
            'name': item['name'],
            'sku_prefix': item['sku_prefix'],
            'brand': nike,
            'category': cat_clothing,
            'description': item['desc'],
            'short_description': item['name'],
            'base_price': item['price'],
            'sale_price': item['price'] * 0.9 if 'Nike One' in item['name'] else None,
            'gender': item['gender'],
            'product_type': 'clothing',
            'is_active': True,
            'is_new_arrival': True,
        }
    )
    
    if created:
        print(f"[+] Tao san pham moi: {item['name']}")
    else:
        print(f"[*] San pham da ton tai, cap nhat anh: {item['name']}")
    
    # Update image
    ProductImage.objects.filter(product=product).delete()
    with open(file_path, 'rb') as f:
        img = ProductImage(product=product, order=0, is_primary=True, alt_text=item['name'])
        img.image.save(item['filename'], File(f), save=True)

    # Update variants
    ProductVariant.objects.filter(product=product).delete()
    for size in item['sizes']:
        var, _ = ProductVariant.objects.get_or_create(
            product=product, sku=f"{item['sku_prefix']}-{size}",
            defaults={'size': size, 'color': '', 'price_override': item['price'], 'is_active': True}
        )
        Stock.objects.get_or_create(
            variant=var, warehouse=warehouse,
            defaults={'quantity': 30, 'reserved_quantity': 0, 'low_stock_threshold': 5}
        )
    
print("\nHOAN THANH: Da them 12 quan ao Nike moi vao co so du lieu!")
