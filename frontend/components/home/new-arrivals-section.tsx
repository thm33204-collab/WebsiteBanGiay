'use client';
import Link from 'next/link';
import { ArrowRight, Sparkles } from 'lucide-react';
import { useNewArrivals } from '@/hooks/use-products';
import { ProductCard, ProductCardSkeleton } from '@/components/products/product-card';

export function NewArrivalsSection() {
  const { data: products, isLoading } = useNewArrivals();

  return (
    <section className="container-wide py-12">
      <div className="flex items-center justify-between mb-8">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <Sparkles className="w-5 h-5 text-primary" />
            <span className="text-sm font-bold text-primary uppercase tracking-wider">Vừa Ra Mắt</span>
          </div>
          <h2 className="text-3xl font-black tracking-tight">Hàng Mới Về</h2>
        </div>
        <Link href="/shop?is_new_arrival=true" className="flex items-center gap-1 text-sm text-primary font-medium hover:gap-2 transition-all">
          Xem tất cả <ArrowRight className="w-4 h-4" />
        </Link>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-4">
        {isLoading
          ? Array(5).fill(0).map((_, i) => <ProductCardSkeleton key={i} />)
          : (products || []).slice(0, 10).map((product) => (
              <ProductCard key={product.id} product={product} />
            ))}
      </div>
    </section>
  );
}
