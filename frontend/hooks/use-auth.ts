/**
 * Hooks for auth operations.
 */
import { useMutation, useQuery } from '@tanstack/react-query';
import { useRouter } from 'next/navigation';
import { toast } from 'sonner';
import api, { getErrorMessage } from '@/lib/api';
import { useAuthStore } from '@/stores/auth-store';

export function useLogin() {
  const { setTokens, setUser } = useAuthStore();
  const router = useRouter();

  return useMutation({
    mutationFn: async (credentials: { email: string; password: string; guest_session_key?: string }) => {
      const { data } = await api.post('/auth/login/', credentials);
      return data;
    },
    onSuccess: (data) => {
      setTokens(data.tokens);
      setUser(data.user);
      toast.success(`Chào mừng trở lại, ${data.user.first_name || data.user.email}!`);
      router.push('/account');
    },
    onError: (error) => {
      toast.error(getErrorMessage(error));
    },
  });
}

export function useRegister() {
  const { setTokens, setUser } = useAuthStore();
  const router = useRouter();

  return useMutation({
    mutationFn: async (data: {
      email: string;
      first_name: string;
      last_name: string;
      password: string;
      password_confirm: string;
    }) => {
      const { data: response } = await api.post('/auth/register/', data);
      return response;
    },
    onSuccess: (data) => {
      setTokens(data.tokens);
      setUser(data.user);
      toast.success('Đăng ký thành công! Vui lòng kiểm tra email để xác nhận tài khoản.');
      router.push('/account');
    },
    onError: (error) => {
      toast.error(getErrorMessage(error));
    },
  });
}

export function useLogout() {
  const { logout, refreshToken } = useAuthStore();
  const router = useRouter();

  return useMutation({
    mutationFn: async () => {
      await api.post('/auth/logout/', { refresh: refreshToken });
    },
    onSettled: () => {
      logout();
      toast.success('Đã đăng xuất.');
      router.push('/');
    },
  });
}
