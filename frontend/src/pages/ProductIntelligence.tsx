
import { useEffect, useState } from "react";
import {
  Package,
  PoundSterling,
  ShoppingCart,
  TrendingUp,
} from "lucide-react";

import {
  fetchTopProducts,
  type TopProduct,
} from "../services/sales";

import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from "recharts";

export default function ProductIntelligence() {
  const [products, setProducts] = useState<TopProduct[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function loadProducts() {
      try {
        const data = await fetchTopProducts();
        setProducts(data);
      } catch (err) {
        setError(
          err instanceof Error
            ? err.message
            : "Unable to load product data"
        );
      } finally {
        setLoading(false);
      }
    }

    loadProducts();
  }, []);

  const totalRevenue = products.reduce(
    (sum, product) => sum + product.Revenue,
    0
  );

  const totalUnits = products.reduce(
    (sum, product) => sum + product.Units_Sold,
    0
  );

  const formatCurrency = (value: number) =>
    `£${value.toLocaleString("en-GB", {
      maximumFractionDigits: 0,
    })}`;

  const cards = [
    {
      title: "Products Analyzed",
      value: products.length.toString(),
      subtitle: "Top 10 revenue-ranked records returned",
      icon: Package,
      color: "bg-blue-100 text-blue-600",
    },
    {
      title: "Combined Revenue",
      value: formatCurrency(totalRevenue),
      subtitle: "Revenue from returned top 10 records",
      icon: PoundSterling,
      color: "bg-emerald-100 text-emerald-600",
    },
    {
      title: "Units Sold",
      value: totalUnits.toLocaleString("en-GB"),
      subtitle: "Units across returned top 10 records",
      icon: ShoppingCart,
      color: "bg-violet-100 text-violet-600",
    },
    {
      title: "Top Product Revenue",
      value: products.length
        ? formatCurrency(products[0].Revenue)
        : "£0",
      subtitle: "Highest revenue record returned",
      icon: TrendingUp,
      color: "bg-amber-100 text-amber-600",
    },
  ];

  return (
    <div className="space-y-8">

      {/* Introduction */}
      <div>
        <h1 className="text-2xl font-bold text-slate-800">
          Product Intelligence
        </h1>
        <p className="mt-2 text-sm text-slate-500">
          Analyze product revenue, sales volume and performance.
        </p>
      </div>

      {loading && (
        <div className="rounded-xl border bg-white p-6">
          Loading product intelligence...
        </div>
      )}

      {error && (
        <div className="rounded-xl border border-red-200 bg-white p-6 text-red-600">
          {error}
        </div>
      )}

      {!loading && !error && (
        <>
          {/* KPI Cards */}
          <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 xl:grid-cols-4">
            {cards.map((card) => {
              const Icon = card.icon;

              return (
                <div
                  key={card.title}
                  className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm"
                >
                  <div className="flex items-start justify-between">
                    <div>
                      <p className="text-sm font-medium text-slate-500">
                        {card.title}
                      </p>
                      <h3 className="mt-3 text-2xl font-bold text-slate-800">
                        {card.value}
                      </h3>
                    </div>

                    <div className={`rounded-xl p-3 ${card.color}`}>
                      <Icon size={22} />
                    </div>
                  </div>

                  <p className="mt-4 text-xs text-slate-400">
                    {card.subtitle}
                  </p>
                </div>
              );
            })}
          </div>

          {/* Revenue Chart */}
          <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
            <h2 className="text-lg font-bold text-slate-800">
              Top Products by Revenue
            </h2>

            <p className="mt-1 text-sm text-slate-500">
              Revenue comparison of the top 10 returned records
            </p>

            <div className="mt-6 h-80">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={products}
                  margin={{ top: 10, right: 20, left: 10, bottom: 10 }}
                >
                  <CartesianGrid strokeDasharray="3 3" vertical={false} />

                  <XAxis
                    dataKey="StockCode"
                    tick={{ fontSize: 11 }}
                  />

                  <YAxis
                    tickFormatter={(value) =>
                      `£${(value / 1000).toFixed(0)}k`
                    }
                    tick={{ fontSize: 11 }}
                  />

                  <Tooltip
                    formatter={(value) => [
                      formatCurrency(Number(value)),
                      "Revenue",
                    ]}
                  />

                  <Bar
                    dataKey="Revenue"
                    fill="#2563eb"
                    radius={[5, 5, 0, 0]}
                  />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Product Table */}
          <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
            <div className="border-b border-slate-200 p-6">
              <h2 className="text-lg font-bold text-slate-800">
                Product Performance Ranking
              </h2>

              <p className="mt-1 text-sm text-slate-500">
                Products and other revenue-ranked records from the dataset
              </p>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead className="bg-slate-50 text-xs uppercase text-slate-500">
                  <tr>
                    <th className="px-6 py-4">Rank</th>
                    <th className="px-6 py-4">Product</th>
                    <th className="px-6 py-4">Stock Code</th>
                    <th className="px-6 py-4">Revenue</th>
                    <th className="px-6 py-4">Units Sold</th>
                    <th className="px-6 py-4">Orders</th>
                  </tr>
                </thead>

                <tbody className="divide-y divide-slate-100">
                  {products.map((product, index) => (
                    <tr
                      key={`${product.StockCode}-${index}`}
                      className="transition hover:bg-slate-50"
                    >
                      <td className="px-6 py-4 font-semibold text-slate-500">
                        #{index + 1}
                      </td>

                      <td className="max-w-xs px-6 py-4 font-medium text-slate-800">
                        {product.Description}
                      </td>

                      <td className="px-6 py-4 text-slate-500">
                        {product.StockCode}
                      </td>

                      <td className="px-6 py-4 font-semibold text-emerald-600">
                        {formatCurrency(product.Revenue)}
                      </td>

                      <td className="px-6 py-4 text-slate-600">
                        {product.Units_Sold.toLocaleString("en-GB")}
                      </td>

                      <td className="px-6 py-4 text-slate-600">
                        {product.Orders.toLocaleString("en-GB")}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <p className="text-xs text-slate-400">
            Historical Online Retail II dataset (2009–2011).
            These are the top 10 revenue-ranked records, not the complete
            product catalogue. Some records may represent services or
            non-merchandise entries.
          </p>
        </>
      )}
    </div>
  );
}
