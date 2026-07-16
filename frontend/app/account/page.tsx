'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { useQuery } from '@tanstack/react-query';
import { LogOut, Package, User as UserIcon, Settings, ChevronRight, Box, CreditCard, Loader2 } from 'lucide-react';
import { useAuthStore } from '@/stores/auth-store';
import { useLogout } from '@/hooks/use-auth';
import api from '@/lib/api';
import { formatPrice, formatDate } from '@/lib/utils';
import type { OrderListItem, PaginatedResponse } from '@/types';

function useUserOrders() {
  return useQuery({
    queryKey: ['orders'],
    queryFn: async () => {
      const { data } = await api.get<PaginatedResponse<OrderListItem>>('/orders/');
      return data;
    },
  });
}

function OrderStatusBadge({ status, display }: { status: string; display: string }) {
  let bg = 'bg-muted text-muted-foreground';
  if (['pending'].includes(status)) bg = 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-400';
  if (['processing', 'shipped'].includes(status)) bg = 'bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400';
  if (['delivered', 'completed'].includes(status)) bg = 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-400';
  if (['cancelled', 'refunded'].includes(status)) bg = 'bg-rose-100 text-rose-700 dark:bg-rose-900/30 dark:text-rose-400';

  return <span className={`px-2.5 py-1 text-xs font-bold rounded-lg ${bg}`}>{display}</span>;
}

