'use client';

import Link from 'next/link';
import { ArrowRight, Zap, TrendingUp, Shield } from 'lucide-react';

const slides = [
  {
    id: 1,
    badge: '🔥 Flash Sale',
    title: 'Nike Air Zoom',
    subtitle: 'Pegasus 40',
    description: 'Đệm không khí React thế hệ mới. Nhẹ hơn, bền hơn, nhanh hơn.',
    cta: { text: 'Khám Phá Ngay', href: '/product/pegasus-40' },
    ctaSecondary: { text: 'Xem Tất Cả', href: '/shop/brand/nike' },
    accentColor: '#E11D48',
    bgGradient: 'from-slate-950 via-slate-900 to-slate-800',
    textAccent: 'text-rose-500',
    stats: [
      { label: 'Nhẹ hơn', value: '20%' },
      { label: 'Đệm tốt hơn', value: '35%' },
      { label: 'Bền hơn', value: '2x' },
    ],
  },
  {
    id: 2,
    badge: '⚡ New Arrival',
    title: 'Adidas Ultraboost',
    subtitle: '23 Running',
    description: 'Công nghệ BOOST — năng lượng phản hồi trong từng bước chạy.',
    cta: { text: 'Mua Ngay', href: '/product/ultraboost-23' },
    ctaSecondary: { text: 'Xem Adidas', href: '/shop/brand/adidas' },
    accentColor: '#2563EB',
    bgGradient: 'from-blue-950 via-slate-900 to-slate-800',
    textAccent: 'text-blue-400',
    stats: [
      { label: 'Năng lượng', value: '+40%' },
      { label: 'Rating', value: '4.9★' },
      { label: 'Đã bán', value: '500+' },
    ],
  },
];

export function HeroSection() {
  return (
    <section className="relative bg-slate-950 overflow-hidden">
      <div className="container-wide py-12 lg:py-20">
        <div className="grid lg:grid-cols-2 gap-8 items-center">
          {/* Content */}
          <div className="space-y-6 text-white order-2 lg:order-1">
            {/* Badge */}
            <span className="inline-flex items-center gap-2 bg-primary/20 border border-primary/30 text-primary px-3 py-1.5 rounded-full text-sm font-bold">
              <Zap className="w-4 h-4" />
              Hàng Chính Hãng 100%
            </span>

            <div>
              <h1 className="text-5xl lg:text-7xl font-black tracking-tighter leading-none">
                THỂ THAO
                <span className="block text-primary">ĐỈNH CAO</span>
              </h1>
              <p className="text-lg text-white/70 mt-4 max-w-md leading-relaxed">
                Hơn <strong className="text-white">1.000+ sản phẩm</strong> chính hãng từ Nike, Adidas, Puma và nhiều thương hiệu hàng đầu thế giới.
              </p>
            </div>

            {/* Stats */}
            <div className="grid grid-cols-3 gap-4">
              {[
                { value: '1000+', label: 'Sản phẩm' },
                { value: '50K+', label: 'Khách hàng' },
                { value: '4.9★', label: 'Đánh giá' },
              ].map((stat) => (
                <div key={stat.label} className="text-center p-3 rounded-xl bg-white/5 border border-white/10">
                  <div className="text-xl font-black text-primary">{stat.value}</div>
                  <div className="text-xs text-white/50 mt-0.5">{stat.label}</div>
                </div>
              ))}
            </div>

            {/* CTAs */}
            <div className="flex flex-wrap gap-3">
              <Link
                href="/shop"
                className="inline-flex items-center gap-2 bg-primary text-white px-6 py-3.5 rounded-xl font-bold text-base hover:bg-primary/90 transition-all shadow-lg shadow-primary/30"
              >
                Mua Sắm Ngay
                <ArrowRight className="w-5 h-5" />
              </Link>
              <Link
                href="/shop?is_on_sale=true"
                className="inline-flex items-center gap-2 border border-white/20 text-white px-6 py-3.5 rounded-xl font-bold text-base hover:bg-white/10 transition-all"
              >
                <Zap className="w-5 h-5 text-primary" />
                Xem Khuyến Mãi
              </Link>
            </div>

            {/* Trust signals */}
            <div className="flex flex-wrap items-center gap-4 text-sm text-white/50">
              <span className="flex items-center gap-1.5">
                <Shield className="w-4 h-4 text-emerald-400" />
                Bảo hành chính hãng
              </span>
              <span className="flex items-center gap-1.5">
                <TrendingUp className="w-4 h-4 text-blue-400" />
                Miễn phí vận chuyển &gt; 500K
              </span>
            </div>
          </div>

          {/* Visual */}
          <div className="order-1 lg:order-2 relative">
            <div className="relative aspect-square max-w-lg mx-auto">
              {/* Glow effect */}
              <div className="absolute inset-0 bg-primary/20 rounded-full blur-3xl" />
              {/* Hero image placeholder */}
              <div className="relative rounded-3xl overflow-hidden bg-gradient-to-br from-white/5 to-white/0 border border-white/10 h-full flex items-center justify-center">
                <div className="text-center space-y-4 p-8">
                  <div className="w-32 h-32 bg-primary/20 rounded-full flex items-center justify-center mx-auto">
                    <span className="text-6xl">👟</span>
                  </div>
                  <div className="text-white/40 text-sm">
                    Cập nhật ảnh hero banner trong Admin
                  </div>
                  {/* Feature chips */}
                  <div className="flex flex-wrap justify-center gap-2">
                    {['Nike', 'Adidas', 'Puma', 'New Balance', 'Asics'].map((brand) => (
                      <Link
                        key={brand}
                        href={`/shop/brand/${brand.toLowerCase().replace(' ', '-')}`}
                        className="text-xs bg-white/10 hover:bg-white/20 transition-colors text-white px-3 py-1.5 rounded-full font-medium"
                      >
                        {brand}
                      </Link>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Bottom wave */}
      <div className="h-8 bg-gradient-to-b from-slate-950 to-background" />
    </section>
  );
}
