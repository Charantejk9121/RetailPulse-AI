
export interface InventoryProduct {
  StockCode: string;
  Current_Stock: number;
  Average_Daily_Demand: number;
  Safety_Stock: number;
  Reorder_Point: number;
  Target_Stock_Level: number;
  Recommended_Order_Quantity: number;
  Projected_Stock_After_Order: number;
  Days_of_Inventory_Cover: number;
  Stockout_Risk: string;
  Inventory_Risk_Status: string;
  Lead_Time_Stock_Deficit: number;
  Action_Priority: string;
  Recommended_Action: string;
}

export interface InventorySummary {
  products_monitored: number;
  total_current_stock: number;
  total_recommended_order: number;
  high_risk_products: number;
  urgent_actions: number;
}

export interface InventoryAction {
  StockCode: string;
  Stockout_Risk: string;
  Inventory_Risk_Status: string;
  Lead_Time_Stock_Deficit: number;
  Action_Priority: string;
  Recommended_Order_Quantity: number;
  Recommended_Action: string;
}

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

async function fetchAPI<T>(endpoint: string): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${endpoint}`);

  if (!response.ok) {
    throw new Error(`Failed to fetch ${endpoint}`);
  }

  const result = await response.json();

  if (!result.success) {
    throw new Error("API returned an unsuccessful response");
  }

  return result.data;
}

export async function fetchInventorySummary(): Promise<InventorySummary> {
  return fetchAPI<InventorySummary>("/api/inventory/summary");
}

export async function fetchInventoryProducts(): Promise<InventoryProduct[]> {
  return fetchAPI<InventoryProduct[]>("/api/inventory/products");
}

export async function fetchInventoryActions(): Promise<InventoryAction[]> {
  return fetchAPI<InventoryAction[]>("/api/inventory/actions");
}
