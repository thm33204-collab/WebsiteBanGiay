'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { useState, useEffect } from 'react';
import {
  ShoppingCart, Search, Heart, User, Menu, X, ChevronDown, Zap
} from 'lucide-react';
import { cn } from '@/lib/utils';
import { useAuthStore } from '@/stores/auth-store';
import { useCart } from '@/hooks/use-cart';
import { useCartStore } from '@/stores/cart-store';
import { CartDrawer } from '@/components/cart/cart-drawer';

const mainNav = [
  {
    label: 'Sản Phẩm',
    href: '/shop',
    children: [
      { label: 'Tất Cả Sản Phẩm', href: '/shop' },
      { label: 'Hàng Mới Về', href: '/shop?is_new_arrival=true' },
      { label: 'Bán Chạy Nhất', href: '/shop?is_best_seller=true' },
      { label: 'Đang Giảm Giá', href: '/shop?is_on_sale=true' },
    ],
  },
  {
    label: 'Giày Bóng Đá',
    href: '/shop?product_type=shoes&sport_type=football',
    children: [
      { label: 'Tất Cả Giày Bóng Đá', href: '/shop?product_type=shoes&sport_type=football' },
      { label: 'Giày Cỏ Nhân Tạo', href: '/shop?product_type=shoes&sport_type=football' },
      { label: 'Giày Cỏ Tự Nhiên', href: '/shop?product_type=shoes&sport_type=football' },
      { label: 'Giày Futsal', href: '/shop?product_type=shoes&sport_type=football' },
    ],
  },

  {
    label: 'Thương Hiệu',
    href: '/shop',
    children: [
      { label: 'Nike', href: '/shop?brand=nike' },
      { label: 'Adidas', href: '/shop?brand=adidas' },
      { label: 'Puma', href: '/shop?brand=puma' },
      { label: 'New Balance', href: '/shop?brand=new-balance' },
      { label: 'Asics', href: '/shop?brand=asics' },
      { label: 'Converse', href: '/shop?brand=converse' },
    ],
  },
  { label: 'Sale', href: '/shop?is_on_sale=true', highlight: true },
];

