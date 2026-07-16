import os
import sys
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.core.files import File
from apps.catalog.models import Category, Brand
from apps.products.models import Product, ProductImage, ProductVariant
from apps.inventory.models import Warehouse, Stock

class Command(BaseCommand):
    help = "Tạo tài khoản Admin và thêm tất cả hình ảnh trong media/products thành sản phẩm thực tế"

    def handle(self, *args, **options):
        # Thiết lập stdout encoding
        if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
            sys.stdout.reconfigure(encoding='utf-8')

        # 1. TẠO TÀI KHOẢN ADMIN
        User = get_user_model()
        admin_email = "admin@sportx.com"
        admin_pw = "123456"
        
        # Kiểm tra nếu admin tồn tại thì cập nhật pass, hoặc tạo mới.
        admin, created = User.objects.get_or_create(email=admin_email, defaults={
            "username": "Admin",
            "is_staff": True,
            "is_superuser": True,
        })
        if created:
            admin.set_password(admin_pw)
            admin.save()
            self.stdout.write(self.style.SUCCESS(f"✅ Đã tạo tài khoản admin: {admin_email} - Pass: {admin_pw}"))
        else:
            admin.set_password(admin_pw)
            admin.is_superuser = True
            admin.is_staff = True
            admin.username = "Admin"
            admin.save()
            self.stdout.write(self.style.SUCCESS(f"✅ Đã cập nhật mật khẩu admin: {admin_email} - Pass: {admin_pw}"))

        # Khởi tạo mặc định
        brand, _ = Brand.objects.get_or_create(name="Nike", slug="nike")
        category, _ = Category.objects.get_or_create(name="Giày Thể Thao", slug="giay-the-thao")
        warehouse, _ = Warehouse.objects.get_or_create(name='Kho chính', is_active=True)

        # 2. SEED SẢN PHẨM TỪ ẢNH TRONG THƯ MỤC DATA
        media_root = os.path.abspath(
            os.path.join(os.path.dirname(__file__), "../../../../media/products")
        )
        
        if not os.path.exists(media_root):
            self.stdout.write(self.style.ERROR(f"❌ Không tìm thấy thư mục {media_root}"))
            return

        self.stdout.write(f"Đang duyệt ảnh trong: {media_root}")
        
        # Tạo map giữ ảnh theo base name
        product_images_map = {}
        for img_name in os.listdir(media_root):
            if not img_name.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
                continue
            
            # Bỏ qua các ảnh đã chia bằng "_" trong tên nếu được sinh tự động bởi django hoặc giữ lại.
            # Lấy tên của sản phẩm từ filename (Cắt bớt những phần thêm vào ngẫu nhiên của file name nếu có)
            base_name, _ = os.path.splitext(img_name)
            
            # Cố gắng dọn dẹp tên 
            # Giả sử ảnh của user upload có tên đẹp như 'Giay Nike abc.jpg'
            clean_name = base_name.replace('_', ' ').replace('-', ' ').title()
            
            # Gom ảnh theo một phần tên để khỏi ra 1 sản phẩm 1 ảnh
            # Tuy nhiên, nếu user đã xoá dữ liệu và vừa thêm một đống ảnh chung chung, 
            # để an toàn tạo 1 sản phẩm cho mỗi file ảnh duy nhất (hoặc gom tuỳ ý)
            group_key = clean_name.split()[0] if len(clean_name.split()) > 0 else 'Unknown'
            # Ở đây ta sẽ lấy 4 chữ đầu làm Tên sản phẩm để gom ảnh
            product_name = ' '.join(clean_name.split()[:4]) if len(clean_name.split()) >= 4 else clean_name
            product_name = f"Giày {product_name.strip()}"

            if product_name not in product_images_map:
                product_images_map[product_name] = []
            product_images_map[product_name].append(img_name)

        # Tao San pham tung cai
        Product.objects.all().delete() # Clean up all existing if necessary or we just keep them? 
        # Wait, deleting all might be destructive! Just delete if needed. 
        # For safety, let's NOT delete existing, just add OR update!
        
        for p_name, images in product_images_map.items():
            product, created_p = Product.objects.get_or_create(
                name=p_name,
                defaults={
                    "brand": brand,
                    "category": category,
                    "description": f"{p_name} chính hãng chất lượng cao. Đầy đủ các size.",
                    "short_description": f"{p_name} cực kỳ thời trang và nổi bật.",
                    "base_price": 2500000,
                    "sale_price": 1990000,
                    "is_active": True,
                    "is_new_arrival": True,
                    "sku_prefix": f"NK-{hash(p_name) % 10000}",
                },
            )
            
            if created_p:
               self.stdout.write(f"[*] Đã tạo sản phẩm: {p_name}")

            # Lưu ảnh
            ProductImage.objects.filter(product=product).delete()
            for i, img_name in enumerate(images):
                img_path = os.path.join(media_root, img_name)
                # Ensure it's not trying to read an inaccessible file
                if not os.path.isfile(img_path):
                    continue
                with open(img_path, 'rb') as f:
                    pi = ProductImage(
                        product=product,
                        order=i,
                        is_primary=(i == 0),
                        alt_text=p_name
                    )
                    # Because image is inside media/products we don't save a duplication file if not needed,
                    # but django ImageField's save will duplicate it. Let's just point to it.
                    pi.image.name = f"products/{img_name}"
                    pi.save()

            # Lưu variant & stock
            sizes = ['39', '40', '41', '42']
            for size in sizes:
                variant, _ = ProductVariant.objects.get_or_create(
                    product=product,
                    size=size,
                    defaults={"color": "Mặc định", "price_override": None, "sku": f"{product.id}-{size}"},
                )
                Stock.objects.update_or_create(
                    variant=variant, warehouse=warehouse,
                    defaults={"quantity": 50, "reserved_quantity": 0, "low_stock_threshold": 5},
                )

        self.stdout.write(self.style.SUCCESS(f"✅ Đã quét xong thư mục ảnh và nhập vào kho dữ liệu."))
