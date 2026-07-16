/**
 * TanStack Query hooks for cart operations.
 */
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { toast } from 'sonner';
import api, { getErrorMessage } from '@/lib/api';
import { useCartStore } from '@/stores/cart-store';
import type { Cart } from '@/types';

export const cartKeys = {
  all: ['cart'] as const,
  current: () => [...cartKeys.all, 'current'] as const,
};

export function useCart() {
  return useQuery({
    queryKey: cartKeys.current(),
    queryFn: async () => {
      const { data } = await api.get<Cart>('/cart/');
      return data;
    },
    staleTime: 30 * 1000, // 30 seconds
  });
}

export function useAddToCart() {
  const queryClient = useQueryClient();
  const { openDrawer } = useCartStore();

  return useMutation({
    mutationFn: async ({ variantId, quantity }: { variantId: string; quantity: number }) => {
      const { data } = await api.post<Cart>('/cart/items/', {
        variant_id: variantId,
        quantity,
      });
      return data;
    },
    onSuccess: (data) => {
      queryClient.setQueryData(cartKeys.current(), data);
      toast.success('Đã thêm vào giỏ hàng!');
      openDrawer();
    },
    onError: (error) => {
      toast.error(getErrorMessage(error));
    },
  });
}

export function useUpdateCartItem() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async ({ itemId, quantity }: { itemId: string; quantity: number }) => {
      const { data } = await api.patch<Cart>(`/cart/items/${itemId}/`, { quantity });
      return data;
    },
    onSuccess: (data) => {
      queryClient.setQueryData(cartKeys.current(), data);
    },
    onError: (error) => {
      toast.error(getErrorMessage(error));
    },
  });
}

export function useRemoveCartItem() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (itemId: string) => {
      const { data } = await api.delete<Cart>(`/cart/items/${itemId}/remove/`);
      return data;
    },
    onSuccess: (data) => {
      queryClient.setQueryData(cartKeys.current(), data);
      toast.success('Đã xóa khỏi giỏ hàng.');
    },
    onError: (error) => {
      toast.error(getErrorMessage(error));
    },
  });
}

export function useApplyCoupon() {
  return useMutation({
    mutationFn: async (couponCode: string) => {
      const { data } = await api.post('/cart/apply-coupon/', { coupon_code: couponCode });
      return data;
    },
    onError: (error) => {
      toast.error(getErrorMessage(error));
    },
  });
}
