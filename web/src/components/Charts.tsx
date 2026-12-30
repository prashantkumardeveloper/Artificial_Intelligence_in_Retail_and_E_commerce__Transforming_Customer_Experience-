"use client";

import React from "react";

export function AreaLineChart({
  title,
  data,
  color = "#2563eb",
  refLines = [],
}: {
  title: string;
  data: { label: string; value: number }[];
  color?: string;
  refLines?: { value: number; label: string; color: string }[];
}) {
  if (!data.length) return null;
  const w = 640;
  const h = 240;
  const padL = 58;
  const padR = 18;
  const padT = 18;
  const padB = 34;
  const innerW = w - padL - padR;
  const innerH = h - padT - padB;

  const allVals = [...data.map((d) => d.value), ...refLines.map((r) => r.value)];
  const minVal = Math.min(...allVals, 0);
  const maxVal = Math.max(...allVals, 1);
  const span = Math.max(maxVal - minVal, 1);

  const pts = data.map((d, i) => {
    const x = padL + (data.length === 1 ? innerW / 2 : (i / (data.length - 1)) * innerW);
    const y = padT + innerH - ((d.value - minVal) / span) * innerH;
    return { x, y, ...d };
  });

  const linePath = pts.map((p, i) => `${i === 0 ? "M" : "L"} ${p.x.toFixed(1)} ${p.y.toFixed(1)}`).join(" ");
  const areaPath = `${linePath} L ${pts[pts.length - 1].x.toFixed(1)} ${(padT + innerH).toFixed(1)} L ${pts[0].x.toFixed(1)} ${(padT + innerH).toFixed(1)} Z`;

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
      <div className="mb-3 text-sm font-bold text-slate-900">{title}</div>
      <svg viewBox={`0 0 ${w} ${h}`} className="w-full h-auto overflow-visible">
        {[0, 0.25, 0.5, 0.75, 1].map((t) => {
          const y = padT + innerH - t * innerH;
          const val = minVal + t * span;
          return (
            <g key={t}>
              <line x1={padL} y1={y} x2={w - padR} y2={y} stroke="#e2e8f0" strokeDasharray="3 3" />
              <text x={padL - 8} y={y + 4} textAnchor="end" fontSize="10" fill="#64748b">
                {val >= 100000 ? `${(val / 100000).toFixed(1)}L` : val >= 1000 ? `${(val / 1000).toFixed(0)}k` : val.toFixed(0)}
              </text>
            </g>
          );
        })}

        {refLines.map((rl) => {
          const y = padT + innerH - ((rl.value - minVal) / span) * innerH;
          return (
            <g key={rl.label}>
              <line x1={padL} y1={y} x2={w - padR} y2={y} stroke={rl.color} strokeDasharray="5 4" strokeWidth="1.5" />
              <text x={w - padR} y={y - 4} textAnchor="end" fontSize="10" fontWeight="600" fill={rl.color}>
                {rl.label}
              </text>
            </g>
          );
        })}

        <path d={areaPath} fill={color} fillOpacity="0.12" />
        <path d={linePath} fill="none" stroke={color} strokeWidth="2.5" strokeLinejoin="round" />

        {pts.map((p, idx) => (
          <g key={p.label + idx}>
            <circle cx={p.x} cy={p.y} r="3.5" fill={color} stroke="#ffffff" strokeWidth="1.5">
              <title>{`${p.label}: ₹${p.value.toLocaleString("en-IN")}`}</title>
            </circle>
            {(data.length <= 12 || idx % 4 === 0 || idx === data.length - 1) && (
              <text x={p.x} y={h - 8} textAnchor="middle" fontSize="10" fill="#64748b">
                {p.label.length > 7 ? p.label.slice(2) : p.label}
              </text>
            )}
          </g>
        ))}
      </svg>
    </div>
  );
}

