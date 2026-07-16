import Link from 'next/link';
import { ArrowRight } from 'lucide-react';

const categories = [
  { name: 'Chạy Bộ', slug: 'giay-chay-bo', emoji: '🏃', color: 'from-blue-500/20 to-blue-600/10 border-blue-500/30', count: '200+ sản phẩm' },
  { name: 'Bóng Đá', slug: 'giay-bong-da', emoji: '⚽', color: 'from-emerald-500/20 to-emerald-600/10 border-emerald-500/30', count: '150+ sản phẩm' },
  { name: 'Bóng Rổ', slug: 'giay-bong-ro', emoji: '🏀', color: 'from-orange-500/20 to-orange-600/10 border-orange-500/30', count: '100+ sản phẩm' },
  { name: 'Gym & Training', slug: 'giay-tap-gym', emoji: '💪', color: 'from-purple-500/20 to-purple-600/10 border-purple-500/30', count: '180+ sản phẩm' },
  { name: 'Sneakers', slug: 'sneakers', emoji: '👟', color: 'from-rose-500/20 to-rose-600/10 border-rose-500/30', count: '300+ sản phẩm' },

];

export function FeaturedCategories() {
  return (
    <section className="container-wide py-12">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h2 className="text-3xl font-black tracking-tight">Danh Mục Nổi Bật</h2>
          <p className="text-muted-foreground mt-1">Tìm sản phẩm theo môn thể thao yêu thích</p>
        </div>
        <Link href="/shop" className="flex items-center gap-1 text-sm text-primary font-medium hover:gap-2 transition-all">
          Xem tất cả <ArrowRight className="w-4 h-4" />
        </Link>
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-4">
        {categories.map((cat) => (
          <Link
            key={cat.slug}
            href={`/shop/category/${cat.slug}`}
            className={`group relative rounded-2xl border bg-gradient-to-br ${cat.color} p-4 text-center hover:shadow-lg transition-all duration-300 hover:-translate-y-1`}
          >
            <div className="text-4xl mb-3 transition-transform duration-300 group-hover:scale-110">
              {cat.emoji}
            </div>
            <h3 className="font-bold text-sm">{cat.name}</h3>
            <p className="text-xs text-muted-foreground mt-0.5">{cat.count}</p>
          </Link>
        ))}
      </div>
    </section>
  );
}
