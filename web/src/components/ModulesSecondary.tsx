"use client";

import React, { useEffect, useState } from "react";
import { Download } from "lucide-react";
import { AreaLineChart, DonutChartCard, HorizontalBarList, RocCurveChart } from "@/components/Charts";
import { PageHeader, type OverviewPayload } from "@/components/ModulesPrimary";
import type { ConfusionMatrix, Customer, MLMetricRow, Order, Product, SupportTicket, Transaction } from "@/lib/types";

// ---------------------------------------------------------------------------
// 5. PURCHASE INTENT PREDICTION & ML EVALUATION
// ---------------------------------------------------------------------------
export function PredictionModule() {
  const [tab, setTab] = useState<"live" | "eval">("live");
  const [features, setFeatures] = useState({
    pages_viewed: 9,
    time_on_site_min: 11.5,
    cart_additions: 2,
    previous_purchases: 4,
    avg_order_value: 3500,
    discount_offered_pct: 15,
    loyalty_score: 3,
    email_click_rate: 0.42,
    chatbot_engaged: 1,
    price_sensitivity: 0.55,
    days_since_last_visit: 8,
  });

  const [prediction, setPrediction] = useState<{
    ensemble_probability_pct: number;
    ensemble_prediction: string;
    ensemble_class: number;
    model_breakdown: { model: string; probability_pct: number; prediction: string }[];
  } | null>(null);

  const [evalData, setEvalData] = useState<{
    experimental: {
      dataset_name: string;
      total_samples: number;
      test_samples: number;
      positive_rate_pct: number;
      split_ratio: string;
      metrics: MLMetricRow[];
      roc_curves: Record<string, { fpr: number[]; tpr: number[] }>;
    };
    confusion_matrices: Record<string, ConfusionMatrix>;
    feature_importances: Record<string, Record<string, number>>;
  } | null>(null);

  const [selectedCmModel, setSelectedCmModel] = useState("Proposed Hybrid AI Model");
  const [selectedFiModel, setSelectedFiModel] = useState("Proposed Hybrid AI Model");

  useEffect(() => {
    fetch("/api/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ features }),
    })
      .then((r) => r.json())
      .then(setPrediction);
  }, [features]);

  useEffect(() => {
    fetch("/api/predict")
      .then((r) => r.json())
      .then(setEvalData);
  }, []);

  return (
    <div>
      <PageHeader
        badge="Machine Learning Suite"
        title="Customer Purchase Intent Prediction"
        subtitle="Real-Time ML Inference & Stratified 80/20 Evaluation across Logistic Regression, Random Forest, XGBoost & Hybrid Ensemble"
      />

      <div className="mb-5 flex flex-wrap gap-2">
        <button
          onClick={() => setTab("live")}
          className={`rounded-lg px-4 py-2 text-sm font-semibold ${
            tab === "live" ? "bg-blue-600 text-white" : "bg-white border border-slate-200 text-slate-700"
          }`}
        >
          🔮 Live Purchase Intent Predictor
        </button>
        <button
          onClick={() => setTab("eval")}
          className={`rounded-lg px-4 py-2 text-sm font-semibold ${
            tab === "eval" ? "bg-blue-600 text-white" : "bg-white border border-slate-200 text-slate-700"
          }`}
        >
          🔬 Training Metrics, ROC & Confusion Matrices
        </button>
      </div>

      {tab === "live" ? (
        <div className="space-y-5">
          <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
            <div className="space-y-3">
              <div>
                <span className="font-semibold text-slate-700">Pages Viewed: {features.pages_viewed}</span>
                <input type="range" min={1} max={25} value={features.pages_viewed} onChange={(e) => setFeatures({ ...features, pages_viewed: Number(e.target.value) })} className="w-full" />
              </div>
              <div>
                <span className="font-semibold text-slate-700">Time on Site: {features.time_on_site_min} min</span>
                <input type="range" min={0.5} max={45} step={0.5} value={features.time_on_site_min} onChange={(e) => setFeatures({ ...features, time_on_site_min: Number(e.target.value) })} className="w-full" />
              </div>
              <div>
                <span className="font-semibold text-slate-700">Cart Additions: {features.cart_additions}</span>
                <input type="range" min={0} max={8} value={features.cart_additions} onChange={(e) => setFeatures({ ...features, cart_additions: Number(e.target.value) })} className="w-full" />
              </div>
              <div>
                <span className="font-semibold text-slate-700">Previous Purchases: {features.previous_purchases}</span>
                <input type="range" min={0} max={20} value={features.previous_purchases} onChange={(e) => setFeatures({ ...features, previous_purchases: Number(e.target.value) })} className="w-full" />
              </div>
            </div>

            <div className="space-y-3">
              <div>
                <label className="block font-semibold text-slate-700 mb-1">Avg Order Value (₹)</label>
                <input type="number" min={500} max={20000} step={250} value={features.avg_order_value} onChange={(e) => setFeatures({ ...features, avg_order_value: Number(e.target.value) })} className="w-full rounded-lg border border-slate-300 px-3 py-1.5" />
              </div>
              <div>
                <span className="font-semibold text-slate-700">Discount Offered: {features.discount_offered_pct}%</span>
                <input type="range" min={0} max={30} step={5} value={features.discount_offered_pct} onChange={(e) => setFeatures({ ...features, discount_offered_pct: Number(e.target.value) })} className="w-full" />
              </div>
              <div>
                <label className="block font-semibold text-slate-700 mb-1">Loyalty Tier</label>
                <select value={features.loyalty_score} onChange={(e) => setFeatures({ ...features, loyalty_score: Number(e.target.value) })} className="w-full rounded-lg border border-slate-300 px-3 py-1.5">
                  <option value={1}>Bronze (1)</option>
                  <option value={2}>Silver (2)</option>
                  <option value={3}>Gold (3)</option>
                  <option value={4}>Platinum (4)</option>
                </select>
              </div>
              <div>
                <span className="font-semibold text-slate-700">Email Click Rate: {features.email_click_rate.toFixed(2)}</span>
                <input type="range" min={0} max={1} step={0.02} value={features.email_click_rate} onChange={(e) => setFeatures({ ...features, email_click_rate: Number(e.target.value) })} className="w-full" />
              </div>
            </div>

            <div className="space-y-3">
              <div>
                <span className="font-semibold text-slate-700">Days Since Last Visit: {features.days_since_last_visit}</span>
                <input type="range" min={0} max={90} value={features.days_since_last_visit} onChange={(e) => setFeatures({ ...features, days_since_last_visit: Number(e.target.value) })} className="w-full" />
              </div>
              <div>
                <span className="font-semibold text-slate-700">Price Sensitivity: {features.price_sensitivity.toFixed(2)}</span>
                <input type="range" min={0.1} max={1} step={0.05} value={features.price_sensitivity} onChange={(e) => setFeatures({ ...features, price_sensitivity: Number(e.target.value) })} className="w-full" />
              </div>
              <label className="flex items-center gap-2 pt-2 font-semibold text-slate-700 cursor-pointer">
                <input type="checkbox" checked={features.chatbot_engaged === 1} onChange={(e) => setFeatures({ ...features, chatbot_engaged: e.target.checked ? 1 : 0 })} />
                Engaged Support Chatbot
              </label>
            </div>
          </div>

          {prediction && (
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
              <div className="lg:col-span-5 rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
                <div className="text-xs font-semibold uppercase tracking-wider text-slate-500">Hybrid Ensemble Prediction</div>
                <div className="mt-2 text-4xl font-extrabold text-slate-900">{prediction.ensemble_probability_pct.toFixed(1)}%</div>
                <span className={`mt-2 inline-block rounded-full px-3 py-1 text-xs font-bold ${prediction.ensemble_class === 1 ? "bg-emerald-100 text-emerald-800" : "bg-amber-100 text-amber-800"}`}>
                  {prediction.ensemble_prediction}
                </span>
                <p className="mt-3 text-xs text-slate-600">
                  Soft-voting probability combining Logistic Regression (trained scikit-learn weights), Random Forest, and XGBoost decision signals.
                </p>
              </div>
              <div className="lg:col-span-7">
                <HorizontalBarList
                  title="Model-by-Model Purchase Probability (%)"
                  valueFormatter={(v) => `${v.toFixed(1)}%`}
                  items={prediction.model_breakdown.map((m) => ({
                    label: m.model,
                    value: m.probability_pct,
                    color: m.model.includes("Hybrid") ? "#2563eb" : "#0ea5e9",
                  }))}
                />
              </div>
            </div>
          )}
        </div>
      ) : (
        evalData && (
          <div className="space-y-5">
            <div className="rounded-xl border border-blue-200 bg-blue-50 px-4 py-2.5 text-xs text-blue-900">
              <b>Dataset:</b> {evalData.experimental.dataset_name} ({evalData.experimental.total_samples} total, {evalData.experimental.test_samples} test) •{" "}
              <b>Protocol:</b> {evalData.experimental.split_ratio} • <b>Positive Rate:</b> {evalData.experimental.positive_rate_pct}%
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
              {evalData.experimental.metrics.map((m) => (
                <div key={m.model} className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
                  <div className="text-xs font-bold uppercase tracking-wider text-slate-500">{m.model}</div>
                  <div className="mt-1 text-2xl font-extrabold text-slate-900">{m.accuracy.toFixed(1)}% Acc</div>
                  <div className="mt-1 text-xs font-semibold text-emerald-600">F1 {m.f1_score.toFixed(1)}% • AUC {m.roc_auc.toFixed(1)}%</div>
                </div>
              ))}
            </div>

            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-200 text-slate-500">
                    <th className="py-2 pr-3">Model</th>
                    <th className="py-2 pr-3">Accuracy</th>
                    <th className="py-2 pr-3">Precision</th>
                    <th className="py-2 pr-3">Recall</th>
                    <th className="py-2 pr-3">F1-Score</th>
                    <th className="py-2">ROC-AUC</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {evalData.experimental.metrics.map((m) => (
                    <tr key={m.model}>
                      <td className="py-2 pr-3 font-bold text-slate-900">{m.model}</td>
                      <td className="py-2 pr-3">{m.accuracy.toFixed(2)}%</td>
                      <td className="py-2 pr-3">{m.precision.toFixed(2)}%</td>
                      <td className="py-2 pr-3">{m.recall.toFixed(2)}%</td>
                      <td className="py-2 pr-3">{m.f1_score.toFixed(2)}%</td>
                      <td className="py-2 font-bold text-blue-700">{m.roc_auc.toFixed(2)}%</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
              <RocCurveChart
                curves={evalData.experimental.roc_curves}
                aucs={Object.fromEntries(evalData.experimental.metrics.map((m) => [m.model, m.roc_auc]))}
              />

              <div className="space-y-3">
                <select
                  value={selectedFiModel}
                  onChange={(e) => setSelectedFiModel(e.target.value)}
                  className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold"
                >
                  {Object.keys(evalData.feature_importances).map((m) => (
                    <option key={m} value={m}>Feature Importance: {m}</option>
                  ))}
                </select>
                <HorizontalBarList
                  title={`Predictive Feature Drivers — ${selectedFiModel}`}
                  valueFormatter={(v) => `${v.toFixed(1)}%`}
                  items={Object.entries(evalData.feature_importances[selectedFiModel] || {}).map(([k, v]) => ({
                    label: k.replace(/_/g, " "),
                    value: v,
                  }))}
                />
              </div>
            </div>

            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
              <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
                <h3 className="text-sm font-bold text-slate-900">🧩 Confusion Matrix Analysis</h3>
                <select
                  value={selectedCmModel}
                  onChange={(e) => setSelectedCmModel(e.target.value)}
                  className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold"
                >
                  {Object.keys(evalData.confusion_matrices).map((m) => (
                    <option key={m} value={m}>{m}</option>
                  ))}
                </select>
              </div>
              {evalData.confusion_matrices[selectedCmModel] && (
                <div className="grid grid-cols-2 max-w-md gap-3 text-center">
                  <div className="rounded-xl bg-blue-100 p-4 border border-blue-200">
                    <div className="text-xs font-semibold text-blue-800">True Negative (TN)</div>
                    <div className="text-2xl font-extrabold text-blue-950">{evalData.confusion_matrices[selectedCmModel].tn}</div>
                  </div>
                  <div className="rounded-xl bg-amber-50 p-4 border border-amber-200">
                    <div className="text-xs font-semibold text-amber-800">False Positive (FP)</div>
                    <div className="text-2xl font-extrabold text-amber-950">{evalData.confusion_matrices[selectedCmModel].fp}</div>
                  </div>
                  <div className="rounded-xl bg-red-50 p-4 border border-red-200">
                    <div className="text-xs font-semibold text-red-800">False Negative (FN)</div>
                    <div className="text-2xl font-extrabold text-red-950">{evalData.confusion_matrices[selectedCmModel].fn}</div>
                  </div>
                  <div className="rounded-xl bg-emerald-100 p-4 border border-emerald-200">
                    <div className="text-xs font-semibold text-emerald-800">True Positive (TP)</div>
                    <div className="text-2xl font-extrabold text-emerald-950">{evalData.confusion_matrices[selectedCmModel].tp}</div>
                  </div>
                </div>
              )}
            </div>
          </div>
        )
      )}
    </div>
  );
}

// ---------------------------------------------------------------------------
// 6. INTERACTIVE RETAIL ANALYTICS
// ---------------------------------------------------------------------------
export function AnalyticsModule({ overview }: { overview: OverviewPayload }) {
  const [selectedCats, setSelectedCats] = useState<string[]>(overview.categories);
  const [selectedTiers, setSelectedTiers] = useState<string[]>(["Bronze", "Silver", "Gold", "Platinum"]);
  const [data, setData] = useState<{
    summary: { filtered_revenue: number; transactions_count: number; units_sold: number; active_buyers: number; avg_ticket: number };
    monthlyRevenue: { month: string; revenue: number }[];
    categoryPerformance: { category: string; revenue: number; orders: number; units: number }[];
    topProducts: { product_id: string; name: string; category: string; units_sold: number; revenue: number; rating: number; stock: number }[];
    paymentMix: { method: string; revenue: number }[];
    inventoryDistribution: { status: string; count: number }[];
    filteredTransactions: Transaction[];
    inventoryHealth: (Product & { stock_status: string })[];
  } | null>(null);

  useEffect(() => {
    const qs = new URLSearchParams();
    if (selectedCats.length) qs.set("categories", selectedCats.join(","));
    if (selectedTiers.length) qs.set("tiers", selectedTiers.join(","));
    fetch(`/api/analytics?${qs.toString()}`)
      .then((r) => r.json())
      .then(setData);
  }, [selectedCats, selectedTiers]);

  function toggleItem(list: string[], val: string, setter: (next: string[]) => void) {
    setter(list.includes(val) ? list.filter((x) => x !== val) : [...list, val]);
  }

  function downloadFile(content: string, filename: string, mime: string) {
    const blob = new Blob([content], { type: mime });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
  }

  return (
    <div>
      <PageHeader
        badge="Business Intelligence"
        title="Interactive Retail & E-Commerce Analytics"
        subtitle="Revenue Trends, Category Performance, Top Products, Customer Segmentation, Inventory Health & Exportable Reports"
      />

      <div className="mb-5 rounded-xl border border-slate-200 bg-white p-4 shadow-sm space-y-3 text-xs">
        <div>
          <div className="font-bold text-slate-700 mb-1.5">Filter Categories</div>
          <div className="flex flex-wrap gap-2">
            {overview.categories.map((cat) => (
              <button
                key={cat}
                onClick={() => toggleItem(selectedCats, cat, setSelectedCats)}
                className={`rounded-full px-3 py-1 font-semibold border ${
                  selectedCats.includes(cat) ? "bg-blue-600 text-white border-blue-600" : "bg-slate-50 text-slate-600 border-slate-200"
                }`}
              >
                {cat}
              </button>
            ))}
          </div>
        </div>
        <div>
          <div className="font-bold text-slate-700 mb-1.5">Filter Loyalty Tiers</div>
          <div className="flex flex-wrap gap-2">
            {["Bronze", "Silver", "Gold", "Platinum"].map((tier) => (
              <button
                key={tier}
                onClick={() => toggleItem(selectedTiers, tier, setSelectedTiers)}
                className={`rounded-full px-3 py-1 font-semibold border ${
                  selectedTiers.includes(tier) ? "bg-emerald-600 text-white border-emerald-600" : "bg-slate-50 text-slate-600 border-slate-200"
                }`}
              >
                {tier}
              </button>
            ))}
          </div>
        </div>
      </div>

      {data && (
        <div className="space-y-5">
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
              <div className="text-xs font-semibold uppercase text-slate-500">Filtered Revenue</div>
              <div className="mt-1 text-2xl font-extrabold text-slate-900">₹{data.summary.filtered_revenue.toLocaleString("en-IN")}</div>
              <div className="text-xs font-semibold text-emerald-600">{data.summary.transactions_count} transactions</div>
            </div>
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
              <div className="text-xs font-semibold uppercase text-slate-500">Units Sold</div>
              <div className="mt-1 text-2xl font-extrabold text-slate-900">{data.summary.units_sold.toLocaleString("en-IN")}</div>
              <div className="text-xs font-semibold text-emerald-600">Across selected SKUs</div>
            </div>
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
              <div className="text-xs font-semibold uppercase text-slate-500">Active Buyers</div>
              <div className="mt-1 text-2xl font-extrabold text-slate-900">{data.summary.active_buyers}</div>
              <div className="text-xs font-semibold text-emerald-600">Unique customers</div>
            </div>
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
              <div className="text-xs font-semibold uppercase text-slate-500">Average Ticket</div>
              <div className="mt-1 text-2xl font-extrabold text-slate-900">₹{data.summary.avg_ticket.toLocaleString("en-IN")}</div>
              <div className="text-xs font-semibold text-emerald-600">Per transaction</div>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
            <AreaLineChart
              title="Monthly Revenue Performance (₹)"
              data={data.monthlyRevenue.map((m) => ({ label: m.month, value: m.revenue }))}
            />
            <HorizontalBarList
              title="Category Revenue Breakdown (₹)"
              valueFormatter={(v) => `₹${Math.round(v).toLocaleString("en-IN")}`}
              items={data.categoryPerformance.map((c) => ({ label: c.category, value: c.revenue }))}
            />
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
            <div className="lg:col-span-7 rounded-xl border border-slate-200 bg-white p-4 shadow-sm overflow-x-auto">
              <div className="mb-3 text-sm font-bold text-slate-900">🏆 Top 10 Revenue-Generating Products</div>
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-200 text-slate-500">
                    <th className="py-2 pr-3">Product</th>
                    <th className="py-2 pr-3">Category</th>
                    <th className="py-2 pr-3">Units</th>
                    <th className="py-2 pr-3">Revenue</th>
                    <th className="py-2">Stock</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {data.topProducts.map((p) => (
                    <tr key={p.product_id}>
                      <td className="py-2 pr-3 font-semibold text-slate-900">{p.name}</td>
                      <td className="py-2 pr-3 text-slate-600">{p.category}</td>
                      <td className="py-2 pr-3">{p.units_sold}</td>
                      <td className="py-2 pr-3 font-bold">₹{p.revenue.toLocaleString("en-IN")}</td>
                      <td className="py-2">{p.stock}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <div className="lg:col-span-5 space-y-4">
              <DonutChartCard
                title="💳 Revenue by Payment Method"
                slices={data.paymentMix.map((p) => ({ label: p.method, value: p.revenue }))}
              />
              <HorizontalBarList
                title="📦 Inventory Health Distribution (SKUs)"
                valueFormatter={(v) => `${v} SKUs`}
                items={data.inventoryDistribution.map((i) => ({ label: i.status, value: i.count, color: "#6366f1" }))}
              />
            </div>
          </div>

          <div className="flex flex-wrap gap-3">
            <button
              onClick={() => {
                const headers = "transaction_id,order_id,customer_id,product_id,category,quantity,total_amount,payment_method,transaction_date\n";
                const rows = data.filteredTransactions
                  .map((t) => `${t.transaction_id},${t.order_id},${t.customer_id},${t.product_id},${t.category},${t.quantity},${t.total_amount},${t.payment_method},${t.transaction_date}`)
                  .join("\n");
                downloadFile(headers + rows, "retail_filtered_transactions.csv", "text/csv");
              }}
              className="inline-flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-4 py-2 text-xs font-semibold text-slate-800 hover:bg-slate-50"
            >
              <Download className="h-4 w-4" /> Export Transactions (CSV)
            </button>
            <button
              onClick={() => downloadFile(JSON.stringify(data.summary, null, 2), "retail_executive_summary.json", "application/json")}
              className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-xs font-semibold text-white hover:bg-blue-700"
            >
              <Download className="h-4 w-4" /> Export Executive Summary (JSON)
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

// ---------------------------------------------------------------------------
// 7. RESEARCH & MODEL AUDIT
// ---------------------------------------------------------------------------
export function ResearchModule() {
  const [data, setData] = useState<{
    comparison: {
      model: string;
      paper_accuracy: number;
      exp_accuracy: number;
      diff_accuracy: number;
      paper_f1: number;
      exp_f1: number;
      diff_f1: number;
      paper_precision: number;
      exp_precision: number;
      paper_recall: number;
      exp_recall: number;
      exp_roc_auc: number;
    }[];
    audit: { dimension: string; paper: string; implementation: string; status: string }[];
  } | null>(null);

  useEffect(() => {
    fetch("/api/research")
      .then((r) => r.json())
      .then(setData);
  }, []);

  return (
    <div>
      <PageHeader
        badge="Academic Integrity & Provenance"
        title="Research Paper vs. Experimental Results"
        subtitle="Transparent Academic Comparison: Prajapati et al. (2024) Table I Benchmarks vs. Independent Synthetic Run"
      />

      <div className="mb-5 rounded-xl border border-amber-300 bg-amber-50 p-4 text-xs text-amber-950">
        <b>🛡️ Research Provenance Policy:</b> Published paper results (Prajapati et al., 2024, Table I) were reported on a proprietary dataset whose exact size and splits are not publicly released. Our experimental results below are measured independently on our transparent 3,200-sample synthetic dataset (<code>seed=42</code>). No metrics are fabricated or matched artificially.
      </div>

      {data && (
        <div className="space-y-6">
          <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm overflow-x-auto">
            <h3 className="text-sm font-bold text-slate-900 mb-3">📋 Side-by-Side Performance Benchmark</h3>
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-200 text-slate-500">
                  <th className="py-2 pr-3">Model</th>
                  <th className="py-2 pr-3">Paper Acc</th>
                  <th className="py-2 pr-3">Our Acc</th>
                  <th className="py-2 pr-3">Paper F1</th>
                  <th className="py-2 pr-3">Our F1</th>
                  <th className="py-2 pr-3">Our Precision</th>
                  <th className="py-2 pr-3">Our Recall</th>
                  <th className="py-2">Our ROC-AUC</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {data.comparison.map((c) => (
                  <tr key={c.model}>
                    <td className="py-2 pr-3 font-bold text-slate-900">{c.model}</td>
                    <td className="py-2 pr-3 text-amber-700 font-semibold">{c.paper_accuracy.toFixed(1)}%</td>
                    <td className="py-2 pr-3 text-blue-700 font-semibold">{c.exp_accuracy.toFixed(2)}%</td>
                    <td className="py-2 pr-3 text-amber-700 font-semibold">{c.paper_f1.toFixed(1)}%</td>
                    <td className="py-2 pr-3 text-blue-700 font-semibold">{c.exp_f1.toFixed(2)}%</td>
                    <td className="py-2 pr-3">{c.exp_precision.toFixed(2)}%</td>
                    <td className="py-2 pr-3">{c.exp_recall.toFixed(2)}%</td>
                    <td className="py-2 font-bold text-emerald-700">{c.exp_roc_auc.toFixed(2)}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
            <HorizontalBarList
              title="Paper Benchmarks (Table I Accuracy %)"
              valueFormatter={(v) => `${v.toFixed(1)}%`}
              items={data.comparison.map((c) => ({ label: c.model, value: c.paper_accuracy, color: "#f59e0b" }))}
            />
            <HorizontalBarList
              title="Experimental Run (Synthetic Dataset Accuracy %)"
              valueFormatter={(v) => `${v.toFixed(2)}%`}
              items={data.comparison.map((c) => ({ label: c.model, value: c.exp_accuracy, color: "#2563eb" }))}
            />
          </div>

          <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm overflow-x-auto">
            <h3 className="text-sm font-bold text-slate-900 mb-3">📑 Systematic Implementation Audit</h3>
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-200 text-slate-500">
                  <th className="py-2 pr-3">Dimension</th>
                  <th className="py-2 pr-3">Paper Scope</th>
                  <th className="py-2 pr-3">Platform Implementation</th>
                  <th className="py-2">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {data.audit.map((a) => (
                  <tr key={a.dimension}>
                    <td className="py-2 pr-3 font-bold text-slate-900">{a.dimension}</td>
                    <td className="py-2 pr-3 text-slate-600">{a.paper}</td>
                    <td className="py-2 pr-3 text-slate-700">{a.implementation}</td>
                    <td className="py-2">
                      <span className="rounded-full bg-emerald-100 px-2.5 py-0.5 font-semibold text-emerald-800">{a.status}</span>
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

// ---------------------------------------------------------------------------
// 8. DATA & INVENTORY EXPLORER
// ---------------------------------------------------------------------------
export function ExplorerModule() {
  const [sub, setSub] = useState<"products" | "customers" | "orders" | "transactions" | "tickets">("products");
  const [data, setData] = useState<{
    products: Product[];
    customers: Customer[];
    orders: Order[];
    transactions: Transaction[];
    tickets: SupportTicket[];
  } | null>(null);

  useEffect(() => {
    fetch("/api/explorer")
      .then((r) => r.json())
      .then(setData);
  }, []);

  return (
    <div>
      <PageHeader
        badge="Data & Inventory Inspector"
        title="Relational Data & Inventory Explorer"
        subtitle="Inspect Live RetailMind AI Datasets: Products, Customers, Orders, Transactions & Support Tickets"
      />

      <div className="mb-4 flex flex-wrap gap-2">
        {[
          { id: "products", label: "📦 Products" },
          { id: "customers", label: "👥 Customers" },
          { id: "orders", label: "🚚 Orders" },
          { id: "transactions", label: "💳 Transactions" },
          { id: "tickets", label: "🎫 Support Tickets" },
        ].map((t) => (
          <button
            key={t.id}
            onClick={() => setSub(t.id as typeof sub)}
            className={`rounded-lg px-3.5 py-2 text-xs font-semibold ${
              sub === t.id ? "bg-blue-600 text-white" : "bg-white border border-slate-200 text-slate-700"
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      {data && (
        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm overflow-x-auto">
          {sub === "products" && (
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-200 text-slate-500">
                  <th className="py-2 pr-3">ID</th>
                  <th className="py-2 pr-3">Name</th>
                  <th className="py-2 pr-3">Category</th>
                  <th className="py-2 pr-3">Brand</th>
                  <th className="py-2 pr-3">Price</th>
                  <th className="py-2 pr-3">Rating</th>
                  <th className="py-2 pr-3">Stock</th>
                  <th className="py-2">Essential</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {data.products.map((p) => (
                  <tr key={p.product_id}>
                    <td className="py-2 pr-3 font-mono font-semibold">{p.product_id}</td>
                    <td className="py-2 pr-3 font-semibold text-slate-900">{p.name}</td>
                    <td className="py-2 pr-3 text-slate-600">{p.category}</td>
                    <td className="py-2 pr-3">{p.brand}</td>
                    <td className="py-2 pr-3">₹{p.current_price.toLocaleString("en-IN")}</td>
                    <td className="py-2 pr-3">⭐ {p.rating}</td>
                    <td className="py-2 pr-3">{p.stock}</td>
                    <td className="py-2">{p.is_essential ? "Protected" : "Standard"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}

          {sub === "customers" && (
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-200 text-slate-500">
                  <th className="py-2 pr-3">ID</th>
                  <th className="py-2 pr-3">Name</th>
                  <th className="py-2 pr-3">Tier</th>
                  <th className="py-2 pr-3">Preferred</th>
                  <th className="py-2 pr-3">Budget</th>
                  <th className="py-2 pr-3">Orders</th>
                  <th className="py-2">Lifetime Spend</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {data.customers.slice(0, 60).map((c) => (
                  <tr key={c.customer_id}>
                    <td className="py-2 pr-3 font-mono font-semibold">{c.customer_id}</td>
                    <td className="py-2 pr-3 font-semibold text-slate-900">{c.name}</td>
                    <td className="py-2 pr-3">{c.loyalty_tier}</td>
                    <td className="py-2 pr-3">{c.preferred_category}</td>
                    <td className="py-2 pr-3">₹{c.budget.toLocaleString("en-IN")}</td>
                    <td className="py-2 pr-3">{c.total_orders}</td>
                    <td className="py-2 font-bold">₹{c.lifetime_spend.toLocaleString("en-IN")}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}

          {sub === "orders" && (
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-200 text-slate-500">
                  <th className="py-2 pr-3">Order ID</th>
                  <th className="py-2 pr-3">Customer</th>
                  <th className="py-2 pr-3">Product</th>
                  <th className="py-2 pr-3">Amount</th>
                  <th className="py-2 pr-3">Status</th>
                  <th className="py-2 pr-3">Carrier</th>
                  <th className="py-2">Tracking</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {data.orders.slice(0, 60).map((o) => (
                  <tr key={o.order_id}>
                    <td className="py-2 pr-3 font-mono font-semibold">{o.order_id}</td>
                    <td className="py-2 pr-3">{o.customer_name}</td>
                    <td className="py-2 pr-3">{o.product_name}</td>
                    <td className="py-2 pr-3 font-bold">₹{o.total_amount.toLocaleString("en-IN")}</td>
                    <td className="py-2 pr-3">{o.status}</td>
                    <td className="py-2 pr-3">{o.carrier}</td>
                    <td className="py-2 font-mono">{o.tracking_number}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}

          {sub === "transactions" && (
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-200 text-slate-500">
                  <th className="py-2 pr-3">TX ID</th>
                  <th className="py-2 pr-3">Order ID</th>
                  <th className="py-2 pr-3">Category</th>
                  <th className="py-2 pr-3">Amount</th>
                  <th className="py-2 pr-3">Payment</th>
                  <th className="py-2">Date</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {data.transactions.slice(0, 60).map((t) => (
                  <tr key={t.transaction_id}>
                    <td className="py-2 pr-3 font-mono font-semibold">{t.transaction_id}</td>
                    <td className="py-2 pr-3 font-mono">{t.order_id}</td>
                    <td className="py-2 pr-3">{t.category}</td>
                    <td className="py-2 pr-3 font-bold">₹{t.total_amount.toLocaleString("en-IN")}</td>
                    <td className="py-2 pr-3">{t.payment_method}</td>
                    <td className="py-2">{t.transaction_date}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}

          {sub === "tickets" && (
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-200 text-slate-500">
                  <th className="py-2 pr-3">Ticket ID</th>
                  <th className="py-2 pr-3">Customer</th>
                  <th className="py-2 pr-3">Category</th>
                  <th className="py-2 pr-3">Priority</th>
                  <th className="py-2 pr-3">Subject</th>
                  <th className="py-2">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {data.tickets.map((t) => (
                  <tr key={t.ticket_id}>
                    <td className="py-2 pr-3 font-mono font-semibold">{t.ticket_id}</td>
                    <td className="py-2 pr-3">{t.customer_name}</td>
                    <td className="py-2 pr-3">{t.issue_category}</td>
                    <td className="py-2 pr-3">{t.priority}</td>
                    <td className="py-2 pr-3">{t.subject}</td>
                    <td className="py-2">{t.status}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      )}
    </div>
  );
}