export function HorizontalBarList({
  title,
  items,
  valueFormatter = (v: number) => v.toLocaleString("en-IN"),
}: {
  title: string;
  items: { label: string; value: number; color?: string }[];
  valueFormatter?: (v: number) => string;
}) {
  const maxAbs = Math.max(...items.map((i) => Math.abs(i.value)), 1);
  return (
    <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
      <div className="mb-3 text-sm font-bold text-slate-900">{title}</div>
      <div className="space-y-2.5">
        {items.map((item) => {
          const pct = Math.min((Math.abs(item.value) / maxAbs) * 100, 100);
          const barColor = item.color || (item.value < 0 ? "#16a34a" : "#2563eb");
          return (
            <div key={item.label}>
              <div className="mb-1 flex items-center justify-between text-xs">
                <span className="font-medium text-slate-700 truncate pr-2">{item.label}</span>
                <span className="font-semibold text-slate-900 tabular-nums">{valueFormatter(item.value)}</span>
              </div>
              <div className="h-2.5 w-full rounded-full bg-slate-100 overflow-hidden">
                <div className="h-full rounded-full transition-all" style={{ width: `${pct}%`, backgroundColor: barColor }} />
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

const PALETTE = ["#2563eb", "#0ea5e9", "#10b981", "#6366f1", "#f59e0b", "#ec4899"];

export function DonutChartCard({
  title,
  slices,
}: {
  title: string;
  slices: { label: string; value: number }[];
}) {
  const total = Math.max(slices.reduce((a, s) => a + s.value, 0), 1);
  let cumulative = 0;
  const r = 54;
  const circ = 2 * Math.PI * r;

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
      <div className="mb-3 text-sm font-bold text-slate-900">{title}</div>
      <div className="flex flex-col sm:flex-row items-center gap-4">
        <svg viewBox="0 0 140 140" className="w-36 h-36 shrink-0">
          <g transform="rotate(-90 70 70)">
            {slices.map((s, idx) => {
              const frac = s.value / total;
              const dash = frac * circ;
              const offset = -cumulative * circ;
              cumulative += frac;
              return (
                <circle
                  key={s.label}
                  cx="70"
                  cy="70"
                  r={r}
                  fill="none"
                  stroke={PALETTE[idx % PALETTE.length]}
                  strokeWidth="20"
                  strokeDasharray={`${dash} ${circ - dash}`}
                  strokeDashoffset={offset}
                >
                  <title>{`${s.label}: ₹${Math.round(s.value).toLocaleString("en-IN")} (${(frac * 100).toFixed(1)}%)`}</title>
                </circle>
              );
            })}
          </g>
          <text x="70" y="67" textAnchor="middle" fontSize="11" fill="#64748b">Total</text>
          <text x="70" y="83" textAnchor="middle" fontSize="12" fontWeight="700" fill="#0f172a">
            ₹{(total / 100000).toFixed(1)}L
          </text>
        </svg>
        <div className="flex-1 space-y-1.5 w-full">
          {slices.map((s, idx) => (
            <div key={s.label} className="flex items-center justify-between text-xs">
              <div className="flex items-center gap-2 min-w-0">
                <span className="h-2.5 w-2.5 rounded-full shrink-0" style={{ backgroundColor: PALETTE[idx % PALETTE.length] }} />
                <span className="text-slate-700 truncate">{s.label}</span>
              </div>
              <span className="font-semibold text-slate-900 tabular-nums ml-2">
                {((s.value / total) * 100).toFixed(1)}%
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

export function RocCurveChart({
  curves,
  aucs,
}: {
  curves: Record<string, { fpr: number[]; tpr: number[] }>;
  aucs: Record<string, number>;
}) {
  const w = 480;
  const h = 260;
  const pad = 40;
  const inner = w - pad * 2;
  const innerH = h - pad * 2;

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
      <div className="mb-2 text-sm font-bold text-slate-900">ROC-AUC Curve Comparison (Stratified Test Split)</div>
      <svg viewBox={`0 0 ${w} ${h}`} className="w-full h-auto">
        <line x1={pad} y1={h - pad} x2={w - pad} y2={pad} stroke="#cbd5e1" strokeDasharray="4 4" />
        <rect x={pad} y={pad} width={inner} height={innerH} fill="none" stroke="#e2e8f0" />
        {Object.entries(curves).map(([name, coords], idx) => {
          const len = Math.min(coords.fpr.length, coords.tpr.length);
          const d = Array.from({ length: len }, (_, i) => {
            const xVal = Number.isFinite(coords.fpr[i]) ? coords.fpr[i] : 0;
            const yVal = Number.isFinite(coords.tpr[i]) ? coords.tpr[i] : 0;
            const px = pad + xVal * inner;
            const py = h - pad - yVal * innerH;
            return `${i === 0 ? "M" : "L"} ${px.toFixed(1)} ${py.toFixed(1)}`;
          }).join(" ");
          return <path key={name} d={d} fill="none" stroke={PALETTE[idx % PALETTE.length]} strokeWidth="2.2" />;
        })}
        <text x={w / 2} y={h - 10} textAnchor="middle" fontSize="10" fill="#64748b">False Positive Rate</text>
        <text x={14} y={h / 2} textAnchor="middle" fontSize="10" fill="#64748b" transform={`rotate(-90 14 ${h / 2})`}>True Positive Rate</text>
      </svg>
      <div className="mt-2 flex flex-wrap gap-3 text-xs">
        {Object.keys(curves).map((name, idx) => (
          <div key={name} className="flex items-center gap-1.5">
            <span className="h-2.5 w-2.5 rounded-full" style={{ backgroundColor: PALETTE[idx % PALETTE.length] }} />
            <span className="text-slate-700 font-medium">{name} ({aucs[name]?.toFixed(1) ?? "0.0"}%)</span>
          </div>
        ))}
      </div>
    </div>
  );
}
