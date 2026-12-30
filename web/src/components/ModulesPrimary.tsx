"use client";

import React, { useEffect, useState } from "react";
import {
  AlertTriangle,
  Bot,
  CheckCircle2,
  Mail,
  MessageSquare,
  Phone,
  Search,
  Send,
  ShieldCheck,
  Sparkles,
  TrendingUp,
} from "lucide-react";
import { AreaLineChart, DonutChartCard, HorizontalBarList } from "@/components/Charts";
import { APP_META, DEVELOPER_INFO } from "@/lib/config";
import type {
  Customer,
  Order,
  PricingCalculation,
  Product,
  RecommendedItem,
  SimilarItem,
  SupportTicket,
} from "@/lib/types";

export interface OverviewPayload {
  kpis: {
    total_products: number;
    total_categories: number;
    total_customers: number;
    total_orders: number;
    total_transactions: number;
    total_revenue: number;
    avg_order_value: number;
    fulfillment_rate_pct: number;
    low_stock_count: number;
    essential_count: number;
  };
  monthlyTrend: { month: string; revenue: number; orders: number; units: number }[];
  categoryShare: { category: string; revenue: number; share_pct: number }[];
  recentOrders: Order[];
  insights: { badge: string; title: string; detail: string }[];
  categories: string[];
  customersPreview: Customer[];
  products: Product[];
}

export function PageHeader({ badge, title, subtitle }: { badge: string; title: string; subtitle: string }) {
  return (
    <div className="mb-6 border-b border-slate-200 pb-4">
      <span className="inline-block rounded-full border border-blue-200 bg-blue-50 px-3 py-0.5 text-xs font-semibold uppercase tracking-wider text-blue-700">
        {badge}
      </span>
      <h1 className="mt-2 text-2xl sm:text-3xl font-extrabold tracking-tight text-slate-900">{title}</h1>
      <p className="mt-1 text-sm text-slate-600">{subtitle}</p>
    </div>
  );
}

