
import { useEffect, useState } from "react";

import {
  ResponsiveContainer,
  AreaChart,
  Area,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
} from "recharts";

import {
  fetchMonthlySales,
  type MonthlySales,
} from "../services/sales";

export default function SalesAnalytics() {
  const [data, setData] = useState<MonthlySales[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [selectedYear, setSelectedYear] = useState("All");

  useEffect(() => {
    async function loadSales() {
      try {
        const result = await fetchMonthlySales();
        setData(result);
      } catch (err) {
        setError(
          err instanceof Error
            ? err.message
            : "Unable to load sales analytics"
        );
      } finally {
        setLoading(false);
      }
    }

    loadSales();
  }, []);

  const filteredData =
    selectedYear === "All"
      ? data
      : data.filter((item) =>
          item.Month.startsWith(selectedYear)
        );

  const totalRevenue = filteredData.reduce(
    (sum, item) => sum + item.Revenue,
    0
  );

  const totalOrders = filteredData.reduce(
    (sum, item) => sum + item.Orders,
    0
  );

  const totalUnits = filteredData.reduce(
    (sum, item) => sum + item.Units_Sold,
    0
  );

  const averageOrderValue =
    totalOrders > 0 ? totalRevenue / totalOrders : 0;

  const formatCurrency = (value: number) =>
    `£${value.toLocaleString("en-GB", {
      maximumFractionDigits: 0,
    })}`;

  if (loading) {
    return <div className="p-8">Loading sales analytics...</div>;
  }

  if (error) {
    return <div className="p-8 text-red-600">{error}</div>;
  }

  return (
    <div className="space-y-8">

      {/* Page Header */}
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">
            Sales Analytics
          </h1>
          <p className="mt-2 text-sm text-slate-500">
            Analyze historical revenue, orders and sales performance.
          </p>
        </div>

        <select
          value={selectedYear}
          onChange={(e) => setSelectedYear(e.target.value)}
          className="rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm text-slate-700 outline-none"
        >
          <option value="All">All Years</option>
          <option value="2009">2009</option>
          <option value="2010">2010</option>
          <option value="2011">2011</option>
        </select>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 xl:grid-cols-4">

        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <p className="text-sm text-slate-500">Total Revenue</p>
          <h2 className="mt-3 text-2xl font-bold text-slate-800">
            {formatCurrency(totalRevenue)}
          </h2>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <p className="text-sm text-slate-500">Total Orders</p>
          <h2 className="mt-3 text-2xl font-bold text-slate-800">
            {totalOrders.toLocaleString("en-GB")}
          </h2>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <p className="text-sm text-slate-500">Units Sold</p>
          <h2 className="mt-3 text-2xl font-bold text-slate-800">
            {totalUnits.toLocaleString("en-GB")}
          </h2>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <p className="text-sm text-slate-500">Average Order Value</p>
          <h2 className="mt-3 text-2xl font-bold text-slate-800">
            {formatCurrency(averageOrderValue)}
          </h2>
        </div>

      </div>

      {/* Revenue Trend */}
      <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="text-lg font-bold text-slate-800">
          Monthly Revenue Trend
        </h2>

        <p className="mb-6 mt-1 text-sm text-slate-500">
          Revenue performance over time (£)
        </p>

        <div className="h-[350px]">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={filteredData}>
              <defs>
                <linearGradient
                  id="salesRevenueGradient"
                  x1="0"
                  y1="0"
                  x2="0"
                  y2="1"
                >
                  <stop offset="5%" stopColor="#2563eb" stopOpacity={0.3} />
                  <stop offset="95%" stopColor="#2563eb" stopOpacity={0} />
                </linearGradient>
              </defs>

              <CartesianGrid strokeDasharray="3 3" vertical={false} />

              <XAxis dataKey="Month" tick={{ fontSize: 11 }} />

              <YAxis
                tickFormatter={(value) => `£${(value / 1000).toFixed(0)}K`}
              />

              <Tooltip
                formatter={(value) => [
                  formatCurrency(Number(value)),
                  "Revenue",
                ]}
              />

              <Area
                type="monotone"
                dataKey="Revenue"
                stroke="#2563eb"
                strokeWidth={3}
                fill="url(#salesRevenueGradient)"
              />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Orders and Units Chart */}
      <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="text-lg font-bold text-slate-800">
          Orders vs Units Sold
        </h2>

        <p className="mb-6 mt-1 text-sm text-slate-500">
          Monthly transaction and quantity comparison
        </p>

        <div className="h-[350px]">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={filteredData}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} />

              <XAxis dataKey="Month" tick={{ fontSize: 11 }} />

              <YAxis />

              <Tooltip />

              <Legend />

              <Bar
                dataKey="Orders"
                fill="#2563eb"
                radius={[4, 4, 0, 0]}
              />

              <Bar
                dataKey="Units_Sold"
                fill="#8b5cf6"
                radius={[4, 4, 0, 0]}
              />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <p className="text-xs text-slate-400">
        Source: Historical Online Retail II dataset (2009–2011).
        December 2011 contains partial-month data.
      </p>

    </div>
  );
}
