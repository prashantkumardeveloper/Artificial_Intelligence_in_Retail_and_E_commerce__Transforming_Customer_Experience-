"use client";

import React, { useEffect, useState } from "react";
import {
  BarChart3,
  Bot,
  Database,
  FileSearch,
  Home,
  Menu,
  ShoppingBag,
  Sparkles,
  TrendingUp,
  X,
} from "lucide-react";
import {
  HomeModule,
  PricingModule,
  RecommenderModule,
  SupportModule,
  type OverviewPayload,
} from "@/components/ModulesPrimary";
import {
  AnalyticsModule,
  ExplorerModule,
  PredictionModule,
  ResearchModule,
} from "@/components/ModulesSecondary";
import { APP_META, DEVELOPER_INFO } from "@/lib/config";

const NAV_ITEMS = [
  { id: "home", label: "Home Dashboard", icon: Home },
  { id: "recommender", label: "AI Product Recommender", icon: Sparkles },
  { id: "support", label: "AI Customer Support", icon: Bot },
  { id: "pricing", label: "Dynamic Pricing Engine", icon: TrendingUp },
  { id: "predict", label: "Purchase Intent ML", icon: ShoppingBag },
  { id: "analytics", label: "Retail Analytics", icon: BarChart3 },
  { id: "research", label: "Research & Model Audit", icon: FileSearch },
  { id: "explorer", label: "Data & Inventory Explorer", icon: Database },
];

export default function RetailMindApp() {
  const [activeTab, setActiveTab] = useState("home");
  const [mobileOpen, setMobileOpen] = useState(false);
  const [overview, setOverview] = useState<OverviewPayload | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetch("/api/overview")
      .then((res) => {
        if (!res.ok) throw new Error(`API error (${res.status})`);
        return res.json();
      })
      .then(setOverview)
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load platform data"));
  }, []);

  const SidebarContent = (
    <div className="flex h-full flex-col justify-between p-4">
      <div>
        <div className="mb-5 flex items-center justify-between border-b border-slate-200 pb-4">
          <div>
            <div className="text-lg font-extrabold text-slate-900">🛍️ {APP_META.name}</div>
            <div className="text-xs text-slate-500">v{APP_META.version} • Retail AI Intelligence</div>
          </div>
          <button onClick={() => setMobileOpen(false)} className="lg:hidden rounded-lg p-1 text-slate-500 hover:bg-slate-100">
            <X className="h-5 w-5" />
          </button>
        </div>

        <nav className="space-y-1">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const active = activeTab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => {
                  setActiveTab(item.id);
                  setMobileOpen(false);
                }}
                className={`flex w-full items-center gap-2.5 rounded-xl px-3 py-2.5 text-left text-xs font-semibold transition ${
                  active ? "bg-blue-600 text-white shadow-sm" : "text-slate-700 hover:bg-slate-100"
                }`}
              >
                <Icon className="h-4 w-4 shrink-0" />
                <span className="truncate">{item.label}</span>
              </button>
            );
          })}
        </nav>

        <div className="mt-6 space-y-2 border-t border-slate-200 pt-4 text-[11px]">
          <div className="font-bold uppercase tracking-wider text-slate-500">System Health</div>
          <div className="rounded-lg bg-emerald-50 px-2.5 py-1.5 font-semibold text-emerald-800 border border-emerald-200">
            ● Production API Online
          </div>
          <div className="rounded-lg bg-blue-50 px-2.5 py-1.5 font-semibold text-blue-800 border border-blue-200">
            ● Synthetic Demo Dataset Active
          </div>
        </div>
      </div>

      <div className="mt-6 border-t border-slate-200 pt-4 text-[11px] text-slate-600 space-y-1">
        <div><b>Developer:</b> {DEVELOPER_INFO.name}</div>
        <div>
          <a href={DEVELOPER_INFO.emailHref} className="text-blue-600 hover:underline break-all">
            {DEVELOPER_INFO.email}
          </a>
        </div>
        <div>
          <a href={DEVELOPER_INFO.phoneHref} className="text-blue-600 hover:underline">
            {DEVELOPER_INFO.phone}
          </a>
        </div>
      </div>
    </div>
  );

  return (
    <div className="flex min-h-screen bg-slate-50 overflow-x-hidden">
      {/* Desktop Sidebar */}
      <aside className="hidden lg:block w-64 shrink-0 border-r border-slate-200 bg-white sticky top-0 h-screen overflow-y-auto">
        {SidebarContent}
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <div className="fixed inset-0 bg-slate-900/40" onClick={() => setMobileOpen(false)} />
          <div className="relative z-10 w-64 bg-white h-full overflow-y-auto shadow-xl">{SidebarContent}</div>
        </div>
      )}

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="lg:hidden sticky top-0 z-30 flex items-center justify-between border-b border-slate-200 bg-white px-4 py-3">
          <div className="font-extrabold text-slate-900">🛍️ {APP_META.name}</div>
          <button
            onClick={() => setMobileOpen(true)}
            className="rounded-lg border border-slate-200 p-1.5 text-slate-700"
            aria-label="Open menu"
          >
            <Menu className="h-5 w-5" />
          </button>
        </header>

        <main className="flex-1 mx-auto w-full max-w-7xl px-4 sm:px-6 lg:px-8 py-6">
          {error ? (
            <div className="rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-800">{error}</div>
          ) : !overview ? (
            <div className="py-12 text-center text-sm text-slate-500">Loading RetailMind AI intelligence modules...</div>
          ) : (
            <>
              {activeTab === "home" && <HomeModule overview={overview} onNavigate={setActiveTab} />}
              {activeTab === "recommender" && <RecommenderModule overview={overview} />}
              {activeTab === "support" && <SupportModule />}
              {activeTab === "pricing" && <PricingModule overview={overview} />}
              {activeTab === "predict" && <PredictionModule />}
              {activeTab === "analytics" && <AnalyticsModule overview={overview} />}
              {activeTab === "research" && <ResearchModule />}
              {activeTab === "explorer" && <ExplorerModule />}
            </>
          )}

          {/* Persistent Developer Attribution Footer */}
          <footer className="mt-10 rounded-xl border border-slate-200 bg-white px-5 py-4 text-xs text-slate-600 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2 shadow-sm">
            <div>
              <b>{APP_META.name}</b> v{APP_META.version} — <i>{DEVELOPER_INFO.paperTitle}</i>
            </div>
            <div className="flex flex-wrap items-center gap-2">
              <span>Developed by <b>{DEVELOPER_INFO.name}</b></span>
              <span>|</span>
              <a href={DEVELOPER_INFO.emailHref} className="font-semibold text-blue-600 hover:underline">
                {DEVELOPER_INFO.email}
              </a>
              <span>|</span>
              <a href={DEVELOPER_INFO.phoneHref} className="font-semibold text-blue-600 hover:underline">
                {DEVELOPER_INFO.phone}
              </a>
            </div>
          </footer>
        </main>
      </div>
    </div>
  );
}
