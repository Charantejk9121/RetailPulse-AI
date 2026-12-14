
export interface MonthlySales {
  Month: string;
  Revenue: number;
  Units_Sold: number;
  Orders: number;
  Unique_Customers: number;
  Average_Order_Value: number;
}

interface MonthlySalesResponse {
  success: boolean;
  source: string;
  currency: string;
  total_records: number;
  data: MonthlySales[];
}

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

export async function fetchMonthlySales(): Promise<MonthlySales[]> {
  const response = await fetch(
    `${API_BASE_URL}/api/sales/monthly`
  );

  if (!response.ok) {
    throw new Error("Failed to fetch monthly sales data");
  }

  const result: MonthlySalesResponse = await response.json();

  return result.data;
}
// KPI Summary interface
export interface SalesSummary {
  total_revenue: number;
  total_orders: number;
  total_units_sold: number;
  unique_customers: number;
  unique_products: number;
  average_order_value: number;
}

// Fetch KPI summary from FastAPI
export async function fetchSalesSummary(): Promise<SalesSummary> {
  const response = await fetch(
    `${API_BASE_URL}/api/sales/summary`
  );

  if (!response.ok) {
    throw new Error("Failed to fetch sales summary");
  }

  const result = await response.json();

  return result.data;
}

// Top Products interface
export interface TopProduct {
  StockCode: string;
  Description: string;
  Revenue: number;
  Units_Sold: number;
  Orders: number;
}

// Fetch top products from FastAPI
export async function fetchTopProducts(): Promise<TopProduct[]> {
  const response = await fetch(
    `${API_BASE_URL}/api/products/top`
  );

  if (!response.ok) {
    throw new Error("Failed to fetch top products");
  }

  const result = await response.json();

  return result.data;
}
