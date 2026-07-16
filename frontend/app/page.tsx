import type { Metadata } from 'next';
import { HeroSection } from '@/components/home/hero-section';
import { BrandsStrip } from '@/components/home/brands-strip';
import { NewArrivalsSection } from '@/components/home/new-arrivals-section';
import { BestSellersSection } from '@/components/home/best-sellers-section';
import { WhyChooseUs } from '@/components/home/why-choose-us';

export const metadata: Metadata = {
  title: 'Sức Trẻ Sport — Giày Đá Bóng Chính Hãng',
  description:
    'Sức Trẻ Sport — Cửa hàng giày đá bóng chính hãng Nike, Adidas, Puma, New Balance. Phân phối chính hãng, giao hàng nhanh, đổi trả dễ dàng.',
};

export default function HomePage() {
  return (
    <>
      <HeroSection />
      <BrandsStrip />
      <NewArrivalsSection />
      <BestSellersSection />
      <WhyChooseUs />
    </>
  );
}
