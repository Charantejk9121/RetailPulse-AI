
import { useEffect, useState } from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
  Legend,
} from "recharts";
import {
  fetchForecastModels,
  fetchDemandForecasts,
  fetchForecastUncertainty,
  fetchForecastSummary,
  type ForecastModel,
  type DemandForecast,
  type ForecastUncertainty,
  type ForecastSummary,
} from "../services/forecasting";

const numberFormat = new Intl.NumberFormat("en-GB", {
  maximumFractionDigits: 0,
});



export default function DemandForecasting() {
  const [summary, setSummary] = useState<ForecastSummary | null>(null);
  const [models, setModels] = useState<ForecastModel[]>([]);
  const [forecasts, setForecasts] = useState<DemandForecast[]>([]);
  const [uncertainty, setUncertainty] = useState<ForecastUncertainty[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function loadForecastingData() {
      try {
        const [summaryData, modelData, forecastData, uncertaintyData] =
          await Promise.all([
            fetchForecastSummary(),
            fetchForecastModels(),
            fetchDemandForecasts(),
            fetchForecastUncertainty(),
          ]);

        setSummary(summaryData);
        setModels(modelData);
        setForecasts(forecastData);
        setUncertainty(uncertaintyData);
      } catch (err) {
        setError(
          err instanceof Error ? err.message : "Unable to load forecasting data"
        );
      } finally {
        setLoading(false);
      }
    }

    loadForecastingData();
  }, []);

  if (loading) {
    return (
      <div className="p-8 text-slate-500">
        Loading demand forecasting intelligence...
      </div>
    );
  }

  if (error || !summary) {
    return (
      <div className="m-8 rounded-xl border border-red-200 bg-red-50 p-5 text-red-700">
        {error || "Forecasting data is unavailable."}
      </div>
    );
  }

  const cards = [
    {
      title: "Models Evaluated",
      value: summary.models_evaluated,
      subtitle: "Forecasting algorithms",
    },
    {
      title: "Forecast Records",
      value: summary.forecasts_generated,
      subtitle: "Experimental predictions",
    },
    {
      title: "Products Forecasted",
      value: summary.products_forecasted,
      subtitle: "Pilot product selection",
    },
    {
      title: "Best Performing Model",
      value: summary.best_model,
      subtitle: `MAE: ${numberFormat.format(summary.best_model_mae)} units`,
    },
  ];

  return (
    <div className="space-y-6 p-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-800">
          Demand Forecasting
        </h1>
        <p className="mt-1 text-sm text-slate-500">
          Historical product demand predictions and model performance analysis
        </p>
      </div>

      {/* Summary cards */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {cards.map((card) => (
          <div
            key={card.title}
            className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm"
          >
            <p className="text-sm text-slate-500">{card.title}</p>
            <h2 className="mt-3 text-2xl font-bold text-slate-800">
              {card.value}
            </h2>
            <p className="mt-2 text-xs text-slate-500">{card.subtitle}</p>
          </div>
        ))}
      </div>

      {/* Model comparison */}
      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="mb-5">
          <h2 className="text-lg font-semibold text-slate-800">
            Forecast Model Comparison
          </h2>
          <p className="text-sm text-slate-500">
            Lower MAE and RMSE indicate better forecasting accuracy.
          </p>
        </div>

        <ResponsiveContainer width="100%" height={340}>
          <BarChart data={models} margin={{ bottom: 55, top: 10 }}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis
              dataKey="Model"
              angle={-25}
              textAnchor="end"
              interval={0}
              tick={{ fontSize: 11 }}
            />
            <YAxis />
            <Tooltip />
            <Legend />
            <Bar dataKey="MAE" fill="#2563eb" name="MAE" />
            <Bar dataKey="RMSE" fill="#0d9488" name="RMSE" />
          </BarChart>
        </ResponsiveContainer>
      </section>

      {/* Forecast predictions */}
      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="mb-5">
          <h2 className="text-lg font-semibold text-slate-800">
            Product Demand Predictions
          </h2>
          <p className="text-sm text-slate-500">
            Forecast horizon: December 2011 – February 2012
          </p>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="border-b bg-slate-50 text-slate-600">
              <tr>
                <th className="p-3">Product</th>
                <th className="p-3">Forecast Month</th>
                <th className="p-3">Horizon</th>
                <th className="p-3">Forecast Demand</th>
                <th className="p-3">Selected Model</th>
              </tr>
            </thead>
            <tbody>
              {forecasts.map((item, index) => (
                <tr
                  key={`${item.StockCode}-${item.Forecast_Month}-${index}`}
                  className="border-b last:border-0 hover:bg-slate-50"
                >
                  <td className="p-3 font-medium text-slate-800">
                    {item.StockCode}
                  </td>
                  <td className="p-3">{item.Forecast_Month}</td>
                  <td className="p-3">{item.Forecast_Horizon} month(s)</td>
                  <td className="p-3 font-semibold">
                    {numberFormat.format(item.Overall_Forecast)}
                  </td>
                  <td className="p-3">{item.Overall_Model}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {/* Forecast uncertainty */}
      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="mb-5">
          <h2 className="text-lg font-semibold text-slate-800">
            Forecast Uncertainty Analysis
          </h2>
          <p className="text-sm text-slate-500">
            Experimental historical error-based demand ranges
          </p>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="border-b bg-slate-50 text-slate-600">
              <tr>
                <th className="p-3">Product</th>
                <th className="p-3">Month</th>
                <th className="p-3">Forecast</th>
                <th className="p-3">Lower Range</th>
                <th className="p-3">Upper Range</th>
                <th className="p-3">Quality</th>
              </tr>
            </thead>
            <tbody>
              {uncertainty.map((item, index) => (
                <tr
                  key={`${item.StockCode}-${item.Forecast_Month}-${index}`}
                  className="border-b last:border-0 hover:bg-slate-50"
                >
                  <td className="p-3 font-medium">{item.StockCode}</td>
                  <td className="p-3">{item.Forecast_Month}</td>
                  <td className="p-3">
                    {numberFormat.format(item.Overall_Forecast)}
                  </td>
                  <td className="p-3">
                    {numberFormat.format(item.Uncertainty_Lower)}
                  </td>
                  <td className="p-3">
                    {numberFormat.format(item.Uncertainty_Upper)}
                  </td>
                  <td className="p-3">{item.Uncertainty_Quality}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {/* Model evaluation details */}
      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="mb-4 text-lg font-semibold text-slate-800">
          Model Evaluation Metrics
        </h2>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="border-b bg-slate-50 text-slate-600">
              <tr>
                <th className="p-3">Model</th>
                <th className="p-3">MAE</th>
                <th className="p-3">RMSE</th>
                <th className="p-3">MAPE</th>
                <th className="p-3">Bias</th>
              </tr>
            </thead>
            <tbody>
              {models.map((model) => (
                <tr key={model.Model} className="border-b last:border-0">
                  <td className="p-3 font-medium">{model.Model}</td>
                  <td className="p-3">{numberFormat.format(model.MAE)}</td>
                  <td className="p-3">{numberFormat.format(model.RMSE)}</td>
                  <td className="p-3">{model.MAPE.toFixed(2)}%</td>
                  <td className="p-3">{numberFormat.format(model.Bias)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {/* Historical data disclaimer */}
      <div className="rounded-xl border border-amber-200 bg-amber-50 p-5">
        <h3 className="font-semibold text-amber-900">
          Important: Historical Experimental Forecasts
        </h3>
        <p className="mt-2 text-sm leading-6 text-amber-800">
          These predictions cover December 2011 to February 2012 and are
          generated from historical Online Retail II data. They are not live
          forecasts. The uncertainty ranges are experimental estimates based
          on limited historical errors, not statistically calibrated prediction
          intervals.
        </p>
      </div>
    </div>
  );
}
