'use client';

import { useSearchParams, useRouter, usePathname } from 'next/navigation';
import { useState, Suspense } from 'react';
import { useProducts } from '@/hooks/use-products';
import { ProductCard, ProductCardSkeleton } from '@/components/products/product-card';
import { Filter, ChevronDown, Check, LayoutGrid } from 'lucide-react';
import { cn } from '@/lib/utils';

// We wrap the component using search params in a suspense boundary
function ShopContent() {
  const searchParams = useSearchParams();
  const router = useRouter();
  const pathname = usePathname();

  // Parse filters from URL
  const filters = {
    brand: searchParams.get('brand') || undefined,
    category: searchParams.get('category') || undefined,
    gender: searchParams.get('gender') || undefined,
    is_new_arrival: searchParams.get('is_new_arrival') || undefined,
    is_on_sale: searchParams.get('is_on_sale') || undefined,
    sport_type: searchParams.get('sport_type') || undefined,
    product_type: searchParams.get('product_type') || undefined,
    ordering: searchParams.get('ordering') || '-created_at',
    search: searchParams.get('q') || undefined,
    page: searchParams.get('page') || '1',
  };

  const { data, isLoading } = useProducts(filters);
  const [isFilterOpen, setIsFilterOpen] = useState(false);

  const updateFilter = (key: string, value: string | null) => {
    const params = new URLSearchParams(searchParams.toString());
    if (value) {
      params.set(key, value);
    } else {
      params.delete(key);
    }
    // Reset page to 1 when filters change (except when paginating)
    if (key !== 'page') {
      params.set('page', '1');
    }
    router.push(`${pathname}?${params.toString()}`);
  };

  return (
    <div className="container-wide py-8">
      {/* Header */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-end gap-4 mb-8">
        <div>
          <h1 className="text-3xl font-black tracking-tight">
            {filters.search 
              ? `Kết quả cho "${filters.search}"`
              : filters.category 
                ? 'Sản Phẩm Theo Danh Mục'
                : filters.brand
                  ? 'Sản Phẩm Theo Thương Hiệu'
                  : 'Tất Cả Sản Phẩm'}
          </h1>
          <p className="text-muted-foreground mt-1 text-sm">
            Hiển thị {data?.results.length || 0} trên tổng số {data?.count || 0} sản phẩm
          </p>
        </div>

        <div className="flex items-center gap-2 w-full md:w-auto">
          {/* Mobile filter toggle */}
          <button
            onClick={() => setIsFilterOpen(!isFilterOpen)}
            className="md:hidden flex items-center justify-center gap-2 flex-1 border rounded-lg px-4 py-2 hover:bg-accent focus:bg-accent"
          >
            <Filter className="w-4 h-4" />
            Lọc
          </button>

          {/* Sort dropdown */}
          <div className="relative group flex-1 md:w-48">
            <select
              value={filters.ordering}
              onChange={(e) => updateFilter('ordering', e.target.value)}
              className="w-full appearance-none border rounded-lg pl-4 pr-10 py-2 bg-background focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent text-sm"
            >
              <option value="-created_at">Mới nhất</option>
              <option value="effective_price">Giá: Thấp đến Cao</option>
              <option value="-effective_price">Giá: Cao xuống Thấp</option>
              <option value="-average_rating">Đánh giá cao</option>
              <option value="-view_count">Xem nhiều nhất</option>
            </select>
            <ChevronDown className="absolute right-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground pointer-events-none" />
          </div>
        </div>
      </div>

      <div className="flex flex-col md:flex-row gap-8">
        {/* Sidebar Filters */}
        <aside
          className={cn(
            'md:w-64 shrink-0 transition-all duration-300',
            isFilterOpen ? 'block' : 'hidden md:block'
          )}
        >
          <div className="sticky top-24 space-y-6">
            <div className="border rounded-xl p-5 shadow-sm space-y-6 bg-card">
              <div className="flex items-center gap-2 pb-4 border-b">
                <Filter className="w-5 h-5 text-primary" />
                <h3 className="font-bold text-lg">Bộ Lọc</h3>
              </div>

              {/* Gender Filter */}
              <div>
                <h4 className="font-semibold text-sm mb-3">Giới tính</h4>
                <div className="space-y-2">
                  {[
                    { label: 'Tất cả', value: null },
                    { label: 'Nam', value: 'men' },
                    { label: 'Nữ', value: 'women' },
                    { label: 'Unisex', value: 'unisex' },
                  ].map((g) => (
                    <label key={g.value || 'all'} className="flex items-center gap-2 cursor-pointer group">
                      <div className={cn(
                        "w-4 h-4 rounded border flex items-center justify-center transition-colors",
                         filters.gender === g.value ? "bg-primary border-primary" : "border-muted-foreground group-hover:border-primary"
                      )}>
                        {filters.gender === g.value && <Check className="w-3 h-3 text-white" />}
                      </div>
                      <span className={cn("text-sm", filters.gender === g.value && "font-medium text-foreground")}>
                        {g.label}
                      </span>
                      <input
                        type="radio"
                        className="hidden"
                        checked={filters.gender === g.value}
                        onChange={() => updateFilter('gender', g.value)}
                      />
                    </label>
                  ))}
                </div>
              </div>

              {/* Status Filters */}
              <div className="space-y-3 pt-4 border-t">
                 <label className="flex items-center justify-between cursor-pointer group">
                  <span className="text-sm font-medium">Đang Khuyến Mãi</span>
                  <div className={cn(
                    "w-10 h-5 rounded-full transition-colors relative",
                    filters.is_on_sale === 'true' ? "bg-primary" : "bg-muted"
                  )}>
                    <div className={cn(
                      "absolute top-0.5 w-4 h-4 bg-white rounded-full transition-transform",
                      filters.is_on_sale === 'true' ? "left-[22px]" : "left-0.5"
                    )} />
                  </div>
                  <input
                    type="checkbox"
                    className="hidden"
                    checked={filters.is_on_sale === 'true'}
                    onChange={(e) => updateFilter('is_on_sale', e.target.checked ? 'true' : null)}
                  />
                </label>

                <label className="flex items-center justify-between cursor-pointer group">
                  <span className="text-sm font-medium">Hàng Mới Về</span>
                  <div className={cn(
                    "w-10 h-5 rounded-full transition-colors relative",
                    filters.is_new_arrival === 'true' ? "bg-primary" : "bg-muted"
                  )}>
                    <div className={cn(
                      "absolute top-0.5 w-4 h-4 bg-white rounded-full transition-transform",
                      filters.is_new_arrival === 'true' ? "left-[22px]" : "left-0.5"
                    )} />
                  </div>
                  <input
                    type="checkbox"
                    className="hidden"
                    checked={filters.is_new_arrival === 'true'}
                    onChange={(e) => updateFilter('is_new_arrival', e.target.checked ? 'true' : null)}
                  />
                </label>
              </div>

              <button
                onClick={() => router.push(pathname)}
                className="w-full py-2 text-sm text-muted-foreground hover:text-foreground font-medium border rounded-lg"
              >
                Xóa Bộ Lọc
              </button>
            </div>
          </div>
        </aside>

        {/* Product Grid */}
        <div className="flex-1">
          {isLoading ? (
            <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
              {Array(8).fill(0).map((_, i) => (
                <ProductCardSkeleton key={i} />
              ))}
            </div>
          ) : data?.results.length === 0 ? (
            <div className="flex flex-col items-center justify-center py-20 text-center border rounded-2xl bg-card border-dashed">
              <LayoutGrid className="w-16 h-16 text-muted border-primary" />
              <h3 className="text-lg font-bold mt-4">Không tìm thấy sản phẩm</h3>
              <p className="text-muted-foreground text-sm mt-1 mb-6 max-w-sm">
                Chúng tôi không tìm thấy sản phẩm nào phù hợp với điều kiện lọc của bạn.
              </p>
              <button
                onClick={() => router.push(pathname)}
                className="bg-primary text-primary-foreground px-6 py-2 rounded-lg font-medium hover:bg-primary/90"
              >
                Xóa Bộ Lọc
              </button>
            </div>
          ) : (
            <>
              <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
                {data?.results.map((product) => (
                  <ProductCard key={product.id} product={product} />
                ))}
              </div>

              {/* Pagination */}
              {data && data.total_pages > 1 && (
                <div className="flex justify-center mt-12 gap-2">
                  {Array.from({ length: data.total_pages }).map((_, i) => (
                    <button
                      key={i}
                      onClick={() => updateFilter('page', (i + 1).toString())}
                      className={cn(
                        "w-10 h-10 rounded-xl font-bold flex items-center justify-center transition-colors",
                         data.current_page === i + 1 
                          ? "bg-primary text-primary-foreground" 
                          : "bg-muted text-muted-foreground hover:bg-accent hover:text-foreground"
                      )}
                    >
                      {i + 1}
                    </button>
                  ))}
                </div>
              )}
            </>
          )}
        </div>
      </div>
    </div>
  );
}

export default function ShopPage() {
  return (
    <Suspense fallback={<div className="container-wide py-12"><div className="w-full h-8 skeleton mb-8" /><div className="grid grid-cols-4 gap-4"><div className="skeleton h-[400px]" /><div className="skeleton h-[400px]" /><div className="skeleton h-[400px]" /><div className="skeleton h-[400px]" /></div></div>}>
      <ShopContent />
    </Suspense>
  );
}