// ---------------------------------------------------------------------------
// 1. HOME DASHBOARD
// ---------------------------------------------------------------------------
export function HomeModule({
  overview,
  onNavigate,
}: {
  overview: OverviewPayload;
  onNavigate: (tab: string) => void;
}) {
  const { kpis, monthlyTrend, categoryShare, recentOrders, insights } = overview;

  const kpiCards = [
    { label: "Catalog SKUs", value: String(kpis.total_products), delta: `Across ${kpis.total_categories} categories` },
    { label: "Customer Profiles", value: String(kpis.total_customers), delta: "4 loyalty tiers active" },
    { label: "Trackable Orders", value: String(kpis.total_orders), delta: `${kpis.fulfillment_rate_pct}% fulfilled` },
    { label: "Gross Revenue", value: `₹${kpis.total_revenue.toLocaleString("en-IN")}`, delta: `AOV ₹${kpis.avg_order_value.toLocaleString("en-IN")}` },
    { label: "Low-Stock Alerts", value: String(kpis.low_stock_count), delta: `${kpis.essential_count} essential protected` },
  ];

  const quickNav = [
    { id: "recommender", label: "🎯 Personalized Recommender" },
    { id: "support", label: "💬 AI Customer Support" },
    { id: "pricing", label: "📈 Dynamic Pricing Engine" },
    { id: "predict", label: "🤖 Purchase Intent ML" },
    { id: "analytics", label: "📊 Retail Analytics" },
    { id: "research", label: "📑 Research & Model Audit" },
  ];

  return (
    <div>
      <PageHeader
        badge="Executive Control Center"
        title="Artificial Intelligence in Retail & E-Commerce"
        subtitle="Unified AI Intelligence Platform transforming customer experience through personalized recommendations, conversational support, ethical dynamic pricing, and purchase prediction."
      />

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4 mb-6">
        {kpiCards.map((k) => (
          <div key={k.label} className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
            <div className="text-xs font-semibold uppercase tracking-wider text-slate-500">{k.label}</div>
            <div className="mt-1.5 text-2xl font-extrabold text-slate-900 tabular-nums">{k.value}</div>
            <div className="mt-1 text-xs font-semibold text-emerald-600">{k.delta}</div>
          </div>
        ))}
      </div>

      <div className="mb-6">
        <h2 className="mb-3 text-base font-bold text-slate-900">🚀 Quick Module Navigation</h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
          {quickNav.map((item) => (
            <button
              key={item.id}
              onClick={() => onNavigate(item.id)}
              className="rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-left text-sm font-semibold text-slate-800 shadow-sm transition hover:border-blue-400 hover:bg-blue-50/50"
            >
              {item.label}
            </button>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 mb-6">
        <div className="lg:col-span-7 min-w-0">
          <AreaLineChart
            title="📈 Monthly Revenue & Order Velocity (₹)"
            data={monthlyTrend.map((m) => ({ label: m.month, value: m.revenue }))}
          />
        </div>
        <div className="lg:col-span-5 min-w-0 space-y-2.5">
          <div className="text-sm font-bold text-slate-900">🧠 AI-Powered Operational Insights</div>
          {insights.map((ins) => (
            <div key={ins.badge} className="rounded-xl border border-slate-200 border-l-4 border-l-blue-600 bg-white p-3.5 shadow-sm">
              <span className="inline-block rounded-full bg-blue-100 px-2.5 py-0.5 text-[11px] font-semibold text-blue-800">
                {ins.badge}
              </span>
              <div className="mt-1 text-sm font-bold text-slate-900">{ins.title}</div>
              <div className="mt-0.5 text-xs text-slate-600">{ins.detail}</div>
            </div>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 mb-8">
        <div className="lg:col-span-5 min-w-0">
          <DonutChartCard
            title="🗂️ Category Revenue Share"
            slices={categoryShare.map((c) => ({ label: c.category, value: c.revenue }))}
          />
        </div>
        <div className="lg:col-span-7 min-w-0 rounded-xl border border-slate-200 bg-white p-4 shadow-sm overflow-x-auto">
          <div className="mb-3 text-sm font-bold text-slate-900">🧾 Recent Customer Transactions</div>
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-200 text-slate-500">
                <th className="py-2 pr-3">Order ID</th>
                <th className="py-2 pr-3">Customer</th>
                <th className="py-2 pr-3">Product</th>
                <th className="py-2 pr-3">Amount</th>
                <th className="py-2">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {recentOrders.map((o) => (
                <tr key={o.order_id}>
                  <td className="py-2 pr-3 font-mono font-semibold text-slate-800">{o.order_id}</td>
                  <td className="py-2 pr-3 text-slate-700">{o.customer_name}</td>
                  <td className="py-2 pr-3 text-slate-700 max-w-[180px] truncate">{o.product_name}</td>
                  <td className="py-2 pr-3 font-semibold text-slate-900">₹{o.total_amount.toLocaleString("en-IN")}</td>
                  <td className="py-2">
                    <span className="rounded-full bg-slate-100 px-2 py-0.5 text-[11px] font-medium text-slate-700">
                      {o.status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Mandatory Developer & Technical Support Section */}
      <div className="rounded-2xl border border-slate-300 bg-white p-5 shadow-sm">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <div className="text-xs font-bold uppercase tracking-wider text-blue-600">
              Platform Engineering & Research Lead
            </div>
            <h3 className="mt-1 text-lg font-extrabold text-slate-900">Developed by {DEVELOPER_INFO.name}</h3>
            <p className="text-sm text-slate-600">
              {DEVELOPER_INFO.role} • {DEVELOPER_INFO.affiliation}
            </p>
            <div className="mt-4 space-y-2 text-sm">
              <div className="flex items-center gap-2">
                <Mail className="h-4 w-4 text-blue-600" />
                <a href={DEVELOPER_INFO.emailHref} className="font-semibold text-blue-600 hover:underline">
                  {DEVELOPER_INFO.email}
                </a>
              </div>
              <div className="flex items-center gap-2">
                <Phone className="h-4 w-4 text-blue-600" />
                <a href={DEVELOPER_INFO.phoneHref} className="font-semibold text-blue-600 hover:underline">
                  {DEVELOPER_INFO.phone}
                </a>
              </div>
            </div>
          </div>
          <div className="rounded-xl bg-slate-50 p-4 border border-slate-200 text-xs text-slate-700 space-y-1.5">
            <div className="font-bold uppercase tracking-wider text-emerald-700">Academic & Deployment Metadata</div>
            <div><b>Platform:</b> {APP_META.name} v{APP_META.version}</div>
            <div><b>Architecture:</b> Next.js App Router + TypeScript AI/ML API + Python/Streamlit Core</div>
            <div><b>Research Basis:</b> {DEVELOPER_INFO.paperCitation}</div>
            <div><b>Data Mode:</b> Clearly labelled synthetic demonstration dataset</div>
          </div>
        </div>
      </div>
    </div>
  );
}

// ---------------------------------------------------------------------------
// 2. AI PRODUCT RECOMMENDER
// ---------------------------------------------------------------------------
export function RecommenderModule({ overview }: { overview: OverviewPayload }) {
  const [mode, setMode] = useState<"personalized" | "similar">("personalized");
  const [customerId, setCustomerId] = useState<string>("");
  const [category, setCategory] = useState<string>("All Categories");
  const [maxBudget, setMaxBudget] = useState<number>(8000);
  const [minRating, setMinRating] = useState<number>(4.0);
  const [searchQuery, setSearchQuery] = useState<string>("");
  const [inStockOnly, setInStockOnly] = useState<boolean>(true);
  const [wContent, setWContent] = useState<number>(0.45);
  const [wCollab, setWCollab] = useState<number>(0.35);
  const [wRating, setWRating] = useState<number>(0.2);

  const [recs, setRecs] = useState<RecommendedItem[]>([]);
  const [profile, setProfile] = useState<(Customer & { purchased_categories: string }) | null>(null);
  const [refProductId, setRefProductId] = useState<string>(overview.products[0]?.product_id || "PRD-101");
  const [similarItems, setSimilarItems] = useState<SimilarItem[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    let active = true;
    setLoading(true);
    if (mode === "personalized") {
      fetch("/api/recommend", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          customerId: customerId || null,
          category: category === "All Categories" ? null : category,
          maxBudget,
          minRating,
          searchQuery: searchQuery || null,
          inStockOnly,
          topK: 6,
          wContent,
          wCollab,
          wRating,
        }),
      })
        .then((r) => r.json())
        .then((d) => {
          if (!active) return;
          setRecs(d.recommendations || []);
          setProfile(d.customerProfile || null);
          setLoading(false);
        });
    } else {
      fetch("/api/recommend", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ mode: "similar", productId: refProductId, topK: 4 }),
      })
        .then((r) => r.json())
        .then((d) => {
          if (!active) return;
          setSimilarItems(d.similar || []);
          setLoading(false);
        });
    }
    return () => {
      active = false;
    };
  }, [mode, customerId, category, maxBudget, minRating, searchQuery, inStockOnly, wContent, wCollab, wRating, refProductId]);

  return (
    <div>
      <PageHeader
        badge="Personalization & XAI"
        title="AI Product Recommendation Engine"
        subtitle="Hybrid Content-Based (TF-IDF) + Collaborative Filtering with Explainable AI (XAI) Justifications"
      />

      <div className="mb-5 flex gap-2">
        <button
          onClick={() => setMode("personalized")}
          className={`rounded-lg px-4 py-2 text-sm font-semibold ${
            mode === "personalized" ? "bg-blue-600 text-white" : "bg-white border border-slate-200 text-slate-700"
          }`}
        >
          🎯 Personalized Shopper Recommendations
        </button>
        <button
          onClick={() => setMode("similar")}
          className={`rounded-lg px-4 py-2 text-sm font-semibold ${
            mode === "similar" ? "bg-blue-600 text-white" : "bg-white border border-slate-200 text-slate-700"
          }`}
        >
          🔗 Product-to-Product Similarity
        </button>
      </div>

      {mode === "personalized" ? (
        <>
          <div className="mb-5 rounded-xl border border-slate-200 bg-white p-4 shadow-sm space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div>
                <label className="block text-xs font-semibold text-slate-600 mb-1">Customer Profile</label>
                <select
                  value={customerId}
                  onChange={(e) => {
                    const cid = e.target.value;
                    setCustomerId(cid);
                    const found = overview.customersPreview.find((c) => c.customer_id === cid);
                    if (found) {
                      setCategory(found.preferred_category);
                      setMaxBudget(found.budget);
                    }
                  }}
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                >
                  <option value="">None (Guest Shopper)</option>
                  {overview.customersPreview.map((c) => (
                    <option key={c.customer_id} value={c.customer_id}>
                      {c.customer_id} — {c.name} ({c.loyalty_tier}, {c.preferred_category})
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-600 mb-1">Category Filter</label>
                <select
                  value={category}
                  onChange={(e) => setCategory(e.target.value)}
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                >
                  <option value="All Categories">All Categories</option>
                  {overview.categories.map((cat) => (
                    <option key={cat} value={cat}>{cat}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-600 mb-1">Max Budget: ₹{maxBudget.toLocaleString("en-IN")}</label>
                <input
                  type="range"
                  min={500}
                  max={25000}
                  step={500}
                  value={maxBudget}
                  onChange={(e) => setMaxBudget(Number(e.target.value))}
                  className="w-full mt-2"
                />
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 items-center">
              <div className="relative">
                <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
                <input
                  type="text"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder="Keyword search (wireless, ergonomic, yoga...)"
                  className="w-full rounded-lg border border-slate-300 pl-9 pr-3 py-2 text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-600 mb-1">Min Rating: {minRating.toFixed(1)}★</label>
                <input
                  type="range"
                  min={0}
                  max={5}
                  step={0.1}
                  value={minRating}
                  onChange={(e) => setMinRating(Number(e.target.value))}
                  className="w-full"
                />
              </div>
              <label className="flex items-center gap-2 text-sm font-medium text-slate-700 cursor-pointer">
                <input type="checkbox" checked={inStockOnly} onChange={(e) => setInStockOnly(e.target.checked)} />
                In-Stock Items Only
              </label>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 pt-2 border-t border-slate-100 text-xs">
              <div>
                <span className="font-semibold text-slate-600">Content Weight: {wContent.toFixed(2)}</span>
                <input type="range" min={0} max={1} step={0.05} value={wContent} onChange={(e) => setWContent(Number(e.target.value))} className="w-full" />
              </div>
              <div>
                <span className="font-semibold text-slate-600">Collaborative Weight: {wCollab.toFixed(2)}</span>
                <input type="range" min={0} max={1} step={0.05} value={wCollab} onChange={(e) => setWCollab(Number(e.target.value))} className="w-full" />
              </div>
              <div>
                <span className="font-semibold text-slate-600">Rating Weight: {wRating.toFixed(2)}</span>
                <input type="range" min={0} max={1} step={0.05} value={wRating} onChange={(e) => setWRating(Number(e.target.value))} className="w-full" />
              </div>
            </div>
          </div>

          {profile && (
            <div className="mb-4 rounded-xl border border-blue-200 bg-blue-50 px-4 py-2.5 text-xs text-blue-900">
              <b>Active Shopper:</b> {profile.name} ({profile.loyalty_tier}) • <b>Preferred:</b> {profile.preferred_category} • <b>Past Purchases:</b> {profile.purchased_categories}
            </div>
          )}

          {loading ? (
            <div className="text-sm text-slate-500">Computing TF-IDF & collaborative rankings...</div>
          ) : recs.length === 0 ? (
            <div className="rounded-xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-800">
              No products match your current filters. Try raising the maximum budget or clearing keyword filters.
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {recs.map((item) => (
                <div key={item.product_id} className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
                  <div className="flex items-start justify-between gap-2">
                    <div className="font-bold text-slate-900">#{item.rank} {item.name}</div>
                    <span className="shrink-0 rounded-full bg-blue-100 px-2.5 py-0.5 text-xs font-bold text-blue-800">
                      {item.match_score_pct}% Match
                    </span>
                  </div>
                  <div className="mt-1 text-xs text-slate-500">
                    <b>{item.brand}</b> • {item.category} • ⭐ {item.rating} ({item.reviews_count} reviews) •{" "}
                    <span className={item.stock > 0 ? "text-emerald-700 font-semibold" : "text-red-600 font-semibold"}>
                      {item.stock > 0 ? `In Stock (${item.stock})` : "Out of Stock"}
                    </span>
                  </div>
                  <p className="mt-2 text-xs text-slate-600">{item.description}</p>
                  <div className="mt-3 flex items-center justify-between">
                    <span className="text-lg font-extrabold text-slate-900">₹{item.price.toLocaleString("en-IN")}</span>
                    <span className="text-[11px] text-slate-500">
                      Content {item.content_pct.toFixed(0)}% • Collab {item.collab_pct.toFixed(0)}% • Quality {item.quality_pct.toFixed(0)}%
                    </span>
                  </div>
                  <div className="mt-3 rounded-lg border-l-4 border-emerald-600 bg-emerald-50/70 p-2.5 text-xs text-emerald-950 space-y-0.5">
                    <div className="font-bold flex items-center gap-1"><Sparkles className="h-3.5 w-3.5" /> Explainable AI Justification</div>
                    {item.explanations.map((exp, i) => (
                      <div key={i}>• {exp}</div>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          )}
        </>
      ) : (
        <div>
          <div className="mb-4 max-w-md">
            <label className="block text-xs font-semibold text-slate-600 mb-1">Reference Product</label>
            <select
              value={refProductId}
              onChange={(e) => setRefProductId(e.target.value)}
              className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
            >
              {overview.products.map((p) => (
                <option key={p.product_id} value={p.product_id}>{p.product_id} — {p.name} ({p.category})</option>
              ))}
            </select>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {similarItems.map((sim) => (
              <div key={sim.product_id} className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-slate-900">{sim.name}</span>
                  <span className="rounded-full bg-blue-100 px-2.5 py-0.5 text-xs font-bold text-blue-800">{sim.similarity_pct}% Similar</span>
                </div>
                <div className="mt-1 text-xs text-slate-500">
                  {sim.brand} • {sim.category} • ⭐ {sim.rating} • ₹{sim.price.toLocaleString("en-IN")}
                </div>
                <div className="mt-3 rounded-lg border-l-4 border-emerald-600 bg-emerald-50/70 p-2.5 text-xs text-emerald-950">
                  {sim.reason}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

// ---------------------------------------------------------------------------
// 3. AI CUSTOMER SUPPORT & TICKETING
// ---------------------------------------------------------------------------
export function SupportModule() {
  const [messages, setMessages] = useState<{ role: "assistant" | "user"; content: string }[]>([
    {
      role: "assistant",
      content:
        "Hello! I am the RetailMind AI Support Assistant. I run locally on our catalog & order engine and can track orders (ORD-1001 to ORD-1150), search products, answer return/shipping/UPI/EMI policies, or help you submit a support ticket.",
    },
  ]);
  const [input, setInput] = useState("");
  const [tickets, setTickets] = useState<SupportTicket[]>([]);
  const [ticketForm, setTicketForm] = useState({
    customerName: "",
    customerEmail: "",
    orderId: "",
    issueCategory: "Order Tracking",
    priority: "Medium",
    subject: "",
    description: "",
  });
  const [ticketFeedback, setTicketFeedback] = useState<{ ok: boolean; msg: string } | null>(null);

  useEffect(() => {
    fetch("/api/tickets")
      .then((r) => r.json())
      .then((d) => setTickets(d.tickets || []));
  }, []);

  async function sendQuery(queryText: string) {
    const clean = queryText.trim();
    if (!clean) return;
    setMessages((prev) => [...prev, { role: "user", content: clean }]);
    setInput("");
    const res = await fetch("/api/support", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: clean }),
    });
    const data = await res.json();
    setMessages((prev) => [...prev, { role: "assistant", content: data.reply || "Unable to process request." }]);
  }

  async function handleTicketSubmit(e: React.FormEvent) {
    e.preventDefault();
    setTicketFeedback(null);
    const res = await fetch("/api/tickets", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(ticketForm),
    });
    const data = await res.json();
    if (!res.ok) {
      setTicketFeedback({ ok: false, msg: data.error || "Please complete required fields." });
      return;
    }
    setTickets(data.tickets || []);
    setTicketFeedback({ ok: true, msg: `Ticket ${data.ticket.ticket_id} created successfully!` });
    setTicketForm({
      customerName: "",
      customerEmail: "",
      orderId: "",
      issueCategory: "Order Tracking",
      priority: "Medium",
      subject: "",
      description: "",
    });
  }

  return (
    <div>
      <PageHeader
        badge="Conversational Support"
        title="AI Customer Support Assistant"
        subtitle="Local Intent NLU Engine with Live Order Tracking, Catalog Search & Ticket Escalation"
      />

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        <div className="lg:col-span-7 rounded-xl border border-slate-200 bg-white p-4 shadow-sm flex flex-col">
          <div className="mb-3 text-xs font-bold uppercase tracking-wider text-slate-500">Quick Test Prompts</div>
          <div className="grid grid-cols-2 gap-2 mb-3">
            {[
              { label: "📦 Track ORD-1002", q: "Where is my order ORD-1002?" },
              { label: "🎧 Find Headphones", q: "Do you have wireless headphones in stock?" },
              { label: "🔄 30-Day Return Policy", q: "What is your return and refund policy?" },
              { label: "💳 Payment & UPI/EMI", q: "What payment methods and UPI options do you support?" },
            ].map((chip) => (
              <button
                key={chip.label}
                onClick={() => sendQuery(chip.q)}
                className="rounded-lg border border-slate-200 bg-slate-50 px-3 py-1.5 text-left text-xs font-semibold text-slate-700 hover:bg-blue-50 hover:border-blue-300"
              >
                {chip.label}
              </button>
            ))}
          </div>

          <div className="flex-1 min-h-[320px] max-h-[380px] overflow-y-auto space-y-3 rounded-lg border border-slate-100 bg-slate-50 p-3">
            {messages.map((m, idx) => (
              <div key={idx} className={`flex ${m.role === "user" ? "justify-end" : "justify-start"}`}>
                <div
                  className={`max-w-[85%] rounded-xl px-3.5 py-2.5 text-xs whitespace-pre-line leading-relaxed ${
                    m.role === "user"
                      ? "bg-blue-600 text-white"
                      : "bg-white border border-slate-200 text-slate-800 shadow-sm"
                  }`}
                >
                  <div className="mb-1 flex items-center gap-1 font-bold opacity-80">
                    {m.role === "user" ? "You" : <><Bot className="h-3.5 w-3.5" /> RetailMind Assistant</>}
                  </div>
                  {m.content}
                </div>
              </div>
            ))}
          </div>

          <form
            onSubmit={(e) => {
              e.preventDefault();
              sendQuery(input);
            }}
            className="mt-3 flex gap-2"
          >
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask about an order (ORD-1005), product, shipping, or returns..."
              className="flex-1 rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
            <button
              type="submit"
              className="inline-flex items-center gap-1.5 rounded-lg bg-blue-600 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-700"
            >
              <Send className="h-4 w-4" /> Send
            </button>
          </form>
          <p className="mt-2 text-[11px] text-slate-500">
            Transparency Note: Powered by deterministic NLU intent rules + live catalog/order lookup. No external paid LLM API is simulated.
          </p>
        </div>

        <div className="lg:col-span-5 space-y-4">
          <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
            <h3 className="text-sm font-bold text-slate-900 mb-3 flex items-center gap-1.5">
              <MessageSquare className="h-4 w-4 text-blue-600" /> Create Support Ticket
            </h3>
            <form onSubmit={handleTicketSubmit} className="space-y-2.5 text-xs">
              <input
                type="text"
                placeholder="Customer Name *"
                value={ticketForm.customerName}
                onChange={(e) => setTicketForm({ ...ticketForm, customerName: e.target.value })}
                className="w-full rounded-lg border border-slate-300 px-3 py-2"
              />
              <input
                type="email"
                placeholder="Email Address *"
                value={ticketForm.customerEmail}
                onChange={(e) => setTicketForm({ ...ticketForm, customerEmail: e.target.value })}
                className="w-full rounded-lg border border-slate-300 px-3 py-2"
              />
              <div className="grid grid-cols-2 gap-2">
                <input
                  type="text"
                  placeholder="Order ID (e.g. ORD-1002)"
                  value={ticketForm.orderId}
                  onChange={(e) => setTicketForm({ ...ticketForm, orderId: e.target.value })}
                  className="rounded-lg border border-slate-300 px-3 py-2"
                />
                <select
                  value={ticketForm.priority}
                  onChange={(e) => setTicketForm({ ...ticketForm, priority: e.target.value })}
                  className="rounded-lg border border-slate-300 px-3 py-2"
                >
                  <option>Low</option>
                  <option>Medium</option>
                  <option>High</option>
                </select>
              </div>
              <select
                value={ticketForm.issueCategory}
                onChange={(e) => setTicketForm({ ...ticketForm, issueCategory: e.target.value })}
                className="w-full rounded-lg border border-slate-300 px-3 py-2"
              >
                <option>Order Tracking</option>
                <option>Delivery Delay</option>
                <option>Return & Refund</option>
                <option>Payment & Billing</option>
                <option>Product Inquiry</option>
              </select>
              <input
                type="text"
                placeholder="Subject *"
                value={ticketForm.subject}
                onChange={(e) => setTicketForm({ ...ticketForm, subject: e.target.value })}
                className="w-full rounded-lg border border-slate-300 px-3 py-2"
              />
              <textarea
                placeholder="Describe how we can help *"
                rows={2}
                value={ticketForm.description}
                onChange={(e) => setTicketForm({ ...ticketForm, description: e.target.value })}
                className="w-full rounded-lg border border-slate-300 px-3 py-2"
              />
              <button type="submit" className="w-full rounded-lg bg-blue-600 py-2 font-semibold text-white hover:bg-blue-700">
                Submit Support Ticket
              </button>
              {ticketFeedback && (
                <div className={`rounded-lg p-2 font-medium ${ticketFeedback.ok ? "bg-emerald-50 text-emerald-800" : "bg-red-50 text-red-800"}`}>
                  {ticketFeedback.msg}
                </div>
              )}
            </form>
          </div>

          <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
            <h3 className="text-sm font-bold text-slate-900 mb-2">Recent Support Queue</h3>
            <div className="space-y-2 max-h-[190px] overflow-y-auto text-xs">
              {tickets.map((t) => (
                <div key={t.ticket_id} className="rounded-lg border border-slate-100 bg-slate-50 p-2.5 flex justify-between items-center">
                  <div>
                    <div className="font-bold text-slate-900">{t.ticket_id} • {t.issue_category}</div>
                    <div className="text-slate-600 truncate max-w-[200px]">{t.subject}</div>
                  </div>
                  <span className="rounded-full bg-blue-100 px-2 py-0.5 font-semibold text-blue-800">{t.status}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

// ---------------------------------------------------------------------------
// 4. ADAPTIVE DYNAMIC PRICING ENGINE
// ---------------------------------------------------------------------------
export function PricingModule({ overview }: { overview: OverviewPayload }) {
  const [subTab, setSubTab] = useState<"single" | "portfolio">("single");
  const [selectedPid, setSelectedPid] = useState(overview.products[0]?.product_id || "PRD-101");
  const selectedProd = overview.products.find((p) => p.product_id === selectedPid) || overview.products[0];

  const [demandSignal, setDemandSignal] = useState(0.75);
  const [stockUnits, setStockUnits] = useState(selectedProd?.stock ?? 34);
  const [compPrice, setCompPrice] = useState(selectedProd?.competitor_price ?? 6150);
  const [isEssential, setIsEssential] = useState(Boolean(selectedProd?.is_essential));
  const [maxSurge, setMaxSurge] = useState(0.25);
  const [maxDisc, setMaxDisc] = useState(0.2);

  const [calc, setCalc] = useState<PricingCalculation | null>(null);
  const [curve, setCurve] = useState<{ demandIndex: number; suggestedPrice: number }[]>([]);
  const [portfolioDemand, setPortfolioDemand] = useState(0.7);
  const [portfolioRows, setPortfolioRows] = useState<
    { product_id: string; name: string; category: string; stock: number; essential: boolean; base_price: number; suggested_price: number; price_diff_pct: number; bounded_flag: boolean }[]
  >([]);

  useEffect(() => {
    if (!selectedProd) return;
    fetch("/api/pricing", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        basePrice: selectedProd.base_price,
        demandSignal,
        stockUnits,
        competitorPrice: compPrice,
        productRating: selectedProd.rating,
        unitsSold30d: selectedProd.units_sold_30d,
        costPrice: selectedProd.cost_price,
        isEssential,
        maxSurgePct: maxSurge,
        maxDiscountPct: maxDisc,
      }),
    })
      .then((r) => r.json())
      .then((d) => {
        setCalc(d.calculation || null);
        setCurve(d.curve || []);
      });
  }, [selectedProd, demandSignal, stockUnits, compPrice, isEssential, maxSurge, maxDisc]);

  useEffect(() => {
    if (subTab !== "portfolio") return;
    fetch("/api/pricing", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ mode: "portfolio", demandSignal: portfolioDemand }),
    })
      .then((r) => r.json())
      .then((d) => setPortfolioRows(d.portfolio || []));
  }, [subTab, portfolioDemand]);

  return (
    <div>
      <PageHeader
        badge="Ethical Pricing Simulation"
        title="Adaptive Dynamic Pricing Engine"
        subtitle="Multi-Signal Market Elasticity with Surge Caps, Floor Bounds, and Essential Goods Protection"
      />

      <div className="mb-5 flex gap-2">
        <button
          onClick={() => setSubTab("single")}
          className={`rounded-lg px-4 py-2 text-sm font-semibold ${
            subTab === "single" ? "bg-blue-600 text-white" : "bg-white border border-slate-200 text-slate-700"
          }`}
        >
          🎛️ Single-SKU Price Simulator
        </button>
        <button
          onClick={() => setSubTab("portfolio")}
          className={`rounded-lg px-4 py-2 text-sm font-semibold ${
            subTab === "portfolio" ? "bg-blue-600 text-white" : "bg-white border border-slate-200 text-slate-700"
          }`}
        >
          📊 Portfolio Pricing Audit
        </button>
      </div>

      {subTab === "single" ? (
        <>
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 mb-6">
            <div className="lg:col-span-6 rounded-xl border border-slate-200 bg-white p-4 shadow-sm space-y-4">
              <div>
                <label className="block text-xs font-semibold text-slate-600 mb-1">Select Catalog Product</label>
                <select
                  value={selectedPid}
                  onChange={(e) => {
                    const pid = e.target.value;
                    setSelectedPid(pid);
                    const p = overview.products.find((x) => x.product_id === pid);
                    if (p) {
                      setStockUnits(p.stock);
                      setCompPrice(p.competitor_price || p.base_price);
                      setIsEssential(Boolean(p.is_essential));
                    }
                  }}
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                >
                  {overview.products.map((p) => (
                    <option key={p.product_id} value={p.product_id}>
                      {p.product_id} — {p.name} (Base ₹{p.base_price.toLocaleString("en-IN")}, Stock {p.stock})
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-600">
                  Real-Time Demand Index: <span className="text-slate-900 font-bold">{demandSignal.toFixed(2)}</span> (0.50 = Neutral)
                </label>
                <input type="range" min={0} max={1} step={0.05} value={demandSignal} onChange={(e) => setDemandSignal(Number(e.target.value))} className="w-full mt-1" />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-600 mb-1">Available Inventory</label>
                  <input type="number" min={0} max={250} value={stockUnits} onChange={(e) => setStockUnits(Number(e.target.value))} className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-600 mb-1">Competitor Benchmark (₹)</label>
                  <input type="number" min={100} max={200000} step={50} value={compPrice} onChange={(e) => setCompPrice(Number(e.target.value))} className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
                </div>
              </div>

              <div className="rounded-xl bg-slate-50 border border-slate-200 p-3 space-y-2.5 text-xs">
                <div className="font-bold text-slate-800 flex items-center gap-1.5">
                  <ShieldCheck className="h-4 w-4 text-emerald-600" /> Ethical Safeguards & Policy Controls
                </div>
                <label className="flex items-center gap-2 font-medium text-slate-700 cursor-pointer">
                  <input type="checkbox" checked={isEssential} onChange={(e) => setIsEssential(e.target.checked)} />
                  Essential Product Protection (Exempt from surge pricing)
                </label>
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <span className="font-semibold text-slate-600">Max Surge Cap: +{(maxSurge * 100).toFixed(0)}%</span>
                    <input type="range" min={0.05} max={0.5} step={0.05} value={maxSurge} onChange={(e) => setMaxSurge(Number(e.target.value))} className="w-full" />
                  </div>
                  <div>
                    <span className="font-semibold text-slate-600">Max Floor Markdown: -{(maxDisc * 100).toFixed(0)}%</span>
                    <input type="range" min={0.05} max={0.4} step={0.05} value={maxDisc} onChange={(e) => setMaxDisc(Number(e.target.value))} className="w-full" />
                  </div>
                </div>
              </div>
            </div>

            <div className="lg:col-span-6 space-y-4">
              {calc && (
                <>
                  <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
                    <div className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                      Suggested Adaptive Price ({selectedProd.name})
                    </div>
                    <div className="mt-1 flex items-baseline gap-3">
                      <span className="text-3xl font-extrabold text-slate-900">₹{calc.suggested_price.toLocaleString("en-IN")}</span>
                      <span className={`text-sm font-bold ${calc.price_diff <= 0 ? "text-emerald-700" : "text-red-700"}`}>
                        {calc.price_diff >= 0 ? "+" : ""}₹{calc.price_diff.toLocaleString("en-IN")} ({calc.price_diff_pct >= 0 ? "+" : ""}{calc.price_diff_pct.toFixed(1)}% vs Base ₹{calc.base_price.toLocaleString("en-IN")})
                      </span>
                    </div>
                    <div className="mt-1 text-xs text-slate-500">
                      Category: {selectedProd.category} • 30d Sales: {selectedProd.units_sold_30d} units • Rating: ⭐ {selectedProd.rating}
                    </div>
                  </div>

                  {calc.bounded_flag ? (
                    <div className="rounded-xl border-l-4 border-red-600 bg-red-50 p-3 text-xs font-semibold text-red-900 flex items-start gap-2">
                      <AlertTriangle className="h-4 w-4 shrink-0 mt-0.5" />
                      <span><b>Ethical Safeguard Triggered:</b> {calc.bounded_reason}</span>
                    </div>
                  ) : (
                    <div className="rounded-xl border-l-4 border-emerald-600 bg-emerald-50 p-3 text-xs font-semibold text-emerald-900 flex items-center gap-2">
                      <CheckCircle2 className="h-4 w-4 shrink-0" />
                      <span>Policy Check Passed: Within surge/floor limits & zero demographic discrimination.</span>
                    </div>
                  )}

                  <div className="text-xs text-slate-700 bg-white rounded-xl border border-slate-200 p-3">
                    <b>Transparent Rationale:</b> {calc.explanation}
                  </div>

                  <HorizontalBarList
                    title="Price Signal Impact Breakdown (₹)"
                    valueFormatter={(v) => `${v >= 0 ? "+" : ""}₹${v.toFixed(2)}`}
                    items={[
                      { label: "Demand Elasticity", value: calc.demand_impact_inr, color: calc.demand_impact_inr >= 0 ? "#dc2626" : "#16a34a" },
                      { label: "Inventory Scarcity", value: calc.scarcity_impact_inr, color: calc.scarcity_impact_inr >= 0 ? "#dc2626" : "#16a34a" },
                      { label: "Competitor Gap", value: calc.comp_impact_inr, color: calc.comp_impact_inr >= 0 ? "#2563eb" : "#16a34a" },
                      { label: "Rating & Velocity", value: calc.rating_impact_inr, color: "#6366f1" },
                    ]}
                  />
                </>
              )}
            </div>
          </div>

          {curve.length > 0 && selectedProd && (
            <AreaLineChart
              title={`📊 Demand Elasticity Curve — ${selectedProd.name}`}
              data={curve.map((c) => ({ label: c.demandIndex.toFixed(2), value: c.suggestedPrice }))}
              refLines={[
                { value: selectedProd.base_price, label: "Base", color: "#64748b" },
                { value: selectedProd.base_price * (1 + maxSurge), label: "Surge Cap", color: "#dc2626" },
                { value: selectedProd.base_price * (1 - maxDisc), label: "Floor Cap", color: "#16a34a" },
              ]}
            />
          )}
        </>
      ) : (
        <div className="space-y-4">
          <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm max-w-md">
            <label className="block text-xs font-semibold text-slate-600 mb-1">
              Simulated Market Demand Scenario: <b>{portfolioDemand.toFixed(2)}</b>
            </label>
            <input type="range" min={0} max={1} step={0.05} value={portfolioDemand} onChange={(e) => setPortfolioDemand(Number(e.target.value))} className="w-full" />
          </div>
          <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-200 text-slate-500">
                  <th className="py-2 pr-3">ID</th>
                  <th className="py-2 pr-3">Product</th>
                  <th className="py-2 pr-3">Category</th>
                  <th className="py-2 pr-3">Stock</th>
                  <th className="py-2 pr-3">Protection</th>
                  <th className="py-2 pr-3">Original (₹)</th>
                  <th className="py-2 pr-3">Suggested (₹)</th>
                  <th className="py-2">Change</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {portfolioRows.map((r) => (
                  <tr key={r.product_id}>
                    <td className="py-2 pr-3 font-mono font-semibold">{r.product_id}</td>
                    <td className="py-2 pr-3 font-medium text-slate-900">{r.name}</td>
                    <td className="py-2 pr-3 text-slate-600">{r.category}</td>
                    <td className="py-2 pr-3">{r.stock}</td>
                    <td className="py-2 pr-3">
                      <span className={`rounded-full px-2 py-0.5 font-semibold ${r.essential ? "bg-emerald-100 text-emerald-800" : "bg-slate-100 text-slate-700"}`}>
                        {r.essential ? "Essential Protected" : "Standard"}
                      </span>
                    </td>
                    <td className="py-2 pr-3">₹{r.base_price.toLocaleString("en-IN")}</td>
                    <td className="py-2 pr-3 font-bold">₹{r.suggested_price.toLocaleString("en-IN")}</td>
                    <td className={`py-2 font-bold ${r.price_diff_pct > 0 ? "text-red-700" : "text-emerald-700"}`}>
                      {r.price_diff_pct >= 0 ? "+" : ""}{r.price_diff_pct.toFixed(1)}%
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
