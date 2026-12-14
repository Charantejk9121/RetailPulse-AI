
export interface CustomerSegment {
  Segment: string;
  Customers: number;
  Average_Recency: number;
  Average_Frequency: number;
  Average_Monetary: number;
  Total_Revenue: number;
  Customer_Percentage: number;
  Revenue_Percentage: number;
}

interface CustomerSegmentsResponse {
  success: boolean;
  source: string;
  total_segments: number;
  data: CustomerSegment[];
}

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

export async function fetchCustomerSegments(): Promise<CustomerSegment[]> {
  const response = await fetch(`${API_BASE_URL}/api/customers/segments`);

  if (!response.ok) {
    throw new Error("Failed to fetch customer segments");
  }

  const result: CustomerSegmentsResponse = await response.json();

  return result.data;
}
