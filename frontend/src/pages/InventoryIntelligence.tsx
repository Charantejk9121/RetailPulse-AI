
import { useEffect, useState } from "react";
import {
  AlertTriangle,
  Package,
  ShoppingCart,
  ShieldAlert,
  Clock,
} from "lucide-react";

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  ResponsiveContainer,
} from "recharts";

import {
  fetchInventorySummary,
  fetchInventoryProducts,
  fetchInventoryActions,
  type InventorySummary,
  type InventoryProduct,
  type InventoryAction,
} from "../services/inventory";

const numberFormat = new Intl.NumberFormat("en-GB");

export default function InventoryIntelligence() {
  const [summary, setSummary] = useState<InventorySummary | null>(null);
  const [products, setProducts] = useState<InventoryProduct[]>([]);
  const [actions, setActions] = useState<InventoryAction[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function loadInventoryData() {
      try {
        const [summaryData, productData, actionData] = await Promise.all([
          fetchInventorySummary(),
          fetchInventoryProducts(),
          fetchInventoryActions(),
        ]);

        setSummary(summaryData);
        setProducts(productData);
        setActions(actionData);
      } catch (err) {
        setError(
          err instanceof Error
            ? err.message
            : "Unable to load inventory intelligence"
        );
      } finally {
        setLoading(false);
      }
    }

    loadInventoryData();
  }, []);

  if (loading) {
    return (
      <div className="p-8 text-slate-500">
        Loading inventory intelligence...
      </div>
    );
  }

  if (error || !summary) {
    return (
      <div className="m-8 rounded-xl border border-red-200 bg-red-50 p-5 text-red-700">
        {error || "Inventory data is unavailable."}
      </div>
    );
  }

  const cards = [
    {
      title: "Products Monitored",
      value: summary.products_monitored,
      subtitle: "Pilot inventory products",
      icon: Package,
      color: "bg-blue-100 text-blue-600",
    },
    {
      title: "Current Stock",
      value: numberFormat.format(summary.total_current_stock),
      subtitle: "Total available units",
      icon: ShoppingCart,
      color: "bg-violet-100 text-violet-600",
    },
    {
      title: "Recommended Orders",
      value: numberFormat.format(summary.total_recommended_order),
      subtitle: "Units to replenish",
      icon: Package,
      color: "bg-emerald-100 text-emerald-600",
    },
    {
      title: "High-Risk Products",
      value: summary.high_risk_products,
      subtitle: `${summary.urgent_actions} urgent actions`,
      icon: ShieldAlert,
      color: "bg-red-100 text-red-600",
    },
  ];

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div>
        <h1 className="text-2xl font-bold text-slate-800">
          Inventory Intelligence
        </h1>
        <p className="mt-1 text-sm text-slate-500">
          Stock monitoring, stockout risk and replenishment recommendations
        </p>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 xl:grid-cols-4">
        {cards.map((card) => {
          const Icon = card.icon;

          return (
            <div
              key={card.title}
              className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm"
            >
              <div className="flex items-center justify-between">
                <p className="text-sm text-slate-500">{card.title}</p>
                <div className={`rounded-lg p-2 ${card.color}`}>
                  <Icon size={20} />
                </div>
              </div>

              <h2 className="mt-4 text-2xl font-bold text-slate-800">
                {card.value}
              </h2>

              <p className="mt-2 text-xs text-slate-500">
                {card.subtitle}
              </p>
            </div>
          );
        })}
      </div>

      {/* Inventory Stock Chart */}
      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="text-lg font-semibold text-slate-800">
          Current Stock vs Reorder Point
        </h2>

        <p className="mb-5 mt-1 text-sm text-slate-500">
          Compare current inventory with the calculated reorder threshold.
        </p>

        <ResponsiveContainer width="100%" height={320}>
          <BarChart data={products}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="StockCode" />
            <YAxis />
            <Tooltip />
            <Bar
              dataKey="Current_Stock"
              fill="#2563eb"
              name="Current Stock"
            />
            <Bar
              dataKey="Reorder_Point"
              fill="#f59e0b"
              name="Reorder Point"
            />
          </BarChart>
        </ResponsiveContainer>
      </section>

      {/* Product Inventory Table */}
      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="mb-5 text-lg font-semibold text-slate-800">
          Product Inventory Overview
        </h2>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="border-b bg-slate-50 text-slate-600">
              <tr>
                <th className="p-3">Product</th>
                <th className="p-3">Current Stock</th>
                <th className="p-3">Daily Demand</th>
                <th className="p-3">Safety Stock</th>
                <th className="p-3">Reorder Point</th>
                <th className="p-3">Days Cover</th>
                <th className="p-3">Risk</th>
              </tr>
            </thead>

            <tbody>
              {products.map((item) => (
                <tr
                  key={item.StockCode}
                  className="border-b last:border-0 hover:bg-slate-50"
                >
                  <td className="p-3 font-medium">{item.StockCode}</td>
                  <td className="p-3">
                    {numberFormat.format(item.Current_Stock)}
                  </td>
                  <td className="p-3">
                    {item.Average_Daily_Demand.toFixed(2)}
                  </td>
                  <td className="p-3">
                    {numberFormat.format(item.Safety_Stock)}
                  </td>
                  <td className="p-3">
                    {numberFormat.format(item.Reorder_Point)}
                  </td>
                  <td className="p-3">
                    {item.Days_of_Inventory_Cover.toFixed(1)} days
                  </td>
                  <td className="p-3">
                    <span
                      className={`rounded-full px-3 py-1 text-xs font-semibold ${
                        item.Stockout_Risk === "High"
                          ? "bg-red-100 text-red-700"
                          : "bg-emerald-100 text-emerald-700"
                      }`}
                    >
                      {item.Stockout_Risk}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {/* Replenishment Actions */}
      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="mb-5 flex items-center gap-2">
          <AlertTriangle className="text-amber-500" size={21} />
          <h2 className="text-lg font-semibold text-slate-800">
            Replenishment Action Center
          </h2>
        </div>

        <div className="space-y-4">
          {actions.map((action) => (
            <div
              key={action.StockCode}
              className="flex flex-col justify-between gap-4 rounded-xl border border-slate-200 p-4 md:flex-row md:items-center"
            >
              <div>
                <div className="flex items-center gap-3">
                  <h3 className="font-semibold text-slate-800">
                    Product {action.StockCode}
                  </h3>

                  <span
                    className={`rounded-full px-3 py-1 text-xs font-semibold ${
                      action.Action_Priority === "Urgent"
                        ? "bg-red-100 text-red-700"
                        : "bg-blue-100 text-blue-700"
                    }`}
                  >
                    {action.Action_Priority}
                  </span>
                </div>

                <p className="mt-2 text-sm text-slate-500">
                  {action.Inventory_Risk_Status}
                </p>

                <p className="mt-1 text-xs text-slate-400">
                  Lead-time stock deficit:{" "}
                  {numberFormat.format(action.Lead_Time_Stock_Deficit)} units
                </p>
              </div>

              <div className="md:text-right">
                <p className="text-sm text-slate-500">
                  Recommended Order
                </p>

                <p className="text-xl font-bold text-slate-800">
                  {numberFormat.format(action.Recommended_Order_Quantity)} units
                </p>

                <p className="mt-1 text-sm font-medium text-blue-600">
                  {action.Recommended_Action}
                </p>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* Inventory Cover */}
      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="mb-4 flex items-center gap-2">
          <Clock size={20} className="text-blue-600" />
          <h2 className="text-lg font-semibold text-slate-800">
            Inventory Coverage Analysis
          </h2>
        </div>

        <div className="space-y-4">
          {products.map((item) => (
            <div key={item.StockCode}>
              <div className="mb-2 flex justify-between text-sm">
                <span className="font-medium text-slate-700">
                  Product {item.StockCode}
                </span>

                <span className="text-slate-500">
                  {item.Days_of_Inventory_Cover.toFixed(1)} days
                </span>
              </div>

              <div className="h-3 overflow-hidden rounded-full bg-slate-100">
                <div
                  className={`h-full rounded-full ${
                    item.Stockout_Risk === "High"
                      ? "bg-red-500"
                      : "bg-emerald-500"
                  }`}
                  style={{
                    width: `${Math.min(
                      (item.Days_of_Inventory_Cover / 40) * 100,
                      100
                    )}%`,
                  }}
                />
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* Data Disclaimer */}
      <div className="rounded-xl border border-amber-200 bg-amber-50 p-5">
        <h3 className="font-semibold text-amber-900">
          Inventory Data Assumptions
        </h3>

        <p className="mt-2 text-sm leading-6 text-amber-800">
          Inventory quantities, lead times and stock positions are simulated
          inputs because the historical Online Retail II dataset does not
          contain actual warehouse stock or supplier information. Demand
          estimates are derived from historical sales. These recommendations
          are experimental and should not be treated as live purchasing orders.
        </p>
      </div>
    </div>
  );
}
