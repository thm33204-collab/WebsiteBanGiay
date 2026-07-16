/**
 * TypeScript types for all API response shapes.
 */

// ── Auth ─────────────────────────────────────────────────────────────────

export interface UserProfile {
  avatar: string | null;
  avatar_url: string | null;
  phone: string;
  date_of_birth: string | null;
  gender: 'male' | 'female' | 'other' | '';
  bio: string;
}

export interface User {
  id: string;
  email: string;
  first_name: string;
  last_name: string;
  full_name: string;
  is_verified: boolean;
  date_joined: string;
  profile: UserProfile | null;
}

export interface AuthTokens {
  access: string;
  refresh: string;
}

export interface AuthResponse {
  tokens: AuthTokens;
  user: User;
}

// ── Catalog ───────────────────────────────────────────────────────────────

export interface Category {
  id: number;
  name: string;
  slug: string;
  description: string;
  image_url: string | null;
  icon: string;
  is_active: boolean;
  is_featured: boolean;
  gender: string;
  meta_title: string;
  meta_description: string;
  children: Category[];
}

export interface Brand {
  id: string;
  name: string;
  slug: string;
  logo_url: string | null;
  banner_url: string | null;
  description: string;
  website: string;
  country: string;
  is_featured: boolean;
  created_at: string;
}

export interface Collection {
  id: string;
  name: string;
  slug: string;
  description: string;
  image_url: string | null;
  is_featured: boolean;
  start_date: string | null;
  end_date: string | null;
}

// ── Products ──────────────────────────────────────────────────────────────

export interface ProductImage {
  id: string;
  image_url: string;
  alt_text: string;
  order: number;
  is_primary: boolean;
}

export interface ProductVariant {
  id: string;
  sku: string;
  size: string;
  color: string;
  color_hex: string;
  color_image: string | null;
  price_override: string | null;
  effective_price: string;
  stock_quantity: number;
  is_in_stock: boolean;
  is_active: boolean;
}

export interface ProductSpecification {
  name: string;
  value: string;
  order: number;
}

export interface ProductListItem {
  id: string;
  name: string;
  slug: string;
  sku_prefix: string;
  primary_image_url: string | null;
  brand_name: string;
  brand_slug: string;
  category_name: string;
  category_slug: string;
  base_price: string;
  sale_price: string | null;
  effective_price: string;
  discount_percentage: number;
  gender: string;
  sport_type: string;
  product_type: string;
  is_featured: boolean;
  is_new_arrival: boolean;
  is_best_seller: boolean;
  is_on_sale: boolean;
  average_rating: number;
  review_count: number;
  is_in_stock: boolean;
  available_sizes: string[];
  available_colors: Array<{ color: string; color_hex: string }>;
}

export interface ProductDetail extends ProductListItem {
  description: string;
  short_description: string;
  features: string;
  features_list: string[];
  category: { id: number; name: string; slug: string };
  brand: { id: string; name: string; slug: string };
  material: string;
  weight: string | null;
  shipping_info: string;
  meta_title: string;
  meta_description: string;
  view_count: number;
  images: ProductImage[];
  variants: ProductVariant[];
  specifications: ProductSpecification[];
  created_at: string;
  updated_at: string;
}

// ── Cart ──────────────────────────────────────────────────────────────────

export interface CartItem {
  id: string;
  variant: string;
  variant_detail: {
    id: string;
    sku: string;
    size: string;
    color: string;
    color_hex: string;
  };
  product_name: string;
  product_slug: string;
  sku: string;
  size: string;
  color: string;
  primary_image_url: string | null;
  quantity: number;
  unit_price: string;
  line_total: string;
  stock_available: number;
}

export interface Cart {
  id: string;
  items: CartItem[];
  subtotal: string;
  total_items: number;
  created_at: string;
  updated_at: string;
}

export interface CouponData {
  coupon_id: string;
  code: string;
  discount_type: string;
  discount_value: string;
  discount_amount: string;
  description: string;
}

// ── Orders ────────────────────────────────────────────────────────────────

export interface OrderItem {
  id: string;
  variant: string | null;
  product_name: string;
  product_slug: string;
  sku: string;
  size: string;
  color: string;
  quantity: number;
  unit_price: string;
  line_total: string;
  primary_image_url: string;
}

export interface Order {
  id: string;
  order_number: string;
  status: string;
  status_display: string;
  payment_status: string;
  payment_status_display: string;
  can_cancel: boolean;
  shipping_full_name: string;
  shipping_phone: string;
  shipping_address_line1: string;
  shipping_address_line2: string;
  shipping_ward: string;
  shipping_district: string;
  shipping_city: string;
  shipping_country: string;
  subtotal: string;
  discount_amount: string;
  shipping_fee: string;
  tax_amount: string;
  total: string;
  coupon_code: string;
  shipping_method_name: string;
  tracking_number: string;
  note: string;
  items: OrderItem[];
  created_at: string;
  updated_at: string;
}

export interface OrderListItem {
  id: string;
  order_number: string;
  status: string;
  status_display: string;
  payment_status: string;
  payment_status_display: string;
  total: string;
  item_count: number;
  can_cancel: boolean;
  created_at: string;
}

// ── Address ───────────────────────────────────────────────────────────────

export interface Address {
  id: string;
  full_name: string;
  phone: string;
  address_line1: string;
  address_line2: string;
  ward: string;
  district: string;
  city: string;
  country: string;
  postal_code: string;
  address_type: string;
  is_default: boolean;
  created_at: string;
}

// ── Reviews ───────────────────────────────────────────────────────────────

export interface Review {
  id: string;
  rating: number;
  title: string;
  body: string;
  verified_purchase: boolean;
  is_approved: boolean;
  helpful_votes: number;
  user_name: string;
  user_avatar: string | null;
  images: Array<{ id: string; image_url: string; alt_text: string }>;
  created_at: string;
}

export interface ReviewStats {
  average_rating: number;
  total_reviews: number;
  rating_breakdown: Record<string, number>;
}

// ── Shipping ─────────────────────────────────────────────────────────────

export interface ShippingMethod {
  id: string;
  name: string;
  description: string;
  carrier: string;
  price: string;
  free_threshold: string | null;
  estimated_days_min: number;
  estimated_days_max: number;
  is_active: boolean;
}

// ── CMS ───────────────────────────────────────────────────────────────────

export interface Banner {
  id: string;
  title: string;
  subtitle: string;
  image_url: string;
  image_mobile_url: string | null;
  cta_text: string;
  cta_url: string;
  position: string;
  order: number;
  bg_color: string;
  text_color: string;
}

export interface Testimonial {
  id: string;
  name: string;
  avatar_url: string | null;
  position: string;
  body: string;
  rating: number;
  order: number;
}

export interface StaticPage {
  id: string;
  title: string;
  slug: string;
  content: string;
  meta_title: string;
  meta_description: string;
}

// ── Pagination ────────────────────────────────────────────────────────────

export interface PaginatedResponse<T> {
  count: number;
  total_pages: number;
  current_page: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

// ── Admin ─────────────────────────────────────────────────────────────────

export interface AdminDashboard {
  summary: {
    total_revenue: string;
    monthly_revenue: string;
    weekly_orders: number;
    total_customers: number;
    low_stock_count: number;
    out_of_stock_count: number;
  };
  status_breakdown: Array<{ status: string; count: number }>;
  latest_orders: Order[];
  top_products: Array<{ product_name: string; product_slug: string; total_sold: number }>;
  revenue_chart: Array<{ date: string; revenue: string }>;
}