export default function AccountPage() {
  const router = useRouter();
  const { user, isAuthenticated, isLoading: isAuthLoading } = useAuthStore();
  const logoutState = useLogout();
  const { data: ordersData, isLoading: isOrdersLoading } = useUserOrders();
  const [activeTab, setActiveTab] = useState<'profile' | 'orders'>('orders');

  useEffect(() => {
    if (!isAuthLoading && !isAuthenticated) {
      router.push('/login');
    }
  }, [isAuthLoading, isAuthenticated, router]);

  if (isAuthLoading || !user) {
    return (
      <div className="container-wide py-12 flex justify-center min-h-[50vh] items-center">
        <Loader2 className="w-8 h-8 animate-spin text-primary" />
      </div>
    );
  }

  return (
    <div className="container-wide py-12">
      <div className="grid lg:grid-cols-4 gap-8">
        
        {/* Sidebar */}
        <div className="lg:col-span-1 space-y-6">
          <div className="bg-card border rounded-3xl p-6 shadow-sm text-center">
             <div className="w-20 h-20 bg-primary/10 text-primary rounded-full flex items-center justify-center mx-auto mb-4">
                {user.profile?.avatar_url ? (
                   // eslint-disable-next-line @next/next/no-img-element
                   <img src={user.profile.avatar_url} alt="" className="w-full h-full rounded-full object-cover" />
                ) : (
                   <span className="text-3xl font-black">{user.first_name?.[0] || user.email[0].toUpperCase()}</span>
                )}
             </div>
             <h2 className="font-bold text-xl">{user.full_name || 'Khách hàng'}</h2>
             <p className="text-sm text-muted-foreground mt-1">{user.email}</p>
          </div>

          <div className="bg-card border rounded-3xl p-3 shadow-sm">
            <nav className="space-y-1">
              <button 
                onClick={() => setActiveTab('orders')}
                className={`w-full flex items-center justify-between p-3 rounded-xl transition-colors font-medium text-sm ${activeTab === 'orders' ? 'bg-primary text-primary-foreground' : 'hover:bg-accent'}`}
              >
                <div className="flex items-center gap-3"><Package className="w-5 h-5" /> Đơn Mua</div>
                <ChevronRight className="w-4 h-4 opacity-50" />
              </button>
              <button 
                onClick={() => setActiveTab('profile')}
                className={`w-full flex items-center justify-between p-3 rounded-xl transition-colors font-medium text-sm ${activeTab === 'profile' ? 'bg-primary text-primary-foreground' : 'hover:bg-accent'}`}
              >
                <div className="flex items-center gap-3"><UserIcon className="w-5 h-5" /> Hồ Sơ</div>
                <ChevronRight className="w-4 h-4 opacity-50" />
              </button>
              <button 
                onClick={() => {}}
                className="w-full flex items-center justify-between p-3 rounded-xl transition-colors font-medium text-sm hover:bg-accent text-muted-foreground"
              >
                <div className="flex items-center gap-3"><Settings className="w-5 h-5" /> Cài Đặt</div>
                <ChevronRight className="w-4 h-4 opacity-50" />
              </button>
            </nav>
            <div className="border-t my-2 border-border/50" />
            <button
               onClick={() => logoutState.mutate()}
               disabled={logoutState.isPending}
               className="w-full flex items-center gap-3 p-3 rounded-xl transition-colors font-bold text-sm text-destructive hover:bg-destructive/10"
            >
              {logoutState.isPending ? <Loader2 className="w-5 h-5 animate-spin" /> : <LogOut className="w-5 h-5" />}
              Đăng Xuất
            </button>
          </div>
        </div>

        {/* Content */}
        <div className="lg:col-span-3">
          {activeTab === 'orders' && (
            <div className="space-y-6">
              <h1 className="text-3xl font-black tracking-tight mb-8">Quản Lý Đơn Hàng</h1>
              
              {isOrdersLoading ? (
                <div className="space-y-4">
                  {[1, 2, 3].map(i => <div key={i} className="skeleton h-32 w-full rounded-2xl" />)}
                </div>
              ) : !ordersData || ordersData.results.length === 0 ? (
                <div className="bg-card border rounded-3xl p-12 text-center shadow-sm">
                   <div className="w-20 h-20 bg-muted text-muted-foreground rounded-full flex items-center justify-center mx-auto mb-4">
                     <Box className="w-10 h-10" />
                   </div>
                   <h3 className="font-bold text-xl">Chưa có đơn hàng nào</h3>
                   <p className="text-muted-foreground mt-2 mb-6">Bạn chưa thực hiện bất kỳ giao dịch nào trên SportX.</p>
                   <button onClick={() => router.push('/shop')} className="bg-primary text-primary-foreground font-bold px-6 py-2.5 rounded-lg hover:bg-primary/90">
                     Mua Sắm Ngay
                   </button>
                </div>
              ) : (
                <div className="space-y-4">
                  {ordersData.results.map((order) => (
                    <div key={order.id} className="bg-card border rounded-3xl p-5 sm:p-6 shadow-sm hover:border-primary/50 transition-colors">
                       <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-4 pb-4 border-b">
                         <div>
                           <div className="flex items-center gap-2">
                             <span className="font-bold text-lg">{order.order_number}</span>
                             <OrderStatusBadge status={order.status} display={order.status_display} />
                           </div>
                           <p className="text-sm text-muted-foreground mt-1">Đặt ngày: {formatDate(order.created_at)}</p>
                         </div>
                         <div className="text-left sm:text-right">
                           <p className="font-black text-xl text-primary">{formatPrice(order.total)}</p>
                           <p className="text-sm text-muted-foreground mt-1 flex items-center gap-1 sm:justify-end">
                             <CreditCard className="w-4 h-4" /> {order.payment_status_display}
                           </p>
                         </div>
                       </div>
                       
                       <div className="flex items-center justify-between">
                         <span className="text-sm font-medium">{order.item_count} sản phẩm</span>
                         {/* We wouldn't implement full detail view logic here for brevity, but a button is nice */}
                         <button className="text-sm font-bold text-primary hover:underline flex items-center gap-1">
                           Xem chi tiết <ChevronRight className="w-4 h-4" />
                         </button>
                       </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {activeTab === 'profile' && (
             <div className="space-y-6">
                <h1 className="text-3xl font-black tracking-tight mb-8">Hồ Sơ Của Tôi</h1>
                
                <div className="bg-card border rounded-3xl p-6 shadow-sm max-w-2xl">
                  <div className="space-y-4">
                    <div className="grid sm:grid-cols-3 gap-4 border-b pb-4">
                      <div className="text-sm font-medium text-muted-foreground">Họ và Tên</div>
                      <div className="sm:col-span-2 font-bold">{user.full_name}</div>
                    </div>
                    <div className="grid sm:grid-cols-3 gap-4 border-b pb-4">
                      <div className="text-sm font-medium text-muted-foreground">Email</div>
                      <div className="sm:col-span-2 font-bold">{user.email}</div>
                    </div>
                    <div className="grid sm:grid-cols-3 gap-4 border-b pb-4">
                      <div className="text-sm font-medium text-muted-foreground">Số điện thoại</div>
                      <div className="sm:col-span-2 font-bold">{user.profile?.phone || 'Chưa cập nhật'}</div>
                    </div>
                    <div className="grid sm:grid-cols-3 gap-4 pb-2">
                      <div className="text-sm font-medium text-muted-foreground">Ngày tham gia</div>
                      <div className="sm:col-span-2 font-bold">{formatDate(user.date_joined)}</div>
                    </div>
                  </div>
                  
                  <div className="mt-8 pt-6 border-t flex justify-end">
                    <button className="bg-foreground text-background font-bold px-6 py-2.5 rounded-lg hover:opacity-90">
                      Chỉnh Sửa Hồ Sơ
                    </button>
                  </div>
                </div>
             </div>
          )}
        </div>
      </div>
    </div>
  );
}
