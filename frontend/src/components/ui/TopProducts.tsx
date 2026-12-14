
import { useEffect, useState } from "react";

import {
  fetchTopProducts,
  type TopProduct,
} from "../../services/sales";

export default function TopProducts() {
  const [products, setProducts] = useState<TopProduct[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function loadProducts() {
      try {
        const result = await fetchTopProducts();
        setProducts(result);
      } catch (err) {
        setError(
          err instanceof Error
            ? err.message
            : "Unable to load products"
        );
      } finally {
        setLoading(false);
      }
    }

    loadProducts();
  }, []);

  const formatRevenue = (value: number) =>
    `£${value.toLocaleString("en-GB", {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    })}`;

  if (loading) {
    return (
      <div className="rounded-xl border border-slate-200 bg-white p-6">
        Loading top products...
      </div>
    );
  }

  if (error) {
    return (
      <div className="rounded-xl border border-red-200 bg-white p-6 text-red-600">
        {error}
      </div>
    );
  }

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">

      <div className="mb-6">
        <h2 className="text-lg font-bold text-slate-800">
          Top Products by Revenue
        </h2>

        <p className="mt-1 text-sm text-slate-500">
          Top 10 revenue-generating items in the historical dataset
        </p>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-left">

          <thead>
            <tr className="border-b border-slate-200 text-xs uppercase text-slate-500">
              <th className="px-4 py-3">Product</th>
              <th className="px-4 py-3">Stock Code</th>
              <th className="px-4 py-3 text-right">Revenue</th>
              <th className="px-4 py-3 text-right">Units Sold</th>
              <th className="px-4 py-3 text-right">Orders</th>
            </tr>
          </thead>

          <tbody>
            {products.map((product, index) => (
              <tr
                key={`${product.StockCode}-${index}`}
                className="border-b border-slate-100 transition hover:bg-slate-50"
              >
                <td className="max-w-[280px] px-4 py-4">
                  <p className="truncate text-sm font-medium text-slate-800">
                    {product.Description.trim()}
                  </p>
                </td>

                <td className="px-4 py-4 text-sm text-slate-500">
                  {product.StockCode}
                </td>

                <td className="px-4 py-4 text-right text-sm font-semibold text-slate-800">
                  {formatRevenue(product.Revenue)}
                </td>

                <td className="px-4 py-4 text-right text-sm text-slate-600">
                  {product.Units_Sold.toLocaleString("en-GB")}
                </td>

                <td className="px-4 py-4 text-right text-sm text-slate-600">
                  {product.Orders.toLocaleString("en-GB")}
                </td>
              </tr>
            ))}
          </tbody>

        </table>
      </div>

      <p className="mt-4 text-xs text-slate-400">
        Source: Historical Online Retail II dataset
      </p>

    </div>
  );
}
