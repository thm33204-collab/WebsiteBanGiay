'use client';

import Link from 'next/link';
import { Mail, Phone, MapPin, MessageCircle } from 'lucide-react';

// Brand icons removed from lucide-react latest – inline SVGs instead
const Facebook = ({ className }: { className?: string }) => (
  <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={className}><path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z"/></svg>
);
const Instagram = ({ className }: { className?: string }) => (
  <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={className}><rect width="20" height="20" x="2" y="2" rx="5" ry="5"/><path d="M16 11.37A4 4 0 1 1 12.63 8 4 4 0 0 1 16 11.37z"/><line x1="17.5" x2="17.51" y1="6.5" y2="6.5"/></svg>
);
const Youtube = ({ className }: { className?: string }) => (
  <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={className}><path d="M2.5 17a24.12 24.12 0 0 1 0-10 2 2 0 0 1 1.4-1.4 49.56 49.56 0 0 1 16.2 0A2 2 0 0 1 21.5 7a24.12 24.12 0 0 1 0 10 2 2 0 0 1-1.4 1.4 49.55 49.55 0 0 1-16.2 0A2 2 0 0 1 2.5 17"/><path d="m10 15 5-3-5-3z"/></svg>
);

const footerLinks = {
  shop: [
    { label: 'Giày Bóng Đá Sân Cỏ Tự Nhiên', href: '/shop?product_type=shoes&sport_type=football' },
    { label: 'Giày Bóng Đá Sân Cỏ Nhân Tạo', href: '/shop?product_type=shoes&sport_type=football' },
    { label: 'Giày Futsal (Sân Trong Nhà)', href: '/shop?product_type=shoes&sport_type=football' },
    { label: 'Giày Tập Trẻ Em', href: '/shop?product_type=shoes&sport_type=football&gender=kids' },
    { label: 'Tất Cả Sản Phẩm', href: '/shop' },
  ],
  brands: [
    { label: 'Nike', href: '/shop/brand/nike' },
    { label: 'Adidas', href: '/shop/brand/adidas' },
    { label: 'Puma', href: '/shop/brand/puma' },
    { label: 'New Balance', href: '/shop/brand/new-balance' },
    { label: 'Asics', href: '/shop/brand/asics' },
    { label: 'Converse', href: '/shop/brand/converse' },
  ],
  support: [
    { label: 'Về Chúng Tôi', href: '/about' },
    { label: 'Liên Hệ', href: '/contact' },
    { label: 'Câu Hỏi Thường Gặp', href: '/faq' },
    { label: 'Chính Sách Vận Chuyển', href: '/shipping-policy' },
    { label: 'Chính Sách Đổi Trả', href: '/return-policy' },
    { label: 'Tra Cứu Đơn Hàng', href: '/track-order' },
  ],
  legal: [
    { label: 'Chính Sách Bảo Mật', href: '/privacy-policy' },
    { label: 'Điều Khoản Sử Dụng', href: '/terms' },
  ],
};

