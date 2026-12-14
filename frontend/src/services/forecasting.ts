
export interface ForecastModel {
  Model: string;
  Forecast_Count: number;
  MAE: number;
  RMSE: number;
  MAPE: number;
  Bias: number;
}

export interface DemandForecast {
  StockCode: string;
  Forecast_Month: string;
  Forecast_Horizon: number;
  Last_Training_Month: string;
  Overall_Model: string;
  Overall_Forecast: number;
  Product_Model: string;
  Product_Forecast: number;
  Forecast_Type: string;
}

export interface ForecastUncertainty extends DemandForecast {
  Historical_Forecasts: number;
  Mean_Absolute_Error: number;
  Error_90th_Percentile: number;
  Uncertainty_Lower: number;
  Uncertainty_Upper: number;
  Uncertainty_Method: string;
  Uncertainty_Quality: string;
}

export interface ForecastSummary {
  models_evaluated: number;
  forecasts_generated: number;
  products_forecasted: number;
  best_model: string;
  best_model_mae: number;
  best_model_rmse: number;
  best_model_mape: number;
  forecast_start: string;
  forecast_end: string;
  uncertainty_records: number;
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

export async function fetchForecastModels(): Promise<ForecastModel[]> {
  return fetchAPI("/api/forecasting/models");
}

export async function fetchDemandForecasts(): Promise<DemandForecast[]> {
  return fetchAPI("/api/forecasting/predictions");
}

export async function fetchForecastUncertainty(): Promise<ForecastUncertainty[]> {
  return fetchAPI("/api/forecasting/uncertainty");
}

export async function fetchForecastSummary(): Promise<ForecastSummary> {
  return fetchAPI("/api/forecasting/summary");
}
