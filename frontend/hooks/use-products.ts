/**
 * TanStack Query hooks for products API.
 */
import { useQuery, useInfiniteQuery } from '@tanstack/react-query';
import api from '@/lib/api';
import type { ProductListItem, ProductDetail, PaginatedResponse } from '@/types';

export const productKeys = {
  all: ['products'] as const,
  lists: () => [...productKeys.all, 'list'] as const,
  list: (filters: Record<string, unknown>) => [...productKeys.lists(), filters] as const,
  detail: (slug: string) => [...productKeys.all, 'detail', slug] as const,
  featured: () => [...productKeys.all, 'featured'] as const,
  newArrivals: () => [...productKeys.all, 'new-arrivals'] as const,
  bestSellers: () => [...productKeys.all, 'best-sellers'] as const,
  sale: () => [...productKeys.all, 'sale'] as const,
  related: (id: string) => [...productKeys.all, 'related', id] as const,
  search: (q: string) => [...productKeys.all, 'search', q] as const,
};

export function useProducts(params: Record<string, unknown> = {}) {
  return useQuery({
    queryKey: productKeys.list(params),
    queryFn: async () => {
      const { data } = await api.get<PaginatedResponse<ProductListItem>>('/products/', { params });
      return data;
    },
  });
}

export function useProductDetail(slug: string) {
  return useQuery({
    queryKey: productKeys.detail(slug),
    queryFn: async () => {
      const { data } = await api.get<ProductDetail>(`/products/${slug}/`);
      return data;
    },
    enabled: !!slug,
  });
}

export function useFeaturedProducts() {
  return useQuery({
    queryKey: productKeys.featured(),
    queryFn: async () => {
      const { data } = await api.get<ProductListItem[]>('/products/featured/');
      return data;
    },
    staleTime: 5 * 60 * 1000,
  });
}

export function useNewArrivals() {
  return useQuery({
    queryKey: productKeys.newArrivals(),
    queryFn: async () => {
      const { data } = await api.get<ProductListItem[]>('/products/new-arrivals/');
      return data;
    },
    staleTime: 5 * 60 * 1000,
  });
}

export function useBestSellers() {
  return useQuery({
    queryKey: productKeys.bestSellers(),
    queryFn: async () => {
      const { data } = await api.get<ProductListItem[]>('/products/best-sellers/');
      return data;
    },
    staleTime: 5 * 60 * 1000,
  });
}

export function useSaleProducts() {
  return useQuery({
    queryKey: productKeys.sale(),
    queryFn: async () => {
      const { data } = await api.get<ProductListItem[]>('/products/sale/');
      return data;
    },
    staleTime: 5 * 60 * 1000,
  });
}

export function useRelatedProducts(productId: string) {
  return useQuery({
    queryKey: productKeys.related(productId),
    queryFn: async () => {
      const { data } = await api.get<ProductListItem[]>(`/products/${productId}/related/`);
      return data;
    },
    enabled: !!productId,
  });
}

export function useSearchProducts(query: string) {
  return useQuery({
    queryKey: productKeys.search(query),
    queryFn: async () => {
      const { data } = await api.get<{ count: number; results: ProductListItem[] }>('/products/search/', {
        params: { q: query },
      });
      return data;
    },
    enabled: query.length > 1,
  });
}
