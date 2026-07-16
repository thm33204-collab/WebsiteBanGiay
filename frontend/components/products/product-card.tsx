'use client';

import Image from 'next/image';
import Link from 'next/link';
import { Heart, ShoppingCart, Star, TrendingUp, Zap } from 'lucide-react';
import { cn, formatPrice, getMediaUrl } from '@/lib/utils';
import { useAddToCart } from '@/hooks/use-cart';
import { useAuthStore } from '@/stores/auth-store';
import type { ProductListItem } from '@/types';

interface ProductCardProps {
  product: ProductListItem;
  className?: string;
}

export function ProductCard({ product, className }: ProductCardProps) {
  const addToCart = useAddToCart();
  const { isAuthenticated } = useAuthStore();

  const discountPct = product.sale_price
    ? Math.round(
        ((parseFloat(product.base_price) - parseFloat(product.sale_price)) /
          parseFloat(product.base_price)) *
          100
      )
    : 0;

  const handleAddToCart = (e: React.MouseEvent) => {
    e.preventDefault();
    e.stopPropagation();
    // Add the first available variant
    if (product.available_sizes?.length > 0) {
      // We don't have variant IDs in list view — redirect to product page
      window.location.href = `/product/${product.slug}`;
    }
  };

  return (
    <Link href={`/product/${product.slug}`} className={cn('group block', className)}>
      <div className="bg-card rounded-2xl overflow-hidden product-card border border-border/50 hover:border-border">
        {/* Image */}
        <div className="relative aspect-square overflow-hidden bg-muted">
          {product.primary_image_url ? (
            <Image
              src={getMediaUrl(product.primary_image_url)}
              alt={product.name}
              fill
              className="object-cover transition-transform duration-500 group-hover:scale-105"
              sizes="(max-width: 640px) 50vw, (max-width: 1024px) 33vw, 25vw"
            />
          ) : (
            <div className="w-full h-full flex items-center justify-center">
              <ShoppingCart className="w-12 h-12 text-muted-foreground/20" />
            </div>
          )}

          {/* Badges */}
          <div className="absolute top-2 left-2 flex flex-col gap-1">
            {product.is_new_arrival && (
              <span className="text-xs font-bold bg-emerald-500 text-white px-2 py-0.5 rounded-md">
                MỚI
              </span>
            )}
            {discountPct > 0 && (
              <span className="text-xs font-bold bg-primary text-primary-foreground px-2 py-0.5 rounded-md">
                -{discountPct}%
              </span>
            )}
            {product.is_best_seller && (
              <span className="text-xs font-bold bg-amber-500 text-white px-2 py-0.5 rounded-md flex items-center gap-1">
                <TrendingUp className="w-3 h-3" /> HOT
              </span>
            )}
          </div>

          {/* Out of stock overlay */}
          {!product.is_in_stock && (
            <div className="absolute inset-0 bg-background/70 flex items-center justify-center">
              <span className="text-sm font-bold text-muted-foreground bg-background/90 px-3 py-1 rounded-full">
                Hết hàng
              </span>
            </div>
          )}

          {/* Add to cart overlay */}
          <div className="absolute bottom-2 inset-x-2 opacity-0 group-hover:opacity-100 transition-all duration-200 translate-y-2 group-hover:translate-y-0">
            <button
              onClick={handleAddToCart}
              className="w-full bg-primary/95 hover:bg-primary text-primary-foreground text-xs font-bold py-2 px-3 rounded-xl flex items-center justify-center gap-2 backdrop-blur-sm"
            >
              <ShoppingCart className="w-3.5 h-3.5" />
              Thêm vào giỏ
            </button>
          </div>
        </div>

        {/* Info */}
        <div className="p-3 space-y-1.5">
          <div className="flex items-start justify-between gap-1">
            <div className="flex-1 min-w-0">
              <p className="text-xs text-muted-foreground font-medium">{product.brand_name}</p>
              <h3 className="font-semibold text-sm line-clamp-2 leading-tight">{product.name}</h3>
            </div>
            {isAuthenticated && (
              <button
                className="p-1 text-muted-foreground hover:text-primary transition-colors shrink-0"
                aria-label="Thêm vào yêu thích"
                onClick={(e) => {
                  e.preventDefault();
                  e.stopPropagation();
                }}
              >
                <Heart className="w-4 h-4" />
              </button>
            )}
          </div>

          {/* Rating */}
          {product.review_count > 0 && (
            <div className="flex items-center gap-1">
              <Star className="w-3 h-3 fill-amber-400 text-amber-400" />
              <span className="text-xs font-medium">{product.average_rating.toFixed(1)}</span>
              <span className="text-xs text-muted-foreground">({product.review_count})</span>
            </div>
          )}

          {/* Sizes */}
          {product.available_sizes && product.available_sizes.length > 0 && (
            <div className="flex flex-wrap gap-1">
              {product.available_sizes.slice(0, 5).map((size) => (
                <span
                  key={size}
                  className="text-xs border border-border rounded px-1.5 py-0.5 text-muted-foreground"
                >
                  {size}
                </span>
              ))}
              {product.available_sizes.length > 5 && (
                <span className="text-xs text-muted-foreground">+{product.available_sizes.length - 5}</span>
              )}
            </div>
          )}

          {/* Price */}
          <div className="flex items-center gap-2 pt-0.5">
            <span className={cn('font-bold text-base', product.sale_price ? 'text-primary' : 'text-foreground')}>
              {formatPrice(product.effective_price)}
            </span>
            {product.sale_price && (
              <span className="text-xs line-through text-muted-foreground">
                {formatPrice(product.base_price)}
              </span>
            )}
          </div>
        </div>
      </div>
    </Link>
  );
}

export function ProductCardSkeleton() {
  return (
    <div className="bg-card rounded-2xl overflow-hidden border border-border/50">
      <div className="skeleton aspect-square" />
      <div className="p-3 space-y-2">
        <div className="skeleton h-3 w-1/3" />
        <div className="skeleton h-4 w-3/4" />
        <div className="skeleton h-3 w-1/2" />
        <div className="skeleton h-5 w-1/3" />
      </div>
    </div>
  );
}
