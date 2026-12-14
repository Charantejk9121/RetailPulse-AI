
import { useEffect, useRef, useState } from "react";
import {
  Bell,
  Search,
  ChevronDown,
  CalendarDays,
  Settings,
  UserCircle,
  Building2,
  Info,
  X,
  Database,
  Bot,
  CheckCircle2,
  LayoutDashboard,
  ShoppingCart,
  Package,
  Users,
  TrendingUp,
  Boxes,
} from "lucide-react";

import { useLocation, useNavigate } from "react-router-dom";

const pageDetails: Record<string, { title: string; subtitle: string }> = {
  "/": {
    title: "Business Overview",
    subtitle: "Monitor your retail business performance",
  },
  "/sales": {
    title: "Sales Analytics",
    subtitle: "Explore revenue, orders and sales performance",
  },
  "/products": {
    title: "Product Intelligence",
    subtitle: "Understand product performance and trends",
  },
  "/customers": {
    title: "Customer Intelligence",
    subtitle: "Explore customer behaviour and segmentation",
  },
  "/forecasting": {
    title: "Demand Forecasting",
    subtitle: "Analyze historical demand and forecasts",
  },
  "/inventory": {
    title: "Inventory Intelligence",
    subtitle: "Monitor stock levels and replenishment risks",
  },
  "/copilot": {
    title: "AI Copilot",
    subtitle: "Your AI-powered retail business assistant",
  },
  "/settings": {
    title: "Settings",
    subtitle: "Manage your workspace preferences",
  },
};

const searchablePages = [
  {
    label: "Dashboard",
    path: "/",
    description: "Business overview and KPIs",
    keywords: "home overview revenue metrics",
    icon: LayoutDashboard,
  },
  {
    label: "Sales Analytics",
    path: "/sales",
    description: "Revenue and sales performance",
    keywords: "sales revenue orders trends",
    icon: ShoppingCart,
  },
  {
    label: "Product Intelligence",
    path: "/products",
    description: "Product performance and insights",
    keywords: "products stock items best selling",
    icon: Package,
  },
  {
    label: "Customer Intelligence",
    path: "/customers",
    description: "Customer segments and behaviour",
    keywords: "customers rfm champions loyal",
    icon: Users,
  },
  {
    label: "Demand Forecasting",
    path: "/forecasting",
    description: "Demand predictions and model performance",
    keywords: "forecast prediction demand models",
    icon: TrendingUp,
  },
  {
    label: "Inventory Intelligence",
    path: "/inventory",
    description: "Stock levels and replenishment",
    keywords: "inventory stock reorder supply",
    icon: Boxes,
  },
  {
    label: "AI Copilot",
    path: "/copilot",
    description: "Ask questions about your retail business",
    keywords: "ai gemini chatbot assistant questions",
    icon: Bot,
  },
  {
    label: "Settings",
    path: "/settings",
    description: "Workspace preferences and configuration",
    keywords: "settings preferences configuration",
    icon: Settings,
  },
];