export function Footer() {
  return (
    <footer className="bg-sportx-dark text-white">
      {/* Newsletter */}
      <div className="border-b border-white/10">
        <div className="container-wide py-10">
          <div className="flex flex-col md:flex-row items-center justify-between gap-6">
            <div>
              <h3 className="text-xl font-bold mb-1">Đăng ký nhận ưu đãi</h3>
              <p className="text-white/60 text-sm">Nhận ngay voucher 10% cho đơn hàng đầu tiên</p>
            </div>
            <NewsletterForm />
          </div>
        </div>
      </div>

      {/* Main Footer */}
      <div className="container-wide py-12">
        <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-5 gap-8">
          {/* Brand */}
          <div className="col-span-2 md:col-span-4 lg:col-span-1">
            <Link href="/" className="flex items-center gap-2 mb-4">
              <div className="w-8 h-8 bg-primary rounded-lg flex items-center justify-center">
                <span className="text-white font-black text-sm">ST</span>
              </div>
              <span className="font-black text-xl tracking-tighter">
                SỨC TRẺ <span className="text-primary">SPORT</span>
              </span>
            </Link>
            <p className="text-white/60 text-sm leading-relaxed mb-4">
              Cửa hàng giày thể thao chính hãng hàng đầu Việt Nam. Cam kết 100% hàng xịn.
            </p>
            <div className="space-y-3 text-sm text-white/60">
              <div className="flex items-center gap-2">
                <MapPin className="w-4 h-4 text-primary shrink-0" />
                <span>66 Ngã ba điểm hẹn TP Thái Nguyên</span>
              </div>
              <div className="flex items-center gap-2">
                <Phone className="w-4 h-4 text-primary shrink-0" />
                <span>032 561 0190</span>
              </div>
              <div className="flex items-center gap-2">
                <Mail className="w-4 h-4 text-primary shrink-0" />
                <span>dothethaogiatot@gmail.com</span>
              </div>
              <div className="flex items-center gap-2">
                <MessageCircle className="w-4 h-4 text-primary shrink-0" />
                <span>Sức Trẻ Sport - Đồ Thể Thao Chất Giá Tốt</span>
              </div>
            </div>
          </div>

          {/* Shop */}
          <div>
            <h4 className="font-bold mb-4 text-sm uppercase tracking-wider">Mua Sắm</h4>
            <ul className="space-y-2">
              {footerLinks.shop.map((link) => (
                <li key={link.href}>
                  <Link href={link.href} className="text-sm text-white/60 hover:text-primary transition-colors">
                    {link.label}
                  </Link>
                </li>
              ))}
            </ul>
          </div>

          {/* Brands */}
          <div>
            <h4 className="font-bold mb-4 text-sm uppercase tracking-wider">Thương Hiệu</h4>
            <ul className="space-y-2">
              {footerLinks.brands.map((link) => (
                <li key={link.href}>
                  <Link href={link.href} className="text-sm text-white/60 hover:text-primary transition-colors">
                    {link.label}
                  </Link>
                </li>
              ))}
            </ul>
          </div>

          {/* Support */}
          <div>
            <h4 className="font-bold mb-4 text-sm uppercase tracking-wider">Hỗ Trợ</h4>
            <ul className="space-y-2">
              {footerLinks.support.map((link) => (
                <li key={link.href}>
                  <Link href={link.href} className="text-sm text-white/60 hover:text-primary transition-colors">
                    {link.label}
                  </Link>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>

      {/* Bottom bar */}
      <div className="border-t border-white/10">
        <div className="container-wide py-6 flex flex-col sm:flex-row items-center justify-between gap-4">
          <p className="text-sm text-white/40">
            © {new Date().getFullYear()} Sức Trẻ Sport. Tất cả quyền được bảo lưu.
          </p>
          <div className="flex items-center gap-4">
            {footerLinks.legal.map((link) => (
              <Link key={link.href} href={link.href} className="text-xs text-white/40 hover:text-white transition-colors">
                {link.label}
              </Link>
            ))}
            <div className="flex items-center gap-3">
              <a href="#" className="text-white/40 hover:text-primary transition-colors" aria-label="Facebook">
                <Facebook className="w-5 h-5" />
              </a>
              <a href="#" className="text-white/40 hover:text-primary transition-colors" aria-label="Instagram">
                <Instagram className="w-5 h-5" />
              </a>
              <a href="#" className="text-white/40 hover:text-primary transition-colors" aria-label="YouTube">
                <Youtube className="w-5 h-5" />
              </a>
            </div>
          </div>
        </div>
      </div>
    </footer>
  );
}

function NewsletterForm() {
  return (
    <form
      className="flex gap-2 w-full md:w-auto"
      onSubmit={async (e) => {
        e.preventDefault();
        const form = e.target as HTMLFormElement;
        const email = (form.elements.namedItem('email') as HTMLInputElement).value;
        try {
          const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/v1/newsletter/subscribe/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email }),
          });
          if (res.ok) {
            form.reset();
            alert('Đăng ký thành công!');
          }
        } catch {}
      }}
    >
      <input
        type="email"
        name="email"
        placeholder="Email của bạn"
        required
        className="px-4 py-2 rounded-lg bg-white/10 border border-white/20 text-white placeholder:text-white/40 focus:outline-none focus:border-primary text-sm min-w-[240px]"
      />
      <button
        type="submit"
        className="px-5 py-2 bg-primary text-white rounded-lg text-sm font-medium hover:bg-primary/90 transition-colors whitespace-nowrap"
      >
        Đăng ký
      </button>
    </form>
  );
}
