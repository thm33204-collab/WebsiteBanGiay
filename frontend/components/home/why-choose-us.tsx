import { Shield, Truck, RefreshCw, Headphones, Star, Award } from 'lucide-react';

const features = [
  {
    icon: Shield,
    title: '100% Hàng Chính Hãng',
    description: 'Mọi sản phẩm đều có tem chính hãng và hóa đơn VAT đảm bảo.',
    color: 'text-emerald-500',
    bg: 'bg-emerald-500/10 border-emerald-500/20',
  },
  {
    icon: Truck,
    title: 'Miễn Phí Vận Chuyển',
    description: 'Miễn phí ship cho đơn hàng từ 500.000đ trên toàn quốc.',
    color: 'text-blue-500',
    bg: 'bg-blue-500/10 border-blue-500/20',
  },
  {
    icon: RefreshCw,
    title: 'Đổi Trả 30 Ngày',
    description: 'Đổi trả miễn phí trong 30 ngày nếu không hài lòng.',
    color: 'text-purple-500',
    bg: 'bg-purple-500/10 border-purple-500/20',
  },
  {
    icon: Headphones,
    title: 'Hỗ Trợ 24/7',
    description: 'Đội ngũ hỗ trợ tận tâm, sẵn sàng giải đáp mọi thắc mắc.',
    color: 'text-orange-500',
    bg: 'bg-orange-500/10 border-orange-500/20',
  },
  {
    icon: Star,
    title: '50.000+ Đánh Giá 5★',
    description: 'Được tin tưởng bởi hàng chục nghìn khách hàng trên cả nước.',
    color: 'text-amber-500',
    bg: 'bg-amber-500/10 border-amber-500/20',
  },
  {
    icon: Award,
    title: '10+ Thương Hiệu Hàng Đầu',
    description: 'Partner chính thức với Nike, Adidas, Puma, New Balance...',
    color: 'text-rose-500',
    bg: 'bg-rose-500/10 border-rose-500/20',
  },
];

export function WhyChooseUs() {
  return (
    <section className="container-wide py-16">
      <div className="text-center mb-12">
        <h2 className="text-3xl font-black tracking-tight">Tại Sao Chọn SportX?</h2>
        <p className="text-muted-foreground mt-2 max-w-xl mx-auto">
          Chúng tôi cam kết mang đến trải nghiệm mua sắm thể thao tốt nhất Việt Nam
        </p>
      </div>

      <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
        {features.map((feature) => (
          <div
            key={feature.title}
            className={`rounded-2xl border p-6 ${feature.bg} transition-all duration-300 hover:shadow-md hover:-translate-y-1`}
          >
            <div className={`w-12 h-12 rounded-xl bg-background flex items-center justify-center mb-4 shadow-sm`}>
              <feature.icon className={`w-6 h-6 ${feature.color}`} />
            </div>
            <h3 className="font-bold text-base mb-2">{feature.title}</h3>
            <p className="text-sm text-muted-foreground leading-relaxed">{feature.description}</p>
          </div>
        ))}
      </div>
    </section>
  );
}