export default function Header() {
  const location = useLocation();
  const navigate = useNavigate();

  const [profileOpen, setProfileOpen] = useState(false);
  const [notificationsOpen, setNotificationsOpen] = useState(false);
  const [aboutOpen, setAboutOpen] = useState(false);

  const [searchQuery, setSearchQuery] = useState("");
  const [searchOpen, setSearchOpen] = useState(false);
  const [activeIndex, setActiveIndex] = useState(0);

  const menuRef = useRef<HTMLDivElement>(null);
  const searchRef = useRef<HTMLDivElement>(null);

  const currentPage = pageDetails[location.pathname] ?? {
    title: "RetailPulse AI",
    subtitle: "Retail intelligence workspace",
  };

  const filteredPages = searchablePages.filter((page) => {
    const searchText = `${page.label} ${page.description} ${page.keywords}`.toLowerCase();
    return searchText.includes(searchQuery.trim().toLowerCase());
  });

  function navigateToPage(path: string) {
    navigate(path);
    setSearchQuery("");
    setSearchOpen(false);
    setActiveIndex(0);
    setProfileOpen(false);
    setNotificationsOpen(false);
  }

  function handleSearchKeyDown(
    event: React.KeyboardEvent<HTMLInputElement>
  ) {
    if (event.key === "ArrowDown") {
      event.preventDefault();
      setActiveIndex((current) =>
        Math.min(current + 1, filteredPages.length - 1)
      );
    }

    if (event.key === "ArrowUp") {
      event.preventDefault();
      setActiveIndex((current) => Math.max(current - 1, 0));
    }

    if (event.key === "Enter" && filteredPages.length > 0) {
      event.preventDefault();
      navigateToPage(filteredPages[activeIndex].path);
    }

    if (event.key === "Escape") {
      setSearchOpen(false);
    }
  }

  useEffect(() => {
    function handleOutsideClick(event: MouseEvent) {
      const target = event.target as Node;

      if (menuRef.current && !menuRef.current.contains(target)) {
        setProfileOpen(false);
        setNotificationsOpen(false);
      }

      if (searchRef.current && !searchRef.current.contains(target)) {
        setSearchOpen(false);
      }
    }

    function handleEscape(event: KeyboardEvent) {
      if (event.key === "Escape") {
        setProfileOpen(false);
        setNotificationsOpen(false);
        setAboutOpen(false);
        setSearchOpen(false);
      }
    }

    document.addEventListener("mousedown", handleOutsideClick);
    document.addEventListener("keydown", handleEscape);

    return () => {
      document.removeEventListener("mousedown", handleOutsideClick);
      document.removeEventListener("keydown", handleEscape);
    };
  }, []);

  useEffect(() => {
    setSearchOpen(false);
    setSearchQuery("");
    setActiveIndex(0);
  }, [location.pathname]);

  function openSettings() {
    setProfileOpen(false);
    setNotificationsOpen(false);
    navigate("/settings");
  }

  return (
    <>
      <header className="relative z-30 flex h-20 shrink-0 items-center justify-between border-b border-slate-200 bg-white px-8">
        <div>
          <h2 className="text-xl font-bold text-slate-800">
            {currentPage.title}
          </h2>

          <p className="mt-1 text-xs text-slate-500">
            {currentPage.subtitle}
          </p>
        </div>

        <div ref={menuRef} className="flex items-center gap-5">
          {/* Global Search */}
          <div ref={searchRef} className="relative">
            <div className="flex items-center gap-2 rounded-lg border border-slate-200 px-3 py-2 focus-within:border-indigo-400 focus-within:ring-2 focus-within:ring-indigo-100">
              <Search size={17} className="text-slate-400" />

              <input
                type="text"
                value={searchQuery}
                onChange={(event) => {
                  setSearchQuery(event.target.value);
                  setSearchOpen(true);
                  setActiveIndex(0);
                }}
                onFocus={() => setSearchOpen(true)}
                onKeyDown={handleSearchKeyDown}
                placeholder="Search pages..."
                aria-label="Search pages"
                aria-expanded={searchOpen}
                className="w-36 bg-transparent text-sm outline-none placeholder:text-slate-400"
              />

              {searchQuery && (
                <button
                  onClick={() => {
                    setSearchQuery("");
                    setSearchOpen(true);
                  }}
                  aria-label="Clear search"
                  className="text-slate-400 hover:text-slate-600"
                >
                  <X size={15} />
                </button>
              )}
            </div>

            {searchOpen && searchQuery.trim() && (
              <div className="absolute right-0 top-12 z-50 w-80 overflow-hidden rounded-xl border border-slate-200 bg-white shadow-xl">
                <div className="border-b border-slate-100 px-4 py-3">
                  <p className="text-xs font-semibold uppercase tracking-wide text-slate-400">
                    Search Results
                  </p>
                </div>

                {filteredPages.length > 0 ? (
                  <div className="p-2">
                    {filteredPages.map((page, index) => {
                      const Icon = page.icon;

                      return (
                        <button
                          key={page.path}
                          onClick={() => navigateToPage(page.path)}
                          onMouseEnter={() => setActiveIndex(index)}
                          className={`flex w-full items-center gap-3 rounded-lg px-3 py-3 text-left transition ${
                            activeIndex === index
                              ? "bg-indigo-50"
                              : "hover:bg-slate-50"
                          }`}
                        >
                          <div className="rounded-lg bg-slate-100 p-2 text-slate-600">
                            <Icon size={17} />
                          </div>

                          <div>
                            <p className="text-sm font-semibold text-slate-700">
                              {page.label}
                            </p>
                            <p className="mt-0.5 text-xs text-slate-400">
                              {page.description}
                            </p>
                          </div>
                        </button>
                      );
                    })}
                  </div>
                ) : (
                  <div className="p-6 text-center">
                    <Search
                      size={24}
                      className="mx-auto mb-2 text-slate-300"
                    />
                    <p className="text-sm font-medium text-slate-600">
                      No pages found
                    </p>
                    <p className="mt-1 text-xs text-slate-400">
                      Try another keyword.
                    </p>
                  </div>
                )}

                <div className="border-t border-slate-100 px-4 py-2">
                  <p className="text-[10px] text-slate-400">
                    Use ↑ ↓ to navigate and Enter to open
                  </p>
                </div>
              </div>
            )}
          </div>

          {/* Dataset indicator */}
          <div className="flex items-center gap-2 rounded-lg border border-slate-200 px-3 py-2 text-sm text-slate-600">
            <CalendarDays size={16} />
            <span>Historical Dataset</span>
          </div>

          {/* Notifications */}
          <div className="relative">
            <button
              type="button"
              aria-label="Notifications"
              aria-expanded={notificationsOpen}
              onClick={() => {
                setNotificationsOpen(!notificationsOpen);
                setProfileOpen(false);
              }}
              className={`relative rounded-lg p-2 transition ${
                notificationsOpen
                  ? "bg-blue-50 text-blue-600"
                  : "text-slate-500 hover:bg-slate-100"
              }`}
            >
              <Bell size={20} />
              <span className="absolute right-1 top-1 h-2 w-2 rounded-full bg-blue-500" />
            </button>

            {notificationsOpen && (
              <div className="absolute right-0 top-12 z-50 w-80 overflow-hidden rounded-xl border border-slate-200 bg-white shadow-xl">
                <div className="flex items-center justify-between border-b border-slate-100 p-4">
                  <div>
                    <h3 className="font-semibold text-slate-800">
                      Notifications
                    </h3>
                    <p className="text-xs text-slate-400">
                      Project information and updates
                    </p>
                  </div>

                  <button
                    onClick={() => setNotificationsOpen(false)}
                    className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-100"
                    aria-label="Close notifications"
                  >
                    <X size={17} />
                  </button>
                </div>

                <div className="space-y-1 p-3">
                  <div className="flex gap-3 rounded-lg p-3 hover:bg-slate-50">
                    <div className="h-fit rounded-lg bg-emerald-100 p-2 text-emerald-600">
                      <CheckCircle2 size={17} />
                    </div>
                    <div>
                      <p className="text-sm font-medium text-slate-800">
                        Analytics workspace
                      </p>
                      <p className="mt-1 text-xs leading-5 text-slate-500">
                        Historical retail analytics are available in your workspace.
                      </p>
                    </div>
                  </div>

                  <div className="flex gap-3 rounded-lg p-3 hover:bg-slate-50">
                    <div className="h-fit rounded-lg bg-violet-100 p-2 text-violet-600">
                      <Bot size={17} />
                    </div>
                    <div>
                      <p className="text-sm font-medium text-slate-800">
                        AI Copilot
                      </p>
                      <p className="mt-1 text-xs leading-5 text-slate-500">
                        Ask questions about sales, customers and inventory.
                      </p>
                      <button
                        onClick={() => navigateToPage("/copilot")}
                        className="mt-2 text-xs font-semibold text-indigo-600 hover:text-indigo-800"
                      >
                        Open Copilot →
                      </button>
                    </div>
                  </div>

                  <div className="flex gap-3 rounded-lg p-3 hover:bg-slate-50">
                    <div className="h-fit rounded-lg bg-blue-100 p-2 text-blue-600">
                      <Database size={17} />
                    </div>
                    <div>
                      <p className="text-sm font-medium text-slate-800">
                        Data information
                      </p>
                      <p className="mt-1 text-xs leading-5 text-slate-500">
                        Analytics use historical Online Retail II data from 2009–2011.
                      </p>
                    </div>
                  </div>
                </div>

                <div className="border-t border-slate-100 p-3">
                  <button
                    onClick={openSettings}
                    className="w-full rounded-lg py-2 text-center text-xs font-semibold text-indigo-600 hover:bg-indigo-50"
                  >
                    View Workspace Settings
                  </button>
                </div>
              </div>
            )}
          </div>

          {/* Admin Profile */}
          <div className="relative">
            <button
              type="button"
              aria-expanded={profileOpen}
              onClick={() => {
                setProfileOpen(!profileOpen);
                setNotificationsOpen(false);
              }}
              className={`flex items-center gap-3 rounded-lg px-2 py-2 transition ${
                profileOpen ? "bg-slate-100" : "hover:bg-slate-50"
              }`}
            >
              <div className="flex h-9 w-9 items-center justify-center rounded-full bg-blue-100 text-sm font-bold text-blue-700">
                RP
              </div>

              <div className="text-left">
                <p className="text-sm font-semibold text-slate-700">
                  Admin
                </p>
                <p className="text-xs text-slate-400">Workspace</p>
              </div>

              <ChevronDown
                size={16}
                className={`text-slate-400 transition ${
                  profileOpen ? "rotate-180" : ""
                }`}
              />
            </button>

            {profileOpen && (
              <div className="absolute right-0 top-14 z-50 w-64 overflow-hidden rounded-xl border border-slate-200 bg-white shadow-xl">
                <div className="border-b border-slate-100 p-4">
                  <div className="flex items-center gap-3">
                    <div className="flex h-11 w-11 items-center justify-center rounded-full bg-blue-100 font-bold text-blue-700">
                      RP
                    </div>

                    <div>
                      <p className="font-semibold text-slate-800">
                        Admin
                      </p>
                      <p className="text-xs text-slate-400">
                        RetailPulse Workspace
                      </p>
                    </div>
                  </div>
                </div>

                <div className="space-y-1 p-2">
                  <button
                    onClick={() => {
                      setProfileOpen(false);
                      setAboutOpen(true);
                    }}
                    className="flex w-full items-center gap-3 rounded-lg px-3 py-2.5 text-sm text-slate-600 hover:bg-slate-50"
                  >
                    <UserCircle size={17} />
                    Workspace Profile
                  </button>

                  <button
                    onClick={openSettings}
                    className="flex w-full items-center gap-3 rounded-lg px-3 py-2.5 text-sm text-slate-600 hover:bg-slate-50"
                  >
                    <Settings size={17} />
                    Settings
                  </button>

                  <button
                    onClick={() => {
                      setProfileOpen(false);
                      setAboutOpen(true);
                    }}
                    className="flex w-full items-center gap-3 rounded-lg px-3 py-2.5 text-sm text-slate-600 hover:bg-slate-50"
                  >
                    <Info size={17} />
                    About RetailPulse AI
                  </button>
                </div>

                <div className="border-t border-slate-100 p-3">
                  <div className="flex items-center gap-2 px-2 text-xs text-slate-400">
                    <Building2 size={14} />
                    Analytics Workspace
                  </div>
                  <p className="mt-2 px-2 text-[10px] text-slate-400">
                    Local development workspace
                  </p>
                </div>
              </div>
            )}
          </div>
        </div>
      </header>

      {/* About Modal */}
      {aboutOpen && (
        <div
          className="fixed inset-0 z-[100] flex items-center justify-center bg-slate-950/40 p-4"
          onClick={() => setAboutOpen(false)}
        >
          <div
            role="dialog"
            aria-modal="true"
            aria-labelledby="about-title"
            className="w-full max-w-md rounded-2xl bg-white p-6 shadow-2xl"
            onClick={(event) => event.stopPropagation()}
          >
            <div className="mb-5 flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-blue-600 text-xl font-bold text-white">
                  R
                </div>
                <div>
                  <h2 id="about-title" className="font-bold text-slate-800">
                    RetailPulse AI
                  </h2>
                  <p className="text-xs text-slate-400">
                    Retail Intelligence Platform
                  </p>
                </div>
              </div>

              <button
                onClick={() => setAboutOpen(false)}
                aria-label="Close about dialog"
                className="rounded-lg p-2 text-slate-400 hover:bg-slate-100"
              >
                <X size={19} />
              </button>
            </div>

            <p className="text-sm leading-6 text-slate-600">
              RetailPulse AI transforms historical retail transaction
              data into actionable business insights using analytics,
              demand forecasting, inventory intelligence and AI-powered
              conversations.
            </p>

            <div className="mt-5 space-y-3 rounded-xl bg-slate-50 p-4 text-sm">
              <div className="flex justify-between gap-3">
                <span className="text-slate-500">Frontend</span>
                <span className="font-medium text-slate-700">
                  React + TypeScript
                </span>
              </div>
              <div className="flex justify-between gap-3">
                <span className="text-slate-500">Backend</span>
                <span className="font-medium text-slate-700">FastAPI</span>
              </div>
              <div className="flex justify-between gap-3">
                <span className="text-slate-500">Database</span>
                <span className="font-medium text-slate-700">PostgreSQL</span>
              </div>
              <div className="flex justify-between gap-3">
                <span className="text-slate-500">AI Provider</span>
                <span className="font-medium text-slate-700">Google Gemini</span>
              </div>
            </div>

            <p className="mt-4 text-xs leading-5 text-slate-400">
              Analytics are based on historical Online Retail II data
              from 2009–2011. Inventory inputs are simulated and forecasts
              are experimental.
            </p>

            <button
              onClick={() => setAboutOpen(false)}
              className="mt-5 w-full rounded-lg bg-blue-600 py-2.5 text-sm font-semibold text-white hover:bg-blue-700"
            >
              Close
            </button>
          </div>
        </div>
      )}
    </>
  );
}
