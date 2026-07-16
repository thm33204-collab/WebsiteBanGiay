'use client';

import { X, ShoppingBag, Minus, Plus, Trash2, ArrowRight, Tag } from 'lucide-react';
import Image from 'next/image';
import Link from 'next/link';
import { useCartStore } from '@/stores/cart-store';
import { useCart, useUpdateCartItem, useRemoveCartItem } from '@/hooks/use-cart';
import { formatPrice, getMediaUrl } from '@/lib/utils';
import { cn } from '@/lib/utils';

export function CartDrawer() {
  const { isDrawerOpen, closeDrawer } = useCartStore();
  const { data: cart, isLoading } = useCart();
  const updateItem = useUpdateCartItem();
  const removeItem = useRemoveCartItem();

  return (
    <>
      {/* Backdrop */}
      {isDrawerOpen && (
        <div
          className="fixed inset-0 bg-black/50 z-50 backdrop-blur-sm"
          onClick={closeDrawer}
        />
      )}

      {/* Drawer */}
      <div
        className={cn(
          'fixed right-0 top-0 h-full w-full max-w-md bg-background z-50 shadow-2xl transition-transform duration-300 flex flex-col',
          isDrawerOpen ? 'translate-x-0' : 'translate-x-full'
        )}
      >
        {/* Header */}
        <div className="flex items-center justify-between p-4 border-b shrink-0">
          <div className="flex items-center gap-2">
            <ShoppingBag className="w-5 h-5 text-primary" />
            <h2 className="font-bold text-lg">Giỏ Hàng</h2>
            {cart && cart.total_items > 0 && (
              <span className="bg-primary text-primary-foreground text-xs font-bold px-2 py-0.5 rounded-full">
                {cart.total_items}
              </span>
            )}
          </div>
          <button
            onClick={closeDrawer}
            className="p-2 hover:bg-accent rounded-lg transition-colors"
            aria-label="Đóng"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Items */}
        <div className="flex-1 overflow-y-auto scrollbar-thin p-4 space-y-4">
          {isLoading && (
            <div className="space-y-4">
              {[1, 2, 3].map((i) => (
                <div key={i} className="flex gap-3">
                  <div className="skeleton w-20 h-20 rounded-lg shrink-0" />
                  <div className="flex-1 space-y-2">
                    <div className="skeleton h-4 w-3/4" />
                    <div className="skeleton h-3 w-1/2" />
                    <div className="skeleton h-4 w-1/3" />
                  </div>
                </div>
              ))}
            </div>
          )}

          {!isLoading && (!cart || cart.items.length === 0) && (
            <div className="flex flex-col items-center justify-center h-48 text-center gap-4">
              <ShoppingBag className="w-16 h-16 text-muted-foreground/40" />
              <div>
                <p className="font-medium text-muted-foreground">Giỏ hàng trống</p>
                <p className="text-sm text-muted-foreground/60 mt-1">Thêm sản phẩm để tiếp tục mua sắm</p>
              </div>
              <Link
                href="/shop"
                onClick={closeDrawer}
                className="text-sm text-primary font-medium hover:underline flex items-center gap-1"
              >
                Mua Sắm Ngay <ArrowRight className="w-3 h-3" />
              </Link>
            </div>
          )}

          {!isLoading && cart && cart.items.map((item) => (
            <div key={item.id} className="flex gap-3 p-3 bg-card border rounded-xl">
              {/* Image */}
              <div className="relative w-20 h-20 rounded-lg overflow-hidden bg-muted shrink-0">
                {item.primary_image_url ? (
                  <Image
                    src={getMediaUrl(item.primary_image_url)}
                    alt={item.product_name}
                    fill
                    className="object-cover"
                  />
                ) : (
                  <div className="w-full h-full flex items-center justify-center">
                    <ShoppingBag className="w-8 h-8 text-muted-foreground/30" />
                  </div>
                )}
              </div>

              {/* Details */}
              <div className="flex-1 min-w-0">
                <Link
                  href={`/product/${item.product_slug}`}
                  onClick={closeDrawer}
                  className="font-medium text-sm leading-tight hover:text-primary transition-colors line-clamp-2"
                >
                  {item.product_name}
                </Link>
                <div className="flex items-center gap-2 mt-1 text-xs text-muted-foreground">
                  {item.size && <span>Size: {item.size}</span>}
                  {item.color && (
                    <span className="flex items-center gap-1">
                      <span
                        className="w-3 h-3 rounded-full border border-border inline-block"
                        style={{ backgroundColor: item.variant_detail?.color_hex || '#ccc' }}
                      />
                      {item.color}
                    </span>
                  )}
                </div>
                <div className="flex items-center justify-between mt-2">
                  <span className="font-bold text-sm text-primary">{formatPrice(item.line_total)}</span>
                  {/* Quantity controls */}
                  <div className="flex items-center gap-1">
                    <button
                      onClick={() => updateItem.mutate({ itemId: item.id, quantity: item.quantity - 1 })}
                      disabled={updateItem.isPending}
                      className="w-7 h-7 rounded-lg border flex items-center justify-center hover:bg-accent transition-colors disabled:opacity-50"
                      aria-label="Giảm"
                    >
                      <Minus className="w-3 h-3" />
                    </button>
                    <span className="w-8 text-center text-sm font-medium">{item.quantity}</span>
                    <button
                      onClick={() => updateItem.mutate({ itemId: item.id, quantity: item.quantity + 1 })}
                      disabled={updateItem.isPending || item.quantity >= item.stock_available}
                      className="w-7 h-7 rounded-lg border flex items-center justify-center hover:bg-accent transition-colors disabled:opacity-50"
                      aria-label="Tăng"
                    >
                      <Plus className="w-3 h-3" />
                    </button>
                    <button
                      onClick={() => removeItem.mutate(item.id)}
                      disabled={removeItem.isPending}
                      className="w-7 h-7 rounded-lg flex items-center justify-center hover:bg-destructive/10 hover:text-destructive transition-colors disabled:opacity-50 ml-1"
                      aria-label="Xóa"
                    >
                      <Trash2 className="w-3 h-3" />
                    </button>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>

        {/* Footer */}
        {cart && cart.items.length > 0 && (
          <div className="border-t p-4 space-y-3 shrink-0">
            <div className="flex items-center justify-between text-sm text-muted-foreground">
              <span>Tạm tính ({cart.total_items} sản phẩm)</span>
              <span className="font-medium text-foreground">{formatPrice(cart.subtotal)}</span>
            </div>
            <div className="flex items-center gap-1 text-xs text-muted-foreground">
              <Tag className="w-3 h-3" />
              <span>Phí vận chuyển tính ở bước thanh toán</span>
            </div>
            <Link
              href="/checkout"
              onClick={closeDrawer}
              className="w-full flex items-center justify-center gap-2 bg-primary text-primary-foreground py-3 rounded-xl font-bold text-sm hover:bg-primary/90 transition-colors"
            >
              Đặt Hàng <ArrowRight className="w-4 h-4" />
            </Link>
            <Link
              href="/cart"
              onClick={closeDrawer}
              className="w-full text-center text-sm text-muted-foreground hover:text-foreground transition-colors block py-1"
            >
              Xem giỏ hàng
            </Link>
          </div>
        )}
      </div>
    </>
  );
}
