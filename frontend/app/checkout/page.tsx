'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { useForm as useReactHookForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import * as z from 'zod';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { CreditCard, Truck, Receipt, CheckCircle, Package, ArrowRight, Loader2, MapPin } from 'lucide-react';
import { toast } from 'sonner';
import { useCart, useApplyCoupon } from '@/hooks/use-cart';
import { useAuthStore } from '@/stores/auth-store';
import api, { getErrorMessage } from '@/lib/api';
import { formatPrice, getMediaUrl } from '@/lib/utils';
import Image from 'next/image';

const checkoutSchema = z.object({
  full_name: z.string().min(2, 'Vui lòng nhập họ tên'),
  phone: z.string().min(10, 'Số điện thoại không hợp lệ'),
  address_line1: z.string().min(5, 'Vui lòng nhập địa chỉ cụ thể'),
  ward: z.string().min(1, 'Vui lòng chọn Phường/Xã'),
  district: z.string().min(1, 'Vui lòng chọn Quận/Huyện'),
  city: z.string().min(1, 'Vui lòng chọn Tỉnh/Thành phố'),
  note: z.string().optional(),
});

type CheckoutFormValues = z.infer<typeof checkoutSchema>;

export default function CheckoutPage() {
  const router = useRouter();
  const queryClient = useQueryClient();
  const { data: cart, isLoading: isCartLoading } = useCart();
  const { isAuthenticated, user } = useAuthStore();
  const applyCoupon = useApplyCoupon();

  const [couponCode, setCouponCode] = useState('');
  const [paymentMethod, setPaymentMethod] = useState<'cod' | 'stripe'>('cod');
  const [isSuccess, setIsSuccess] = useState(false);
  const [orderData, setOrderData] = useState<any>(null);

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useReactHookForm<CheckoutFormValues>({
    resolver: zodResolver(checkoutSchema),
    defaultValues: {
      full_name: user?.full_name || '',
      phone: user?.profile?.phone || '',
      // Would fetch default address here in real app
    },
  });

  const createOrder = useMutation({
    mutationFn: async (data: any) => {
      const res = await api.post('/checkout/create-order/', data);
      return res.data;
    },
    onSuccess: (data) => {
      // Clear cart cache
      queryClient.invalidateQueries({ queryKey: ['cart'] });
      
      if (data.payment_url) {
        // Stripe flow
        window.location.href = data.payment_url;
      } else {
        // COD flow
        setOrderData(data);
        setIsSuccess(true);
        window.scrollTo(0, 0);
      }
    },
    onError: (error) => {
      toast.error(getErrorMessage(error));
    },
  });

  const handleApplyCoupon = (e: React.FormEvent) => {
    e.preventDefault();
    if (!couponCode) return;
    applyCoupon.mutate(couponCode, {
      onSuccess: () => {
        toast.success('Áp dụng mã giảm giá thành công!');
        setCouponCode('');
      }
    });
  };

  const onSubmit = (data: CheckoutFormValues) => {
    if (!cart || cart.items.length === 0) {
      toast.error('Giỏ hàng trống');
      return;
    }

    createOrder.mutate({
      shipping_address: {
        full_name: data.full_name,
        phone: data.phone,
        address_line1: data.address_line1,
        ward: data.ward,
        district: data.district,
        city: data.city,
      },
      payment_method: paymentMethod,
      note: data.note,
    });
  };

  // Ensure user is logged in or can process guest
  // In our backend we support guest checkout for some endpoints, but let's assume auth is preferred
  const requireLogin = !isAuthenticated;

  if (isSuccess && orderData) {
    return (
      <div className="container-wide py-12 lg:py-20 flex justify-center">
        <div className="max-w-xl w-full text-center space-y-6 bg-card border rounded-3xl p-10 shadow-sm">
          <div className="w-20 h-20 bg-emerald-100 text-emerald-500 rounded-full flex items-center justify-center mx-auto mb-6">
            <CheckCircle className="w-10 h-10" />
          </div>
          <h1 className="text-3xl font-black">Đặt Hàng Thành Công!</h1>
          <p className="text-muted-foreground text-lg">
            Cảm ơn bạn đã mua sắm tại SportX. Mã đơn hàng của bạn là: <strong className="text-foreground">{orderData.order_number}</strong>
          </p>
          <div className="bg-muted rounded-2xl p-6 text-left space-y-3 mt-8">
            <div className="flex justify-between">
              <span className="text-muted-foreground">Phương thức thanh toán</span>
              <span className="font-bold">Thanh toán khi nhận hàng (COD)</span>
            </div>
            <div className="flex justify-between border-t border-border/50 pt-3">
              <span className="text-muted-foreground">Tổng thanh toán</span>
              <span className="font-black text-primary text-xl">{formatPrice(orderData.total)}</span>
            </div>
          </div>
          <div className="pt-8">
            <button
              onClick={() => router.push('/shop')}
              className="bg-primary text-primary-foreground font-bold py-3 rounded-xl w-full hover:bg-primary/90 transition-colors"
            >
              Tiếp Tục Mua Sắm
            </button>
            {isAuthenticated && (
              <button
                onClick={() => router.push('/account')}
                className="mt-3 text-muted-foreground hover:text-primary font-medium transition-colors"
              >
                Xem chi tiết đơn hàng
              </button>
            )}
          </div>
        </div>
      </div>
    );
  }

  if (isCartLoading) {
    return (
      <div className="container-wide py-12 flex items-center justify-center min-h-[50vh]">
        <Loader2 className="w-8 h-8 animate-spin text-primary" />
      </div>
    );
  }

  if (!cart || cart.items.length === 0) {
    return (
      <div className="container-wide py-12 lg:py-24 text-center">
        <div className="w-24 h-24 bg-muted text-muted-foreground rounded-full flex items-center justify-center mx-auto mb-6">
          <Package className="w-10 h-10" />
        </div>
        <h1 className="text-3xl font-black mb-4">Giỏ hàng của bạn đang trống</h1>
        <p className="text-muted-foreground mb-8">Hãy thêm sản phẩm vào giỏ hàng trước khi thanh toán.</p>
        <button
          onClick={() => router.push('/shop')}
          className="bg-primary text-primary-foreground font-bold px-8 py-3 rounded-xl hover:bg-primary/90 transition-colors inline-block"
        >
          Mua Sắm Ngay
        </button>
      </div>
    );
  }

  // Calculate order totals (mocking some rules that backend will enforce properly)
  const subtotal = parseFloat(cart.subtotal);
  const shippingFee = subtotal >= 500000 ? 0 : 30000;
  const total = subtotal + shippingFee;

  return (
    <div className="bg-muted/10 pb-20">
      {/* Header */}
      <div className="bg-card border-b pt-8 pb-12">
        <div className="container-wide text-center">
          <h1 className="text-3xl lg:text-4xl font-black tracking-tight">Thanh Toán An Toàn</h1>
          <div className="flex items-center justify-center gap-4 mt-6 text-sm font-medium text-muted-foreground">
            <span className="flex items-center gap-1 text-primary"><CheckCircle className="w-4 h-4" /> Giỏ hàng</span>
            <div className="w-8 h-px bg-border" />
            <span className="flex items-center gap-1 text-primary"><CheckCircle className="w-4 h-4" /> Thông tin</span>
            <div className="w-8 h-px bg-border" />
            <span className="flex items-center gap-1 text-muted-foreground"><Receipt className="w-4 h-4" /> Thanh toán</span>
          </div>
        </div>
      </div>

      <div className="container-wide py-8">
        <div className="grid lg:grid-cols-12 gap-8 lg:gap-12 items-start">
          
          {/* Left Column - Forms */}
          <div className="lg:col-span-7 xl:col-span-8 space-y-8">
            
            {/* Login Prompt for Guests */}
            {requireLogin && (
              <div className="bg-card border rounded-2xl p-6 shadow-sm flex items-center justify-between">
                <div>
                  <h3 className="font-bold">Bạn đã có tài khoản?</h3>
                  <p className="text-sm text-muted-foreground mt-1">Đăng nhập để thanh toán nhanh hơn và tích điểm</p>
                </div>
                <button
                  onClick={() => router.push('/login?redirect=/checkout')}
                  className="bg-primary text-primary-foreground font-bold px-6 py-2 rounded-lg hover:bg-primary/90 transition-colors"
                >
                  Đăng Nhập
                </button>
              </div>
            )}

            <form id="checkout-form" onSubmit={handleSubmit(onSubmit)} className="space-y-8">
              
              {/* Shipping Address */}
              <div className="bg-card border rounded-3xl p-6 shadow-sm">
                <div className="flex items-center gap-3 mb-6">
                  <div className="w-10 h-10 rounded-full bg-blue-500/10 text-blue-500 flex items-center justify-center">
                    <MapPin className="w-5 h-5" />
                  </div>
                  <h2 className="text-xl font-bold tracking-tight">Thông Tin Giao Hàng</h2>
                </div>
                
                <div className="grid md:grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <label className="text-sm font-medium">Họ tên người nhận <span className="text-destructive">*</span></label>
                    <input {...register('full_name')} className="w-full px-4 py-2 border rounded-lg bg-background" placeholder="Nguyễn Văn A" />
                    {errors.full_name && <p className="text-xs text-destructive">{errors.full_name.message}</p>}
                  </div>
                  <div className="space-y-2">
                    <label className="text-sm font-medium">Số điện thoại <span className="text-destructive">*</span></label>
                    <input {...register('phone')} className="w-full px-4 py-2 border rounded-lg bg-background" placeholder="09xxxxxxxxx" />
                    {errors.phone && <p className="text-xs text-destructive">{errors.phone.message}</p>}
                  </div>
                  
                  <div className="space-y-2 md:col-span-2 mt-2">
                    <label className="text-sm font-medium">Địa chỉ cụ thể <span className="text-destructive">*</span></label>
                    <input {...register('address_line1')} className="w-full px-4 py-2 border rounded-lg bg-background" placeholder="Số nhà, Tên đường..." />
                    {errors.address_line1 && <p className="text-xs text-destructive">{errors.address_line1.message}</p>}
                  </div>

                  <div className="space-y-2 mt-2">
                    <label className="text-sm font-medium">Tỉnh/Thành phố <span className="text-destructive">*</span></label>
                    <input {...register('city')} className="w-full px-4 py-2 border rounded-lg bg-background" placeholder="Hồ Chí Minh" />
                    {errors.city && <p className="text-xs text-destructive">{errors.city.message}</p>}
                  </div>
                  <div className="space-y-2 mt-2">
                    <label className="text-sm font-medium">Quận/Huyện <span className="text-destructive">*</span></label>
                    <input {...register('district')} className="w-full px-4 py-2 border rounded-lg bg-background" placeholder="Quận 1" />
                    {errors.district && <p className="text-xs text-destructive">{errors.district.message}</p>}
                  </div>
                  <div className="space-y-2 mt-2">
                    <label className="text-sm font-medium">Phường/Xã <span className="text-destructive">*</span></label>
                    <input {...register('ward')} className="w-full px-4 py-2 border rounded-lg bg-background" placeholder="Bến Nghé" />
                    {errors.ward && <p className="text-xs text-destructive">{errors.ward.message}</p>}
                  </div>
                  
                  <div className="space-y-2 md:col-span-2 mt-4 border-t pt-4">
                    <label className="text-sm font-medium">Ghi chú đơn hàng (Tùy chọn)</label>
                    <textarea {...register('note')} rows={3} className="w-full px-4 py-2 border rounded-lg bg-background resize-none" placeholder="Lưu ý giao hàng, thời gian nhận..." />
                  </div>
                </div>
              </div>

              {/* Payment Method */}
              <div className="bg-card border rounded-3xl p-6 shadow-sm">
                <div className="flex items-center gap-3 mb-6">
                  <div className="w-10 h-10 rounded-full bg-emerald-500/10 text-emerald-500 flex items-center justify-center">
                    <CreditCard className="w-5 h-5" />
                  </div>
                  <h2 className="text-xl font-bold tracking-tight">Phương Thức Thanh Toán</h2>
                </div>
                
                <div className="space-y-3">
                  <label className={`block border p-4 rounded-2xl cursor-pointer transition-all ${paymentMethod === 'cod' ? 'border-primary bg-primary/5 ring-1 ring-primary' : 'hover:border-foreground'}`}>
                    <div className="flex items-center">
                      <input 
                        type="radio" 
                        name="payment_method" 
                        value="cod" 
                        checked={paymentMethod === 'cod'} 
                        onChange={() => setPaymentMethod('cod')}
                        className="w-4 h-4 text-primary focus:ring-primary"
                      />
                      <div className="ml-3 flex-1 flex items-center justify-between">
                        <div>
                          <span className="block font-bold">Thanh Toán Khi Nhận Hàng (COD)</span>
                          <span className="block text-sm text-muted-foreground mt-0.5">Trực tiếp cho nhân viên giao hàng</span>
                        </div>
                        <Truck className="w-6 h-6 text-muted-foreground" />
                      </div>
                    </div>
                  </label>

                  <label className={`block border p-4 rounded-2xl cursor-pointer transition-all ${paymentMethod === 'stripe' ? 'border-primary bg-primary/5 ring-1 ring-primary' : 'hover:border-foreground'}`}>
                    <div className="flex items-center">
                      <input 
                        type="radio" 
                        name="payment_method" 
                        value="stripe" 
                        checked={paymentMethod === 'stripe'} 
                        onChange={() => setPaymentMethod('stripe')}
                        className="w-4 h-4 text-primary focus:ring-primary disabled:opacity-50"
                      />
                      <div className="ml-3 flex-1 flex items-center justify-between">
                        <div>
                          <span className="block font-bold">Thẻ Tín Dụng / Ghi Nợ (Stripe)</span>
                          <span className="block text-sm text-muted-foreground mt-0.5">Thanh toán an toàn qua thẻ quốc tế</span>
                        </div>
                        <CreditCard className="w-6 h-6 text-muted-foreground" />
                      </div>
                    </div>
                  </label>
                </div>
              </div>

            </form>
          </div>
          
          {/* Right Column - Order Summary */}
          <div className="lg:col-span-5 xl:col-span-4 sticky top-24">
            <div className="bg-card border rounded-3xl p-6 shadow-sm">
              <h2 className="text-xl font-bold tracking-tight mb-6">Đơn Hàng Của Bạn</h2>
              
              <div className="space-y-4 max-h-[400px] overflow-y-auto scrollbar-thin pr-2">
                {cart.items.map((item) => (
                   <div key={item.id} className="flex gap-3">
                     <div className="relative w-16 h-16 rounded-lg bg-muted overflow-hidden shrink-0 border">
                        {item.primary_image_url && <Image src={getMediaUrl(item.primary_image_url)} alt={item.product_name} fill className="object-cover" />}
                     </div>
                     <div className="flex-1 min-w-0">
                       <p className="font-bold text-sm leading-tight line-clamp-2">{item.product_name}</p>
                       <p className="text-xs text-muted-foreground mt-1">Size: {item.size} • Màu: {item.color}</p>
                       <div className="flex items-center justify-between mt-1">
                         <span className="text-xs">SL: {item.quantity}</span>
                         <span className="font-bold text-primary text-sm">{formatPrice(item.line_total)}</span>
                       </div>
                     </div>
                   </div>
                ))}
              </div>

              {/* Coupon */}
              <div className="border-t border-b py-5 my-5">
                 <form onSubmit={handleApplyCoupon} className="flex gap-2">
                   <input
                     type="text"
                     placeholder="Mã giảm giá"
                     value={couponCode}
                     onChange={(e) => setCouponCode(e.target.value)}
                     className="flex-1 px-4 py-2 border rounded-lg bg-background text-sm font-medium"
                   />
                   <button 
                    disabled={applyCoupon.isPending || !couponCode}
                    type="submit" 
                    className="bg-foreground text-background px-4 py-2 rounded-lg font-bold text-sm disabled:opacity-50 transition-colors"
                  >
                     Áp dụng
                   </button>
                 </form>
              </div>

              {/* Totals */}
              <div className="space-y-3 text-sm">
                <div className="flex justify-between text-muted-foreground">
                  <span>Tạm tính ({cart.total_items} sản phẩm)</span>
                  <span className="font-medium text-foreground">{formatPrice(subtotal)}</span>
                </div>
                <div className="flex justify-between text-muted-foreground">
                  <span>Phí vận chuyển</span>
                  <span>{shippingFee === 0 ? <span className="text-emerald-500 font-medium">Miễn phí</span> : formatPrice(shippingFee)}</span>
                </div>
                {shippingFee > 0 && (
                  <p className="text-xs text-primary/80 border-l-2 border-primary/50 pl-2 mt-1">
                    Mua thêm {formatPrice(500000 - subtotal)} để được MIỄN PHÍ VẬN CHUYỂN
                  </p>
                )}
                
                <div className="flex justify-between items-center border-t border-border/50 pt-4 mt-2">
                  <span className="font-bold text-lg">Tổng cộng</span>
                  <div className="text-right">
                     <span className="font-black text-2xl text-primary block leading-none">{formatPrice(total)}</span>
                     <span className="text-xs text-muted-foreground">(Đã bao gồm VAT)</span>
                  </div>
                </div>
              </div>

              {/* Submit Button */}
              <button
                type="submit"
                form="checkout-form"
                disabled={createOrder.isPending}
                className="w-full bg-primary text-primary-foreground py-4 rounded-xl font-bold text-lg flex items-center justify-center gap-2 hover:bg-primary/90 transition-all shadow-lg shadow-primary/20 disabled:opacity-50 mt-8"
              >
                {createOrder.isPending ? (
                  <Loader2 className="w-6 h-6 animate-spin" />
                ) : (
                  <>Đồng Ý Đặt Hàng <ArrowRight className="w-5 h-5" /></>
                )}
              </button>
            </div>
          </div>

        </div>
      </div>
    </div>
  );
}
