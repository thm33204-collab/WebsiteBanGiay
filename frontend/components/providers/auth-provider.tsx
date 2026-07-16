'use client';

import { useEffect } from 'react';
import { useAuthStore } from '@/stores/auth-store';

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const { fetchMe, accessToken } = useAuthStore();

  useEffect(() => {
    if (accessToken) {
      fetchMe();
    }
  }, []); // Run once on mount

  return <>{children}</>;
}
