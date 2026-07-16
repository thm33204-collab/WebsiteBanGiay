/**
 * Root layout — Next.js App Router.
 * Sets up TanStack Query, Zustand, fonts, and Toaster.
 */
import type { Metadata } from 'next';
import { Inter } from 'next/font/google';
import './globals.css';
import { QueryProvider } from '@/components/providers/query-provider';
import { Header } from '@/components/layout/header';
import { Footer } from '@/components/layout/footer';
import { Toaster } from 'sonner';
import { AuthProvider } from '@/components/providers/auth-provider';

const inter = Inter({
  subsets: ['latin', 'vietnamese'],
  variable: '--font-inter',
});

export const metadata: Metadata = {
  title: {
    template: '%s | Sức Trẻ Sport',
    default: 'Sức Trẻ Sport — Đồ Thể Thao Chất Giá Tốt',
  },
  description:
    'Sức Trẻ Sport — Cửa hàng giày thể thao chính hãng uy tín. Nike, Adidas, Puma, New Balance.',
  keywords: ['giày thể thao', 'sneakers', 'sức trẻ sport', 'giày chạy bộ', 'giày bóng đá'],
  openGraph: {
    type: 'website',
    locale: 'vi_VN',
    url: process.env.NEXT_PUBLIC_SITE_URL,
    siteName: 'Sức Trẻ Sport',
  },
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="vi" suppressHydrationWarning>
      <body className={`${inter.variable} font-sans min-h-screen flex flex-col`}>
        <QueryProvider>
          <AuthProvider>
            <Header />
            <main className="flex-1">{children}</main>
            <Footer />
            <Toaster position="top-right" richColors />
          </AuthProvider>
        </QueryProvider>
      </body>
    </html>
  );
}
