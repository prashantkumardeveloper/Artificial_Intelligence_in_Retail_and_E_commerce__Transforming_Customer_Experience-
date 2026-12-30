export interface Product {
  product_id: string;
  name: string;
  category: string;
  brand: string;
  base_price: number;
  current_price: number;
  cost_price: number;
  rating: number;
  reviews_count: number;
  stock: number;
  is_essential: number;
  tags: string;
  description: string;
  units_sold_30d: number;
  competitor_price: number;
}

export interface Customer {
  customer_id: string;
  name: string;
  email: string;
  loyalty_tier: string;
  preferred_category: string;
  budget: number;
  city: string;
  signup_date: string;
  total_orders: number;
  lifetime_spend: number;
}

export interface Order {
  order_id: string;
  customer_id: string;
  customer_name: string;
  product_id: string;
  product_name: string;
  category: string;
  quantity: number;
  total_amount: number;
  status: string;
  tracking_number: string;
  carrier: string;
  order_date: string;
  estimated_delivery: string;
  payment_method: string;
}

export interface Transaction {
  transaction_id: string;
  order_id: string;
  customer_id: string;
  product_id: string;
  category: string;
  quantity: number;
  unit_price: number;
  total_amount: number;
  payment_method: string;
  device_type: string;
  transaction_date: string;
}

export interface SupportTicket {
  ticket_id: string;
  customer_name: string;
  customer_email: string;
  order_id: string;
  issue_category: string;
  priority: string;
  subject: string;
  description: string;
  status: string;
  created_at: string;
}

export interface RecommendedItem {
  rank: number;
  product_id: string;
  name: string;
  category: string;
  brand: string;
  price: number;
  base_price: number;
  rating: number;
  reviews_count: number;
  stock: number;
  is_essential: boolean;
  description: string;
  match_score_pct: number;
  content_pct: number;
  collab_pct: number;
  quality_pct: number;
  explanations: string[];
}

export interface SimilarItem {
  product_id: string;
  name: string;
  category: string;
  brand: string;
  price: number;
  rating: number;
  reviews_count: number;
  stock: number;
  similarity_pct: number;
  reason: string;
}

export interface PricingCalculation {
  base_price: number;
  raw_unbounded_price: number;
  suggested_price: number;
  price_diff: number;
  price_diff_pct: number;
  demand_impact_inr: number;
  scarcity_impact_inr: number;
  comp_impact_inr: number;
  rating_impact_inr: number;
  bounded_flag: boolean;
  bounded_reason: string;
  explanation: string;
  ethical_checks: {
    essential_protection: boolean;
    surge_cap_enforced: boolean;
    floor_bound_enforced: boolean;
    demographic_features_used: boolean;
  };
}

export interface MLMetricRow {
  model: string;
  accuracy: number;
  precision: number;
  recall: number;
  f1_score: number;
  roc_auc: number;
}

export interface ConfusionMatrix {
  tn: number;
  fp: number;
  fn: number;
  tp: number;
}

export interface RetailBundle {
  products: Product[];
  customers: Customer[];
  orders: Order[];
  transactions: Transaction[];
  user_category_affinity: Record<string, Record<string, number>>;
  experimental_metrics: {
    generated_at: string;
    dataset_name: string;
    total_samples: number;
    train_samples: number;
    test_samples: number;
    positive_rate_pct: number;
    split_ratio: string;
    random_seed: number;
    target_variable: string;
    features: string[];
    metrics: MLMetricRow[];
    roc_curves: Record<string, { fpr: number[]; tpr: number[] }>;
    classification_reports: Record<string, Record<string, { precision: number; recall: number; "f1-score": number; support: number }>>;
  };
  confusion_matrices: Record<string, ConfusionMatrix>;
  feature_importances: Record<string, Record<string, number>>;
  lr_model: {
    features: string[];
    mean: number[];
    scale: number[];
    coef: number[];
    intercept: number;
  };
}
