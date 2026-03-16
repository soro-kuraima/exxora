"use client";

import { useMemo } from "react";
import {
  BarChart,
  Bar,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from "recharts";
import type {
  PerformanceReport,
  CampaignMetrics,
  DailyBreakdown,
} from "@/lib/types";

const PLATFORM_COLORS: Record<string, string> = {
  google_ads: "#4285F4",
  meta: "#0668E1",
  linkedin: "#0A66C2",
  x: "#EFEFEF",
};

const PLATFORM_LABELS: Record<string, string> = {
  google_ads: "Google Ads",
  meta: "Meta",
  linkedin: "LinkedIn",
  x: "X (Twitter)",
};

export function CampaignDashboard({ data }: { data: PerformanceReport | null }) {
  if (!data) {
    return (
      <div
        className="rounded-xl p-8 text-center"
        style={{
          border: "1px solid var(--border-primary)",
          color: "var(--text-muted)",
        }}
      >
        Performance data not available yet.
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* Executive Summary */}
      {data.executive_summary && (
        <div
          className="rounded-xl p-5"
          style={{
            backgroundColor: "var(--accent-glow)",
            border: "1px solid var(--border-accent)",
          }}
        >
          <h3
            className="mb-2 text-sm font-semibold uppercase tracking-wider"
            style={{ color: "var(--accent-primary)" }}
          >
            Executive Summary
          </h3>
          <p className="text-sm leading-relaxed" style={{ color: "var(--text-secondary)" }}>
            {data.executive_summary}
          </p>
        </div>
      )}

      {/* Aggregated KPI Cards */}
      {data.aggregated_totals && <AggregatedKPIs totals={data.aggregated_totals} />}

      {/* Platform Comparison Bar Charts */}
      <PlatformComparison metrics={data.campaign_metrics} />

      {/* Daily Breakdown Line Chart */}
      {(data.daily_breakdown?.length ?? 0) > 0 && (
        <DailyTrendChart breakdown={data.daily_breakdown} />
      )}

      {/* Per-Platform Detail Cards */}
      <div>
        <h3 className="mb-4 text-lg font-semibold">Platform Breakdown</h3>
        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
          {Object.entries(data.campaign_metrics).map(([platform, metrics]) => (
            <PlatformCard key={platform} platform={platform} metrics={metrics} />
          ))}
        </div>
      </div>

      {/* Insights */}
      {(data.insights?.length ?? 0) > 0 && (
        <div>
          <h3 className="mb-3 text-lg font-semibold">Insights</h3>
          <div className="space-y-2">
            {data.insights.map((insight, i) => (
              <div
                key={i}
                className="flex items-start gap-3 rounded-xl px-4 py-3"
                style={{
                  backgroundColor: "var(--bg-secondary)",
                  border: "1px solid var(--border-primary)",
                }}
              >
                <span
                  className="mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full text-xs"
                  style={{
                    backgroundColor: "color-mix(in srgb, var(--warning) 15%, transparent)",
                    color: "var(--warning)",
                  }}
                >
                  {i + 1}
                </span>
                <p className="text-sm leading-relaxed" style={{ color: "var(--text-secondary)" }}>
                  {insight}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Recommendations */}
      {(data.recommendations?.length ?? 0) > 0 && (
        <div>
          <h3 className="mb-3 text-lg font-semibold">Recommendations</h3>
          <div className="space-y-2">
            {data.recommendations.map((rec, i) => (
              <div
                key={i}
                className="flex items-start gap-3 rounded-xl px-4 py-3"
                style={{
                  backgroundColor: "var(--accent-glow)",
                  border: "1px solid var(--border-accent)",
                }}
              >
                <span
                  className="mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full text-xs"
                  style={{
                    backgroundColor: "var(--accent-glow-strong)",
                    color: "var(--accent-primary)",
                  }}
                >
                  {i + 1}
                </span>
                <p className="text-sm leading-relaxed" style={{ color: "var(--text-secondary)" }}>
                  {rec}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function AggregatedKPIs({
  totals,
}: {
  totals: NonNullable<PerformanceReport["aggregated_totals"]>;
}) {
  const cards = [
    { label: "Total Impressions", value: totals.total_impressions.toLocaleString() },
    { label: "Total Clicks", value: totals.total_clicks.toLocaleString() },
    { label: "Overall CTR", value: `${totals.overall_ctr.toFixed(2)}%`, accent: true },
    { label: "Total Conversions", value: totals.total_conversions.toLocaleString() },
    { label: "Total Spend", value: `$${totals.total_spend.toLocaleString(undefined, { minimumFractionDigits: 2 })}`, warn: true },
    { label: "Total Revenue", value: `$${totals.total_revenue.toLocaleString(undefined, { minimumFractionDigits: 2 })}`, success: true },
    { label: "Overall ROAS", value: `${totals.overall_roas.toFixed(2)}x`, success: true },
  ];

  return (
    <div className="grid grid-cols-2 gap-3 sm:grid-cols-4 xl:grid-cols-7">
      {cards.map((card) => (
        <div
          key={card.label}
          className="rounded-xl p-4"
          style={{
            backgroundColor: "var(--bg-secondary)",
            border: "1px solid var(--border-primary)",
          }}
        >
          <p className="text-xs" style={{ color: "var(--text-muted)" }}>{card.label}</p>
          <p
            className="mt-1 text-xl font-bold"
            style={{
              color: card.accent
                ? "var(--accent-primary)"
                : card.success
                  ? "var(--success)"
                  : card.warn
                    ? "var(--warning)"
                    : "var(--text-primary)",
            }}
          >
            {card.value}
          </p>
        </div>
      ))}
    </div>
  );
}

function PlatformComparison({ metrics }: { metrics: Record<string, CampaignMetrics> }) {
  const chartData = useMemo(
    () =>
      Object.entries(metrics).map(([platform, m]) => ({
        platform: PLATFORM_LABELS[platform] ?? platform,
        Impressions: m.impressions,
        Clicks: m.clicks,
        Conversions: m.conversions,
        Spend: m.spend,
        ROAS: m.roas,
      })),
    [metrics],
  );

  return (
    <div className="grid gap-6 lg:grid-cols-2">
      <ChartCard title="Impressions & Clicks by Platform">
        <ResponsiveContainer width="100%" height={260}>
          <BarChart data={chartData} barGap={4}>
            <CartesianGrid strokeDasharray="3 3" stroke="var(--border-primary)" />
            <XAxis dataKey="platform" tick={{ fill: "var(--text-muted)", fontSize: 12 }} axisLine={{ stroke: "var(--border-primary)" }} />
            <YAxis tick={{ fill: "var(--text-muted)", fontSize: 12 }} axisLine={{ stroke: "var(--border-primary)" }} />
            <Tooltip contentStyle={{ backgroundColor: "var(--bg-secondary)", border: "1px solid var(--border-primary)", borderRadius: "12px", color: "var(--text-primary)" }} />
            <Legend wrapperStyle={{ fontSize: 12 }} />
            <Bar dataKey="Impressions" fill="#00ffff" radius={[4, 4, 0, 0]} />
            <Bar dataKey="Clicks" fill="#10b981" radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </ChartCard>

      <ChartCard title="ROAS & Spend by Platform">
        <ResponsiveContainer width="100%" height={260}>
          <BarChart data={chartData} barGap={4}>
            <CartesianGrid strokeDasharray="3 3" stroke="var(--border-primary)" />
            <XAxis dataKey="platform" tick={{ fill: "var(--text-muted)", fontSize: 12 }} axisLine={{ stroke: "var(--border-primary)" }} />
            <YAxis yAxisId="spend" tick={{ fill: "var(--text-muted)", fontSize: 12 }} axisLine={{ stroke: "var(--border-primary)" }} />
            <YAxis yAxisId="roas" orientation="right" tick={{ fill: "var(--text-muted)", fontSize: 12 }} axisLine={{ stroke: "var(--border-primary)" }} />
            <Tooltip
              contentStyle={{ backgroundColor: "var(--bg-secondary)", border: "1px solid var(--border-primary)", borderRadius: "12px", color: "var(--text-primary)" }}
              formatter={(value) => {
                const num = Number(value);
                return isNaN(num) ? String(value) : `${num.toFixed(2)}`;
              }}
            />
            <Legend wrapperStyle={{ fontSize: 12 }} />
            <Bar yAxisId="spend" dataKey="Spend" fill="#f59e0b" radius={[4, 4, 0, 0]} />
            <Bar yAxisId="roas" dataKey="ROAS" fill="#22c55e" radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </ChartCard>
    </div>
  );
}

function DailyTrendChart({ breakdown }: { breakdown: DailyBreakdown[] }) {
  const chartData = useMemo(
    () =>
      breakdown.map((d) => ({
        date: formatDate(d.date),
        Impressions: d.impressions,
        Clicks: d.clicks,
        Conversions: d.conversions,
        Spend: d.spend,
        Revenue: d.revenue,
      })),
    [breakdown],
  );

  return (
    <ChartCard title="Daily Performance Trend">
      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={chartData}>
          <CartesianGrid strokeDasharray="3 3" stroke="var(--border-primary)" />
          <XAxis dataKey="date" tick={{ fill: "var(--text-muted)", fontSize: 12 }} axisLine={{ stroke: "var(--border-primary)" }} />
          <YAxis yAxisId="volume" tick={{ fill: "var(--text-muted)", fontSize: 12 }} axisLine={{ stroke: "var(--border-primary)" }} />
          <YAxis yAxisId="money" orientation="right" tick={{ fill: "var(--text-muted)", fontSize: 12 }} axisLine={{ stroke: "var(--border-primary)" }} />
          <Tooltip contentStyle={{ backgroundColor: "var(--bg-secondary)", border: "1px solid var(--border-primary)", borderRadius: "12px", color: "var(--text-primary)" }} />
          <Legend wrapperStyle={{ fontSize: 12 }} />
          <Line yAxisId="volume" type="monotone" dataKey="Impressions" stroke="#00ffff" strokeWidth={2} dot={false} />
          <Line yAxisId="volume" type="monotone" dataKey="Clicks" stroke="#10b981" strokeWidth={2} dot={false} />
          <Line yAxisId="money" type="monotone" dataKey="Revenue" stroke="#22c55e" strokeWidth={2} dot={false} strokeDasharray="5 5" />
          <Line yAxisId="money" type="monotone" dataKey="Spend" stroke="#f59e0b" strokeWidth={2} dot={false} strokeDasharray="5 5" />
        </LineChart>
      </ResponsiveContainer>
    </ChartCard>
  );
}

function ChartCard({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div
      className="rounded-xl p-4"
      style={{
        backgroundColor: "var(--bg-secondary)",
        border: "1px solid var(--border-primary)",
      }}
    >
      <h4 className="mb-4 text-sm font-medium" style={{ color: "var(--text-muted)" }}>
        {title}
      </h4>
      {children}
    </div>
  );
}

function PlatformCard({ platform, metrics }: { platform: string; metrics: CampaignMetrics }) {
  const color = PLATFORM_COLORS[platform] ?? "#6B7280";
  const label = PLATFORM_LABELS[platform] ?? platform;

  return (
    <div
      className="rounded-xl p-4"
      style={{
        backgroundColor: "var(--bg-secondary)",
        border: "1px solid var(--border-primary)",
        borderTopColor: color,
        borderTopWidth: 3,
      }}
    >
      <h4 className="mb-3 text-sm font-semibold" style={{ color }}>
        {label}
      </h4>
      <div className="space-y-2 text-sm">
        <MetricRow label="Impressions" value={metrics.impressions.toLocaleString()} />
        <MetricRow label="Clicks" value={metrics.clicks.toLocaleString()} />
        <MetricRow label="CTR" value={`${metrics.ctr.toFixed(2)}%`} />
        <MetricRow label="Conversions" value={metrics.conversions.toString()} />
        <MetricRow label="CPC" value={`$${metrics.cpc.toFixed(2)}`} />
        <MetricRow label="Spend" value={`$${metrics.spend.toFixed(2)}`} color="var(--warning)" />
        <MetricRow label="Revenue" value={`$${metrics.revenue.toFixed(2)}`} color="var(--success)" />
        <MetricRow label="ROAS" value={`${metrics.roas.toFixed(2)}x`} color="var(--success)" bold />
        <MetricRow label="Engagement" value={`${metrics.engagement_rate.toFixed(2)}%`} />
      </div>
    </div>
  );
}

function MetricRow({ label, value, color, bold }: { label: string; value: string; color?: string; bold?: boolean }) {
  return (
    <div className="flex justify-between">
      <span style={{ color: "var(--text-muted)" }}>{label}</span>
      <span style={{ color: color ?? "var(--text-secondary)", fontWeight: bold ? 600 : undefined }}>
        {value}
      </span>
    </div>
  );
}

function formatDate(dateStr: string): string {
  const d = new Date(dateStr);
  return d.toLocaleDateString("en-US", { month: "short", day: "numeric" });
}
