import Link from 'next/link';

const brands = [
  { name: 'Nike', slug: 'nike', emoji: '✔️' },
  { name: 'Adidas', slug: 'adidas', emoji: '🌿' },
  { name: 'Puma', slug: 'puma', emoji: '🐆' },
  { name: 'New Balance', slug: 'new-balance', emoji: 'N' },
  { name: 'Asics', slug: 'asics', emoji: '🏃' },
  { name: 'Converse', slug: 'converse', emoji: '⭐' },
  { name: 'Vans', slug: 'vans', emoji: 'V' },
  { name: 'Reebok', slug: 'reebok', emoji: '♾️' },
];

export function BrandsStrip() {
  return (
    <section className="border-y bg-muted/30">
      <div className="container-wide py-8">
        <p className="text-center text-sm font-medium text-muted-foreground mb-6 uppercase tracking-wider">
          Thương hiệu chính hãng
        </p>
        <div className="flex flex-wrap items-center justify-center gap-3 sm:gap-6">
          {brands.map((brand) => (
            <Link
              key={brand.slug}
              href={`/shop/brand/${brand.slug}`}
              className="flex items-center gap-2 px-4 py-2 rounded-xl bg-background hover:bg-primary/5 hover:border-primary/30 border border-border transition-all duration-200 group"
            >
              <span className="text-lg">{brand.emoji}</span>
              <span className="font-bold text-sm group-hover:text-primary transition-colors">{brand.name}</span>
            </Link>
          ))}
        </div>
      </div>
    </section>
  );
}
