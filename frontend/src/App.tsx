
import { lazy, Suspense, useEffect, useState } from "react";
import {
  Routes,
  Route,
  Navigate,
} from "react-router-dom";

import Sidebar from "./components/layout/Sidebar";
import Header from "./components/layout/Header";

import KPICard from "./components/ui/KPICard";
import RevenueChart from "./components/ui/RevenueChart";
import TopProducts from "./components/ui/TopProducts";

import {
  PoundSterling,
  ShoppingCart,
  Package,
  Users,
  LoaderCircle,
} from "lucide-react";

import {
  fetchSalesSummary,
  type SalesSummary,
} from "./services/sales";

// Lazy-loaded pages
const SalesAnalytics = lazy(() => import("./pages/SalesAnalytics"));
const ProductIntelligence = lazy(() => import("./pages/ProductIntelligence"));
const CustomerIntelligence = lazy(() => import("./pages/CustomerIntelligence"));
const DemandForecasting = lazy(() => import("./pages/DemandForecasting"));
const InventoryIntelligence = lazy(() => import("./pages/InventoryIntelligence"));
const AICopilot = lazy(() => import("./pages/AICopilot"));
const Settings = lazy(() => import("./pages/Settings"));

// Loading fallback
function PageLoader() {
  return (
    <div className="flex min-h-[300px] items-center justify-center gap-3 text-sm text-slate-500">
      <LoaderCircle size={20} className="animate-spin text-indigo-600" />
      Loading page...
    </div>
  );
}

// Dashboard Page
function Dashboard() {
  const [summary, setSummary] = useState<SalesSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function loadSummary() {
      try {
        const result = await fetchSalesSummary();
        setSummary(result);
      } catch (err) {
        setError(
          err instanceof Error
            ? err.message
            : "Unable to load dashboard metrics"
        );
      } finally {
        setLoading(false);
      }
    }

    loadSummary();
  }, []);

  const formatNumber = (value: number) =>
    value.toLocaleString("en-GB");

  const formatRevenue = (value: number) =>
    `£${(value / 1_000_000).toFixed(2)}M`;

  return (
    <>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-slate-800">
          Welcome to RetailPulse AI
        </h1>

        <p className="mt-2 text-sm text-slate-500">
          Your intelligent retail analytics workspace.
        </p>
      </div>

      {loading && (
        <div className="rounded-xl border border-slate-200 bg-white p-6">
          Loading business metrics...
        </div>
      )}

      {error && (
        <div className="rounded-xl border border-red-200 bg-white p-6 text-red-600">
          {error}
        </div>
      )}

      {summary && (
        <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 xl:grid-cols-4">
          <KPICard
            title="Total Revenue"
            value={formatRevenue(summary.total_revenue)}
            subtitle="Historical dataset revenue"
            icon={PoundSterling}
            color="bg-emerald-100 text-emerald-600"
          />

          <KPICard
            title="Total Orders"
            value={formatNumber(summary.total_orders)}
            subtitle="Unique invoices"
            icon={ShoppingCart}
            color="bg-blue-100 text-blue-600"
          />

          <KPICard
            title="Units Sold"
            value={formatNumber(summary.total_units_sold)}
            subtitle="Total quantity sold"
            icon={Package}
            color="bg-violet-100 text-violet-600"
          />

          <KPICard
            title="Customers"
            value={formatNumber(summary.unique_customers)}
            subtitle="Identified customers"
            icon={Users}
            color="bg-amber-100 text-amber-600"
          />
        </div>
      )}

      <div className="mt-8 space-y-8">
        <RevenueChart />
        <TopProducts />
      </div>

      <p className="mt-8 text-xs text-slate-400">
        All metrics are based on the historical Online Retail II dataset
        (2009–2011).
      </p>
    </>
  );
}

// Main Application
function App() {
  return (
    <div className="flex h-screen overflow-hidden bg-slate-50">
      <Sidebar />

      <main className="flex min-w-0 flex-1 flex-col">
        <Header />

        <section className="flex-1 overflow-y-auto p-8">
          <Suspense fallback={<PageLoader />}>
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/sales" element={<SalesAnalytics />} />
              <Route path="/products" element={<ProductIntelligence />} />
              <Route path="/customers" element={<CustomerIntelligence />} />
              <Route path="/forecasting" element={<DemandForecasting />} />
              <Route path="/inventory" element={<InventoryIntelligence />} />
              <Route path="/copilot" element={<AICopilot />} />
              <Route path="/settings" element={<Settings />} />

              <Route
                path="*"
                element={<Navigate to="/" replace />}
              />
            </Routes>
          </Suspense>
        </section>
      </main>
    </div>
  );
}

export default App;