export function Header() {
  const pathname = usePathname();
  const [isScrolled, setIsScrolled] = useState(false);
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);
  const [activeDropdown, setActiveDropdown] = useState<string | null>(null);
  const { isAuthenticated, user } = useAuthStore();
  const { data: cart } = useCart();
  const { openDrawer } = useCartStore();

  useEffect(() => {
    const handleScroll = () => setIsScrolled(window.scrollY > 10);
    window.addEventListener('scroll', handleScroll);
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  const cartCount = cart?.total_items || 0;

  return (
    <>
      {/* Promo Strip */}
      <div className="bg-primary text-primary-foreground text-center py-2 text-sm font-medium">
        <span className="flex items-center justify-center gap-2">
          <Zap className="w-4 h-4" />
          MIỄN PHÍ VẬN CHUYỂN cho đơn từ 500.000đ | Code: <strong>FREESHIP</strong>
        </span>
      </div>

      <header
        className={cn(
          'sticky top-0 z-50 w-full transition-all duration-300',
          isScrolled
            ? 'bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60 border-b shadow-sm'
            : 'bg-background border-b'
        )}
      >
        <div className="container-wide">
          <div className="flex h-16 items-center justify-between gap-4">
            {/* Logo */}
            <Link href="/" className="flex items-center gap-2 shrink-0">
              <div className="w-8 h-8 bg-primary rounded-lg flex items-center justify-center">
                <span className="text-white font-black text-sm">ST</span>
              </div>
              <span className="font-black text-xl tracking-tighter hidden sm:block">
                SỨC TRẺ <span className="text-primary">SPORT</span>
              </span>
            </Link>

            {/* Desktop Navigation */}
            <nav className="hidden lg:flex items-center gap-1">
              {mainNav.map((item) => (
                <div
                  key={item.label}
                  className="relative group"
                  onMouseEnter={() => setActiveDropdown(item.label)}
                  onMouseLeave={() => setActiveDropdown(null)}
                >
                  <Link
                    href={item.href}
                    className={cn(
                      'flex items-center gap-1 px-3 py-2 text-sm font-medium rounded-md transition-colors',
                      'hover:text-primary hover:bg-accent',
                      pathname === item.href ? 'text-primary' : 'text-foreground',
                      item.highlight && 'text-primary font-bold'
                    )}
                  >
                    {item.label}
                    {item.children && <ChevronDown className="w-3 h-3 opacity-60" />}
                  </Link>

                  {/* Dropdown */}
                  {item.children && activeDropdown === item.label && (
                    <div className="absolute top-full left-0 w-48 bg-background border rounded-lg shadow-xl py-1 z-50 animate-fade-in">
                      {item.children.map((child) => (
                        <Link
                          key={child.label}
                          href={child.href}
                          className="block px-4 py-2 text-sm hover:bg-accent hover:text-primary transition-colors"
                        >
                          {child.label}
                        </Link>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </nav>

            {/* Right Actions */}
            <div className="flex items-center gap-1">
              {/* Search */}
              <Link
                href="/search"
                className="p-2 hover:bg-accent rounded-lg transition-colors"
                aria-label="Tìm kiếm"
              >
                <Search className="w-5 h-5" />
              </Link>

              {/* Wishlist */}
              {isAuthenticated && (
                <Link
                  href="/wishlist"
                  className="p-2 hover:bg-accent rounded-lg transition-colors hidden sm:block"
                  aria-label="Yêu thích"
                >
                  <Heart className="w-5 h-5" />
                </Link>
              )}

              {/* Cart */}
              <button
                onClick={openDrawer}
                className="p-2 hover:bg-accent rounded-lg transition-colors relative"
                aria-label="Giỏ hàng"
              >
                <ShoppingCart className="w-5 h-5" />
                {cartCount > 0 && (
                  <span className="absolute -top-1 -right-1 w-5 h-5 bg-primary text-primary-foreground text-xs rounded-full flex items-center justify-center font-bold">
                    {cartCount > 9 ? '9+' : cartCount}
                  </span>
                )}
              </button>

              {/* User */}
              {isAuthenticated ? (
                <Link
                  href="/account"
                  className="flex items-center gap-2 px-3 py-2 hover:bg-accent rounded-lg transition-colors text-sm font-medium hidden sm:flex"
                >
                  <User className="w-4 h-4" />
                  <span className="max-w-[100px] truncate">{user?.first_name || 'Tài khoản'}</span>
                </Link>
              ) : (
                <Link
                  href="/login"
                  className="hidden sm:flex items-center gap-1 px-4 py-2 bg-primary text-primary-foreground rounded-lg text-sm font-medium hover:bg-primary/90 transition-colors"
                >
                  Đăng nhập
                </Link>
              )}

              {/* Mobile menu toggle */}
              <button
                onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
                className="lg:hidden p-2 hover:bg-accent rounded-lg transition-colors"
                aria-label="Menu"
              >
                {isMobileMenuOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
              </button>
            </div>
          </div>
        </div>

        {/* Mobile Menu */}
        {isMobileMenuOpen && (
          <div className="lg:hidden border-t bg-background">
            <div className="container-wide py-4 space-y-1">
              {mainNav.map((item) => (
                <div key={item.label}>
                  <Link
                    href={item.href}
                    className={cn(
                      'block px-3 py-2 rounded-md text-sm font-medium transition-colors',
                      item.highlight ? 'text-primary font-bold' : 'hover:bg-accent'
                    )}
                    onClick={() => setIsMobileMenuOpen(false)}
                  >
                    {item.label}
                  </Link>
                  {item.children && (
                    <div className="ml-4 space-y-1">
                      {item.children.map((child) => (
                        <Link
                          key={child.label}
                          href={child.href}
                          className="block px-3 py-1.5 text-sm text-muted-foreground hover:text-primary transition-colors"
                          onClick={() => setIsMobileMenuOpen(false)}
                        >
                          {child.label}
                        </Link>
                      ))}
                    </div>
                  )}
                </div>
              ))}
              {!isAuthenticated && (
                <div className="flex gap-2 pt-2 border-t">
                  <Link
                    href="/login"
                    className="flex-1 text-center px-4 py-2 bg-primary text-primary-foreground rounded-lg text-sm font-medium"
                    onClick={() => setIsMobileMenuOpen(false)}
                  >
                    Đăng nhập
                  </Link>
                  <Link
                    href="/register"
                    className="flex-1 text-center px-4 py-2 border rounded-lg text-sm font-medium"
                    onClick={() => setIsMobileMenuOpen(false)}
                  >
                    Đăng ký
                  </Link>
                </div>
              )}
            </div>
          </div>
        )}
      </header>

      {/* Cart Drawer */}
      <CartDrawer />
    </>
  );
}
