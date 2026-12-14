
import {
  LayoutDashboard,
  ShoppingCart,
  Package,
  Users,
  TrendingUp,
  Boxes,
  Bot,
  Settings,
  ChevronLeft,
} from "lucide-react";

import { NavLink } from "react-router-dom";

const navigation = [
  {
    title: "OVERVIEW",
    items: [
      { label: "Dashboard", icon: LayoutDashboard, path: "/" },
    ],
  },
  {
    title: "INTELLIGENCE",
    items: [
      { label: "Sales Analytics", icon: ShoppingCart, path: "/sales" },
      { label: "Product Intelligence", icon: Package, path: "/products" },
      { label: "Customer Intelligence", icon: Users, path: "/customers" },
      { label: "Demand Forecasting", icon: TrendingUp, path: "/forecasting" },
      { label: "Inventory Intelligence", icon: Boxes, path: "/inventory" },
    ],
  },
  {
    title: "AI & SYSTEM",
    items: [
      { label: "AI Copilot", icon: Bot, path: "/copilot" },
      { label: "Settings", icon: Settings, path: "/settings" },
    ],
  },
];

export default function Sidebar() {
  return (
    <aside className="flex h-screen w-64 flex-col bg-[#101827] text-slate-300">

      {/* Brand */}
      <div className="flex h-20 items-center gap-3 border-b border-slate-700/60 px-6">
        <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-blue-600 text-xl font-bold text-white">
          R
        </div>

        <div>
          <h1 className="text-lg font-bold tracking-wide text-white">
            RetailPulse
          </h1>
          <p className="text-xs text-slate-400">
            AI Intelligence Platform
          </p>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 space-y-7 overflow-y-auto px-4 py-7">
        {navigation.map((section) => (
          <div key={section.title}>
            <p className="mb-3 px-3 text-[10px] font-bold tracking-[2px] text-slate-500">
              {section.title}
            </p>

            <div className="space-y-1">
              {section.items.map((item) => {
                const Icon = item.icon;

                return (
                  <NavLink
                    key={item.label}
                    to={item.path}
                    end={item.path === "/"}
                    className={({ isActive }) =>
                      `flex w-full items-center gap-3 rounded-lg px-3 py-3 text-sm transition ${
                        isActive
                          ? "bg-blue-600 text-white shadow-lg shadow-blue-950/30"
                          : "text-slate-400 hover:bg-slate-800 hover:text-white"
                      }`
                    }
                  >
                    <Icon size={18} />
                    <span>{item.label}</span>
                  </NavLink>
                );
              })}
            </div>
          </div>
        ))}
      </nav>

      {/* Bottom section */}
      <div className="border-t border-slate-700/60 p-4">
        <div className="flex items-center justify-between rounded-lg bg-slate-800/70 p-3">
          <div>
            <p className="text-xs font-semibold text-white">
              RetailPulse AI
            </p>
            <p className="mt-1 text-[10px] text-slate-400">
              Analytics Workspace
            </p>
          </div>

          <ChevronLeft size={17} className="text-slate-400" />
        </div>
      </div>

    </aside>
  );
}
