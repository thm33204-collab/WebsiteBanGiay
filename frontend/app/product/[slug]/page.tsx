'use client';

import { useState, useMemo } from 'react';
import Image from 'next/image';
import Link from 'next/link';
import { notFound } from 'next/navigation';
import { Check, Heart, Minus, Plus, Share2, Shield, ShoppingCart, Star, Truck } from 'lucide-react';
import { useProductDetail, useRelatedProducts } from '@/hooks/use-products';
import { useAddToCart } from '@/hooks/use-cart';
import { useAuthStore } from '@/stores/auth-store';
import { ProductCard, ProductCardSkeleton } from '@/components/products/product-card';
import { cn, formatPrice, getMediaUrl } from '@/lib/utils';
import type { ProductVariant } from '@/types';

export default function ProductDetailPage({ params }: { params: { slug: string } }) {
  const { data: product, isLoading, error } = useProductDetail(params.slug);
  const { data: relatedProducts } = useRelatedProducts(product?.id || '');
  const addToCart = useAddToCart();
  const { isAuthenticated } = useAuthStore();

  const [activeImageIndex, setActiveImageIndex] = useState(0);
  const [selectedSize, setSelectedSize] = useState<string | null>(null);
  const [selectedColor, setSelectedColor] = useState<string | null>(null);
  const [quantity, setQuantity] = useState(1);
  const [activeTab, setActiveTab] = useState<'desc' | 'specs' | 'shipping'>('desc');

  // Compute unique sizes and colors
  const sizes = useMemo(() => {
    if (!product) return [];
    return Array.from(new Set(product.variants.map((v) => v.size))).filter(Boolean);
  }, [product]);

  const colors = useMemo(() => {
    if (!product) return [];
    const colorMap = new Map();
    product.variants.forEach((v) => {
      if (v.color && !colorMap.has(v.color)) {
        colorMap.set(v.color, v.color_hex);
      }
    });
    return Array.from(colorMap.entries()).map(([color, hex]) => ({ color, hex }));
  }, [product]);

  // Find selected variant
  const selectedVariant = useMemo(() => {
    if (!product || (!selectedSize && !selectedColor)) return null;
    return product.variants.find(
      (v) => (!selectedSize || v.size === selectedSize) && (!selectedColor || v.color === selectedColor)
    );
  }, [product, selectedSize, selectedColor]);

  // Pre-select if only one option exists
  useMemo(() => {
    if (sizes.length === 1 && !selectedSize) setSelectedSize(sizes[0]);
    if (colors.length === 1 && !selectedColor) setSelectedColor(colors[0].color);
  }, [sizes, colors]);

  const handleAddToCart = () => {
    if (!selectedVariant) {
      alert('Vui lòng chọn Kích thước và Màu sắc');
      return;
    }
    if (selectedVariant.stock_quantity < quantity) {
      alert(`Chỉ còn ${selectedVariant.stock_quantity} sản phẩm trong kho`);
      return;
    }
    addToCart.mutate({ variantId: selectedVariant.id, quantity });
  };

  if (isLoading) {
    return (
      <div className="container-wide py-12">
        <div className="grid md:grid-cols-2 gap-12">
          <div className="skeleton aspect-square rounded-3xl" />
          <div className="space-y-6">
            <div className="skeleton h-10 w-3/4" />
            <div className="skeleton h-6 w-1/3" />
            <div className="skeleton h-32 w-full mt-8" />
            <div className="skeleton h-14 w-full mt-8" />
          </div>
        </div>
      </div>
    );
  }

  if (error || !product) {
    return notFound();
  }

  const images = product.images?.length ? product.images : [{ id: 'primary', image_url: product.primary_image_url || '', alt_text: product.name }];
  const mainImage = images[activeImageIndex];

  return (
    <div className="bg-muted/10 pb-20">
      {/* Breadcrumb */}
      <div className="container-wide py-4 text-sm text-muted-foreground">
        <Link href="/" className="hover:text-primary">Trang chủ</Link>
        <span className="mx-2">/</span>
        <Link href={`/shop/category/${product.category.slug}`} className="hover:text-primary">{product.category.name}</Link>
        <span className="mx-2">/</span>
        <span className="text-foreground font-medium">{product.name}</span>
      </div>

      <div className="container-wide">
        <div className="bg-card border rounded-3xl p-6 lg:p-10 shadow-sm">
          <div className="grid lg:grid-cols-2 gap-12">
            
            {/* 1. Image Gallery */}
            <div className="space-y-4">
              <div className="relative aspect-square rounded-2xl overflow-hidden bg-muted border border-border/50 group">
                {mainImage?.image_url ? (
                  <Image
                    src={getMediaUrl(mainImage.image_url)}
                    alt={mainImage.alt_text || product.name}
                    fill
                    className="object-cover transition-transform duration-500 group-hover:scale-105"
                  />
                ) : (
                  <div className="absolute inset-0 flex flex-col items-center justify-center text-muted-foreground/30">
                    <ShoppingCart className="w-16 h-16 mb-2" />
                    <span>No image</span>
                  </div>
                )}
                {product.sale_price && (
                  <div className="absolute top-4 left-4 font-bold bg-primary text-primary-foreground px-3 py-1 rounded-lg text-sm">
                    GIẢM {product.discount_percentage}%
                  </div>
                )}
              </div>
              
              {/* Thumbnails */}
              {images.length > 1 && (
                <div className="flex gap-4 overflow-x-auto pb-2 scrollbar-thin">
                  {images.map((img, idx) => (
                    <button
                      key={img.id}
                      onClick={() => setActiveImageIndex(idx)}
                      className={cn(
                        "relative w-20 h-20 rounded-xl overflow-hidden shrink-0 border-2 transition-all",
                        activeImageIndex === idx ? "border-primary" : "border-transparent opacity-70 hover:opacity-100"
                      )}
                    >
                      <Image src={getMediaUrl(img.image_url)} alt="Thumbnail" fill className="object-cover" />
                    </button>
                  ))}
                </div>
              )}
            </div>

            {/* 2. Product Info */}
            <div className="flex flex-col">
              {/* Header */}
              <div className="mb-6 border-b pb-6">
                <Link href={`/shop/brand/${product.brand.slug}`} className="text-primary font-bold text-sm tracking-wider uppercase mb-2 inline-block hover:underline">
                  {product.brand.name}
                </Link>
                <h1 className="text-3xl lg:text-4xl font-black tracking-tight leading-tight mb-4">
                  {product.name}
                </h1>
                
                <div className="flex items-center gap-6">
                  <div className="flex items-baseline gap-3">
                    <span className="text-3xl font-black text-primary">
                      {formatPrice(selectedVariant?.effective_price || product.effective_price)}
                    </span>
                    {product.sale_price && (!selectedVariant || selectedVariant.price_override === null) && (
                      <span className="text-lg text-muted-foreground line-through font-medium">
                        {formatPrice(product.base_price)}
                      </span>
                    )}
                  </div>
                  {product.review_count > 0 && (
                     <div className="flex items-center gap-1.5 pl-6 border-l">
                      <Star className="w-5 h-5 fill-amber-400 text-amber-400" />
                      <span className="font-bold">{product.average_rating.toFixed(1)}</span>
                      <a href="#reviews" className="text-sm text-muted-foreground hover:underline">
                        ({product.review_count} đánh giá)
                      </a>
                    </div>
                  )}
                </div>
              </div>

              <div className="text-muted-foreground mb-8 text-sm leading-relaxed">
                {product.short_description}
              </div>

              {/* Variants Selector */}
              <div className="space-y-6 mb-8 flex-1">
                {/* Colors */}
                {colors.length > 0 && (
                  <div>
                    <div className="flex justify-between items-center mb-3">
                      <span className="font-bold text-sm">Màu sắc: <span className="font-medium text-muted-foreground ml-1">{selectedColor || 'Chưa chọn'}</span></span>
                    </div>
                    <div className="flex flex-wrap gap-3">
                      {colors.map((c) => (
                        <button
                          key={c.color}
                          onClick={() => setSelectedColor(c.color)}
                          className={cn(
                            "w-10 h-10 rounded-full border-2 focus:outline-none focus:ring-2 focus:ring-offset-2 flex items-center justify-center transition-all",
                            selectedColor === c.color ? "border-foreground ring-foreground" : "border-transparent hover:border-border"
                          )}
                          style={{ backgroundColor: c.hex || '#ccc' }}
                          title={c.color}
                        >
                          {selectedColor === c.color && (
                            <Check className={cn("w-4 h-4", ['#ffffff', '#fff'].includes((c.hex||'').toLowerCase()) ? 'text-black' : 'text-white')} />
                          )}
                        </button>
                      ))}
                    </div>
                  </div>
                )}

                {/* Sizes */}
                {sizes.length > 0 && (
                  <div>
                    <div className="flex justify-between items-center mb-3">
                      <span className="font-bold text-sm">Kích cỡ: <span className="font-medium text-muted-foreground ml-1">{selectedVariant?.stock_quantity === 0 ? '(Hết hàng)' : selectedSize || 'Chưa chọn'}</span></span>
                      <button className="text-xs text-primary font-medium hover:underline">Bảng size</button>
                    </div>
                    <div className="flex flex-wrap gap-2">
                      {sizes.map((size) => {
                        // Check if combination is strictly in stock
                        const variantWithThisSize = product.variants.find(
                          (v) => v.size === size && (!selectedColor || v.color === selectedColor)
                        );
                        const isOutOfStock = variantWithThisSize && variantWithThisSize.stock_quantity === 0;

                        return (
                          <button
                            key={size}
                            onClick={() => setSelectedSize(size)}
                            disabled={isOutOfStock}
                            className={cn(
                              "min-w-14 h-10 px-3 rounded-lg border font-bold text-sm flex items-center justify-center transition-all",
                              selectedSize === size 
                                ? "bg-foreground text-background border-foreground" 
                                : isOutOfStock 
                                  ? "opacity-40 cursor-not-allowed bg-muted" 
                                  : "bg-background hover:border-foreground"
                            )}
                          >
                           {size}
                          </button>
                        );
                      })}
                    </div>
                  </div>
                )}
              </div>

              {/* Actions */}
              <div className="space-y-4">
                <div className="flex items-center gap-4">
                  {/* Quantity */}
                  <div className="flex items-center border rounded-xl h-14 w-32 bg-background">
                    <button onClick={() => setQuantity(Math.max(1, quantity - 1))} className="flex-1 flex justify-center hover:text-primary transition-colors"><Minus className="w-4 h-4" /></button>
                    <span className="font-bold text-lg w-8 text-center">{quantity}</span>
                    <button onClick={() => setQuantity(quantity + 1)} className="flex-1 flex justify-center hover:text-primary transition-colors"><Plus className="w-4 h-4" /></button>
                  </div>
                  
                  {/* Add to cart */}
                  <button
                    onClick={handleAddToCart}
                    disabled={Boolean((!selectedColor && colors.length > 0) || (!selectedSize && sizes.length > 0) || (selectedVariant && selectedVariant.stock_quantity === 0))}
                    className="flex-1 bg-primary text-primary-foreground h-14 rounded-xl font-bold text-lg flex items-center justify-center gap-2 hover:bg-primary/90 transition-all disabled:opacity-50 disabled:cursor-not-allowed shadow-lg shadow-primary/20"
                  >
                    <ShoppingCart className="w-5 h-5" />
                    {selectedVariant && selectedVariant.stock_quantity === 0 ? 'Hết Hàng' : 'Thêm Vào Giỏ'}
                  </button>
                  
                  {/* Wishlist */}
                  {isAuthenticated && (
                     <button className="w-14 h-14 border rounded-xl flex items-center justify-center bg-background hover:bg-accent hover:text-primary transition-colors shrink-0">
                      <Heart className="w-5 h-5" />
                    </button>
                  )}
                </div>

                <div className="grid grid-cols-2 gap-4 pt-6 border-t text-sm text-muted-foreground">
                  <div className="flex items-center gap-2"><Truck className="w-4 h-4 text-primary" /> <span>Giao hàng toàn quốc</span></div>
                  <div className="flex items-center gap-2"><Shield className="w-4 h-4 text-primary" /> <span>Bảo hành chính hãng</span></div>
                  <div className="flex items-center gap-2"><Check className="w-4 h-4 text-primary" /> <span>Đổi trả 30 ngày</span></div>
                  <div className="flex items-center gap-2 cursor-pointer hover:text-foreground transition-colors"><Share2 className="w-4 h-4 text-primary" /> <span>Chia sẻ sản phẩm</span></div>
                </div>
              </div>

            </div>
          </div>
        </div>

        {/* Tabs - Details & Specs */}
        <div className="mt-8 bg-card border rounded-3xl p-6 lg:p-10 shadow-sm">
          <div className="flex items-center gap-8 border-b pb-4 mb-8 overflow-x-auto">
            <button 
              className={cn("font-bold text-lg pb-4 -mb-4 whitespace-nowrap", activeTab === 'desc' ? "text-primary border-b-2 border-primary" : "text-muted-foreground hover:text-foreground")}
              onClick={() => setActiveTab('desc')}
            >
              Mô tả Sản phẩm
            </button>
            <button 
              className={cn("font-bold text-lg pb-4 -mb-4 whitespace-nowrap", activeTab === 'specs' ? "text-primary border-b-2 border-primary" : "text-muted-foreground hover:text-foreground")}
              onClick={() => setActiveTab('specs')}
            >
              Thông số Kỹ thuật
            </button>
            <button 
              className={cn("font-bold text-lg pb-4 -mb-4 whitespace-nowrap", activeTab === 'shipping' ? "text-primary border-b-2 border-primary" : "text-muted-foreground hover:text-foreground")}
              onClick={() => setActiveTab('shipping')}
            >
              Giao hàng & Đổi trả
            </button>
          </div>

          <div className="prose prose-sm md:prose-base dark:prose-invert max-w-none">
            {activeTab === 'desc' && (
              <div className="space-y-4 text-muted-foreground">
                <p className="whitespace-pre-line">{product.description}</p>
                {product.features_list && product.features_list.length > 0 && (
                  <ul className="grid sm:grid-cols-2 gap-2 mt-4 list-none pl-0">
                    {product.features_list.map((f, i) => (
                       <li key={i} className="flex items-start gap-2"><Check className="w-5 h-5 text-emerald-500 shrink-0 mt-0.5" /> <span>{f}</span></li>
                    ))}
                  </ul>
                )}
              </div>
            )}

            {activeTab === 'specs' && (
              <div className="overflow-x-auto">
                <table className="w-full text-sm text-left">
                  <tbody>
                    {product.specifications.map((s, i) => (
                      <tr key={s.name} className={i % 2 === 0 ? "bg-muted/50" : ""}>
                        <th className="py-3 px-4 font-bold w-1/3">{s.name}</th>
                        <td className="py-3 px-4 text-muted-foreground">{s.value}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}

            {activeTab === 'shipping' && (
              <div className="space-y-4 text-muted-foreground">
                <p>{product.shipping_info || "Miễn phí giao hàng cho tất cả các đơn hàng trên 500,000 VND. Thời gian giao hàng dự kiến từ 2-5 ngày làm việc tùy thuộc vào vị trí của bạn."}</p>
                <p>Bạn có thể trả lại đơn đặt hàng trực tuyến trong thời hạn 30 ngày kể từ ngày nhận hàng với bất kỳ lý do nào—miễn phí.</p>
              </div>
            )}
          </div>
        </div>

        {/* Related Products */}
        {relatedProducts && relatedProducts.length > 0 && (
          <div className="mt-16">
            <div className="flex items-center justify-between mb-8">
               <h2 className="text-3xl font-black tracking-tight">Có Thể Bạn Sẽ Thích</h2>
            </div>
            <div className="grid grid-cols-2 lg:grid-cols-4 xl:grid-cols-5 gap-4">
              {relatedProducts.slice(0, 5).map(rp => (
                <ProductCard key={rp.id} product={rp} />
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
