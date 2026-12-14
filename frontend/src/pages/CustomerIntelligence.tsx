
import { useEffect, useState } from "react";
import {
  Users,
  IndianRupee,
  UserCheck,
  TrendingUp,
} from "lucide-react";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  PieChart,
  Pie,
  Cell,
} from "recharts";

import {
  fetchCustomerSegments,
  type CustomerSegment,
} from "../services/customers";

const COLORS = [
  "#6366f1",
  "#10b981",
  "#f59e0b",
  "#ef4444",
  "#8b5cf6",
  "#06b6d4",
];

function CustomerIntelligence() {
  const [segments, setSegments] = useState<CustomerSegment[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    fetchCustomerSegments()
      .then(setSegments)
      .catch(() => setError("Unable to load customer intelligence data."))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return <div className="p-8 text-slate-500">Loading customer intelligence...</div>;
  }

  if (error) {
    return <div className="p-8 text-red-500">{error}</div>;
  }

  const totalCustomers = segments.reduce(
    (sum, segment) => sum + segment.Customers,
    0
  );

  const totalRevenue = segments.reduce(
    (sum, segment) => sum + segment.Total_Revenue,
    0
  );

  const champions = segments.find(
    (segment) => segment.Segment === "Champions"
  );

  const averageRevenuePerCustomer =
    totalCustomers > 0 ? totalRevenue / totalCustomers : 0;

  const formatCurrency = (value: number) =>
    new Intl.NumberFormat("en-GB", {
      style: "currency",
      currency: "GBP",
      maximumFractionDigits: 0,
    }).format(value);

  const cards = [
    {
      title: "Customers in Segments",
      value: totalCustomers.toLocaleString(),
      subtitle: "Customers represented in RFM segments",
      icon: Users,
      color: "bg-indigo-100 text-indigo-600",
    },
    {
      title: "Segment Revenue",
      value: formatCurrency(totalRevenue),
      subtitle: "Historical customer revenue",
      icon: IndianRupee,
      color: "bg-emerald-100 text-emerald-600",
    },
    {
      title: "Champions",
      value: champions?.Customers.toLocaleString() ?? "0",
      subtitle: `${champions?.Revenue_Percentage ?? 0}% of segment revenue`,
      icon: UserCheck,
      color: "bg-amber-100 text-amber-600",
    },
    {
      title: "Avg. Revenue / Customer",
      value: formatCurrency(averageRevenuePerCustomer),
      subtitle: "Across represented RFM customers",
      icon: TrendingUp,
      color: "bg-purple-100 text-purple-600",
    },
  ];

  return (
    <div className="space-y-8">
      {/* Page Heading */}
      <div>
        <h1 className="text-2xl font-bold text-slate-800">
          Customer Intelligence
        </h1>
        <p className="mt-1 text-sm text-slate-500">
          Historical customer segmentation, purchasing behaviour and revenue insights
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
                <p className="text-sm font-medium text-slate-500">
                  {card.title}
                </p>
                <div className={`rounded-lg p-3 ${card.color}`}>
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

      {/* Charts */}
      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        {/* Revenue by Segment */}
        <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
          <h2 className="mb-6 text-lg font-semibold text-slate-800">
            Revenue by Customer Segment
          </h2>

          <ResponsiveContainer width="100%" height={320}>
            <BarChart data={segments}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} />
              <XAxis dataKey="Segment" tick={{ fontSize: 11 }} />
              <YAxis
                tickFormatter={(value) => `£${(value / 1000000).toFixed(1)}M`}
                tick={{ fontSize: 11 }}
              />
              <Tooltip
                formatter={(value) => formatCurrency(Number(value))}
              />
              <Bar
                dataKey="Total_Revenue"
                name="Revenue"
                fill="#6366f1"
                radius={[5, 5, 0, 0]}
              />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Customer Distribution */}
        <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
          <h2 className="mb-6 text-lg font-semibold text-slate-800">
            Customer Distribution
          </h2>

          <ResponsiveContainer width="100%" height={320}>
            <PieChart>
              <Pie
                data={segments}
                dataKey="Customers"
                nameKey="Segment"
                cx="50%"
                cy="50%"
                outerRadius={110}
                label={({ name, percent }) =>
                  `${name}: ${(Number(percent) * 100).toFixed(1)}%`
                }
              >
                {segments.map((segment, index) => (
                  <Cell
                    key={segment.Segment}
                    fill={COLORS[index % COLORS.length]}
                  />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Segment Table */}
      <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
        <div className="border-b border-slate-200 p-6">
          <h2 className="text-lg font-semibold text-slate-800">
            RFM Segment Analysis
          </h2>
          <p className="mt-1 text-sm text-slate-500">
            Recency, frequency and monetary behaviour by customer segment
          </p>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 text-xs uppercase text-slate-500">
              <tr>
                <th className="px-6 py-4">Segment</th>
                <th className="px-6 py-4">Customers</th>
                <th className="px-6 py-4">Avg. Recency</th>
                <th className="px-6 py-4">Avg. Frequency</th>
                <th className="px-6 py-4">Avg. Monetary</th>
                <th className="px-6 py-4">Revenue</th>
                <th className="px-6 py-4">Revenue Share</th>
              </tr>
            </thead>

            <tbody className="divide-y divide-slate-100">
              {segments.map((segment) => (
                <tr
                  key={segment.Segment}
                  className="transition hover:bg-slate-50"
                >
                  <td className="whitespace-nowrap px-6 py-4 font-medium text-slate-800">
                    {segment.Segment}
                  </td>
                  <td className="px-6 py-4 text-slate-600">
                    {segment.Customers.toLocaleString()}
                  </td>
                  <td className="px-6 py-4 text-slate-600">
                    {segment.Average_Recency.toFixed(1)} days
                  </td>
                  <td className="px-6 py-4 text-slate-600">
                    {segment.Average_Frequency.toFixed(2)}
                  </td>
                  <td className="px-6 py-4 text-slate-600">
                    {formatCurrency(segment.Average_Monetary)}
                  </td>
                  <td className="whitespace-nowrap px-6 py-4 font-medium text-slate-800">
                    {formatCurrency(segment.Total_Revenue)}
                  </td>
                  <td className="px-6 py-4">
                    <div className="flex items-center gap-3">
                      <div className="h-2 w-20 overflow-hidden rounded-full bg-slate-100">
                        <div
                          className="h-full rounded-full bg-indigo-500"
                          style={{
                            width: `${segment.Revenue_Percentage}%`,
                          }}
                        />
                      </div>
                      <span className="text-slate-600">
                        {segment.Revenue_Percentage}%
                      </span>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <p className="text-xs text-slate-400">
        Based on historical Online Retail II RFM segmentation. Metrics describe
        the customers represented in the segment aggregation, not live customers.
      </p>
    </div>
  );
}

export default CustomerIntelligence;
