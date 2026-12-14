
import {
  Settings as SettingsIcon,
  Database,
  Bot,
  ShieldCheck,
  Info,
  CheckCircle2,
  AlertCircle,
  Coins,
  BarChart3,
} from "lucide-react";

const settingsSections = [
  {
    title: "General Preferences",
    description: "Application and workspace information",
    icon: SettingsIcon,
    items: [
      {
        label: "Application",
        value: "RetailPulse AI",
      },
      {
        label: "Workspace",
        value: "Analytics Workspace",
      },
      {
        label: "Currency",
        value: "GBP (£)",
      },
      {
        label: "Date Format",
        value: "DD/MM/YYYY",
      },
    ],
  },
  {
    title: "Data Management",
    description: "Information about your analytics dataset",
    icon: Database,
    items: [
      {
        label: "Dataset",
        value: "UCI Online Retail II",
      },
      {
        label: "Historical Period",
        value: "2009–2011",
      },
      {
        label: "Clean Records",
        value: "1,007,913",
      },
      {
        label: "Products Analyzed",
        value: "4,917",
      },
    ],
  },
];

export default function Settings() {
  return (
    <div className="space-y-8 pb-8">

      {/* Page introduction */}
      <div>
        <h1 className="text-2xl font-bold text-slate-800">
          Workspace Settings
        </h1>
        <p className="mt-2 text-sm text-slate-500">
          Manage your RetailPulse AI workspace and review system information.
        </p>
      </div>

      {/* Workspace overview */}
      <div className="grid grid-cols-1 gap-5 md:grid-cols-3">

        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <div className="flex items-center gap-3">
            <div className="rounded-lg bg-blue-100 p-3 text-blue-600">
              <BarChart3 size={21} />
            </div>
            <div>
              <p className="text-sm text-slate-500">Platform</p>
              <p className="font-semibold text-slate-800">
                RetailPulse AI
              </p>
            </div>
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <div className="flex items-center gap-3">
            <div className="rounded-lg bg-emerald-100 p-3 text-emerald-600">
              <Database size={21} />
            </div>
            <div>
              <p className="text-sm text-slate-500">Data Source</p>
              <p className="font-semibold text-slate-800">
                Historical Retail Data
              </p>
            </div>
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <div className="flex items-center gap-3">
            <div className="rounded-lg bg-violet-100 p-3 text-violet-600">
              <Coins size={21} />
            </div>
            <div>
              <p className="text-sm text-slate-500">Currency</p>
              <p className="font-semibold text-slate-800">
                British Pound (£)
              </p>
            </div>
          </div>
        </div>

      </div>

      {/* General and data settings */}
      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">

        {settingsSections.map((section) => {
          const Icon = section.icon;

          return (
            <div
              key={section.title}
              className="rounded-xl border border-slate-200 bg-white p-6"
            >
              <div className="mb-6 flex items-center gap-3">
                <div className="rounded-lg bg-slate-100 p-3 text-slate-600">
                  <Icon size={20} />
                </div>

                <div>
                  <h2 className="font-semibold text-slate-800">
                    {section.title}
                  </h2>
                  <p className="text-xs text-slate-500">
                    {section.description}
                  </p>
                </div>
              </div>

              <div className="space-y-4">
                {section.items.map((item) => (
                  <div
                    key={item.label}
                    className="flex items-center justify-between gap-4 border-b border-slate-100 pb-3 last:border-0 last:pb-0"
                  >
                    <span className="text-sm text-slate-500">
                      {item.label}
                    </span>

                    <span className="text-right text-sm font-medium text-slate-800">
                      {item.value}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          );
        })}

      </div>

      {/* AI Copilot */}
      <div className="rounded-xl border border-slate-200 bg-white p-6">
        <div className="mb-5 flex items-center gap-3">
          <div className="rounded-lg bg-violet-100 p-3 text-violet-600">
            <Bot size={21} />
          </div>

          <div>
            <h2 className="font-semibold text-slate-800">
              AI Copilot Configuration
            </h2>
            <p className="text-xs text-slate-500">
              Gemini-powered business intelligence
            </p>
          </div>
        </div>

        <div className="flex flex-col justify-between gap-4 rounded-lg bg-slate-50 p-4 sm:flex-row sm:items-center">
          <div>
            <p className="text-sm font-medium text-slate-800">
              AI Provider
            </p>
            <p className="mt-1 text-xs text-slate-500">
              Google Gemini API
            </p>
          </div>

          <div className="flex items-center gap-2 text-sm font-medium text-emerald-600">
            <CheckCircle2 size={17} />
            Configured
          </div>
        </div>

        <p className="mt-3 text-xs text-slate-400">
          API credentials are stored in backend environment variables.
          They are not displayed in this interface.
        </p>
      </div>

      {/* System status */}
      <div className="rounded-xl border border-slate-200 bg-white p-6">
        <div className="mb-5 flex items-center gap-3">
          <ShieldCheck size={21} className="text-emerald-600" />
          <div>
            <h2 className="font-semibold text-slate-800">
              System Information
            </h2>
            <p className="text-xs text-slate-500">
              Current application configuration
            </p>
          </div>
        </div>

        <div className="space-y-4">

          <div className="flex items-center justify-between gap-3">
            <span className="text-sm text-slate-600">
              Frontend
            </span>
            <span className="flex items-center gap-2 text-sm text-emerald-600">
              <CheckCircle2 size={16} />
              Available
            </span>
          </div>

          <div className="flex items-center justify-between gap-3">
            <span className="text-sm text-slate-600">
              Backend API
            </span>
            <span className="flex items-center gap-2 text-sm text-slate-500">
              <AlertCircle size={16} />
              Status not checked
            </span>
          </div>

          <div className="flex items-center justify-between gap-3">
            <span className="text-sm text-slate-600">
              PostgreSQL
            </span>
            <span className="flex items-center gap-2 text-sm text-slate-500">
              <AlertCircle size={16} />
              Status not checked
            </span>
          </div>

        </div>
      </div>

      {/* About */}
      <div className="rounded-xl border border-blue-100 bg-blue-50 p-5">
        <div className="flex items-start gap-3">
          <Info size={20} className="mt-0.5 text-blue-600" />
          <div>
            <h3 className="font-semibold text-blue-900">
              About RetailPulse AI
            </h3>
            <p className="mt-1 text-sm leading-6 text-blue-800">
              RetailPulse AI is a retail intelligence platform built
              using React, TypeScript, FastAPI, PostgreSQL and
              Google Gemini. Its analytics are based on historical
              Online Retail II data from 2009–2011.
            </p>
          </div>
        </div>
      </div>

    </div>
  );
}
