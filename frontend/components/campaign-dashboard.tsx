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

export function CampaignDashboard({
  data,
}: {
  data: PerformanceReport | null;
}) {
  if (!data) {
    return (
      <div className="rounded-lg border border-gray-800 p-8 text-center text-gray-500">
        Performance data not available yet.
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* Executive Summary */}
      {data.executive_summary && (
        <div className="rounded-lg border border-blue-500/30 bg-blue-500/5 p-5">
          <h3 className="mb-2 text-sm font-semibold uppercase tracking-wider text-blue-400">
            Executive Summary
          </h3>
          <p className="text-sm leading-relaxed text-gray-300">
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
            <PlatformCard
              key={platform}
              platform={platform}
              metrics={metrics}
            />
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
                className="flex items-start gap-3 rounded-lg border border-gray-800 bg-gray-900 px-4 py-3"
              >
                <span className="mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-yellow-500/20 text-xs text-yellow-400">
                  {i + 1}
                </span>
                <p className="text-sm leading-relaxed text-gray-300">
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
                className="flex items-start gap-3 rounded-lg border border-blue-500/30 bg-blue-500/5 px-4 py-3"
              >
                <span className="mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-blue-500/20 text-xs text-blue-400">
                  {i + 1}
                </span>
                <p className="text-sm leading-relaxed text-gray-300">{rec}</p>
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
    {
      label: "Total Impressions",
      value: totals.total_impressions.toLocaleString(),
      color: "text-white",
    },
    {
      label: "Total Clicks",
      value: totals.total_clicks.toLocaleString(),
      color: "text-white",
    },
    {
      label: "Overall CTR",
      value: `${totals.overall_ctr.toFixed(2)}%`,
      color: "text-blue-400",
    },
    {
      label: "Total Conversions",
      value: totals.total_conversions.toLocaleString(),
      color: "text-white",
    },
    {
      label: "Total Spend",
      value: `$${totals.total_spend.toLocaleString(undefined, { minimumFractionDigits: 2 })}`,
      color: "text-yellow-400",
    },
    {
      label: "Total Revenue",
      value: `$${totals.total_revenue.toLocaleString(undefined, { minimumFractionDigits: 2 })}`,
      color: "text-green-400",
    },
    {
      label: "Overall ROAS",
      value: `${totals.overall_roas.toFixed(2)}x`,
      color: "text-green-400",
    },
  ];

  return (
    <div className="grid grid-cols-2 gap-3 sm:grid-cols-4 xl:grid-cols-7">
      {cards.map((card) => (
        <div
          key={card.label}
          className="rounded-lg border border-gray-800 bg-gray-900 p-4"
        >
          <p className="text-xs text-gray-500">{card.label}</p>
          <p className={`mt-1 text-xl font-bold ${card.color}`}>
            {card.value}
          </p>
        </div>
      ))}
    </div>
  );
}

function PlatformComparison({
  metrics,
}: {
  metrics: Record<string, CampaignMetrics>;
}) {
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
      {/* Impressions & Clicks */}
      <div className="rounded-lg border border-gray-800 bg-gray-900 p-4">
        <h4 className="mb-4 text-sm font-medium text-gray-400">
          Impressions & Clicks by Platform
        </h4>
        <ResponsiveContainer width="100%" height={260}>
          <BarChart data={chartData} barGap={4}>
            <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
            <XAxis
              dataKey="platform"
              tick={{ fill: "#9CA3AF", fontSize: 12 }}
              axisLine={{ stroke: "#374151" }}
            />
            <YAxis
              tick={{ fill: "#9CA3AF", fontSize: 12 }}
              axisLine={{ stroke: "#374151" }}
            />
            <Tooltip
              contentStyle={{
                backgroundColor: "#111827",
                border: "1px solid #374151",
                borderRadius: "8px",
              }}
              labelStyle={{ color: "#F9FAFB" }}
            />
            <Legend wrapperStyle={{ fontSize: 12 }} />
            <Bar
              dataKey="Impressions"
              fill="#3B82F6"
              radius={[4, 4, 0, 0]}
            />
            <Bar dataKey="Clicks" fill="#10B981" radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>

      {/* ROAS & Spend */}
      <div className="rounded-lg border border-gray-800 bg-gray-900 p-4">
        <h4 className="mb-4 text-sm font-medium text-gray-400">
          ROAS & Spend by Platform
        </h4>
        <ResponsiveContainer width="100%" height={260}>
          <BarChart data={chartData} barGap={4}>
            <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
            <XAxis
              dataKey="platform"
              tick={{ fill: "#9CA3AF", fontSize: 12 }}
              axisLine={{ stroke: "#374151" }}
            />
            <YAxis
              yAxisId="spend"
              tick={{ fill: "#9CA3AF", fontSize: 12 }}
              axisLine={{ stroke: "#374151" }}
            />
            <YAxis
              yAxisId="roas"
              orientation="right"
              tick={{ fill: "#9CA3AF", fontSize: 12 }}
              axisLine={{ stroke: "#374151" }}
            />
            <Tooltip
              contentStyle={{
                backgroundColor: "#111827",
                border: "1px solid #374151",
                borderRadius: "8px",
              }}
              labelStyle={{ color: "#F9FAFB" }}
              formatter={(value) => {
                const num = Number(value);
                return isNaN(num) ? String(value) : `${num.toFixed(2)}`;
              }}
            />
            <Legend wrapperStyle={{ fontSize: 12 }} />
            <Bar
              yAxisId="spend"
              dataKey="Spend"
              fill="#F59E0B"
              radius={[4, 4, 0, 0]}
            />
            <Bar
              yAxisId="roas"
              dataKey="ROAS"
              fill="#22C55E"
              radius={[4, 4, 0, 0]}
            />
          </BarChart>
        </ResponsiveContainer>
      </div>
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
    <div className="rounded-lg border border-gray-800 bg-gray-900 p-4">
      <h4 className="mb-4 text-sm font-medium text-gray-400">
        Daily Performance Trend
      </h4>
      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={chartData}>
          <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
          <XAxis
            dataKey="date"
            tick={{ fill: "#9CA3AF", fontSize: 12 }}
            axisLine={{ stroke: "#374151" }}
          />
          <YAxis
            yAxisId="volume"
            tick={{ fill: "#9CA3AF", fontSize: 12 }}
            axisLine={{ stroke: "#374151" }}
          />
          <YAxis
            yAxisId="money"
            orientation="right"
            tick={{ fill: "#9CA3AF", fontSize: 12 }}
            axisLine={{ stroke: "#374151" }}
          />
          <Tooltip
            contentStyle={{
              backgroundColor: "#111827",
              border: "1px solid #374151",
              borderRadius: "8px",
            }}
            labelStyle={{ color: "#F9FAFB" }}
          />
          <Legend wrapperStyle={{ fontSize: 12 }} />
          <Line
            yAxisId="volume"
            type="monotone"
            dataKey="Impressions"
            stroke="#3B82F6"
            strokeWidth={2}
            dot={false}
          />
          <Line
            yAxisId="volume"
            type="monotone"
            dataKey="Clicks"
            stroke="#10B981"
            strokeWidth={2}
            dot={false}
          />
          <Line
            yAxisId="money"
            type="monotone"
            dataKey="Revenue"
            stroke="#22C55E"
            strokeWidth={2}
            dot={false}
            strokeDasharray="5 5"
          />
          <Line
            yAxisId="money"
            type="monotone"
            dataKey="Spend"
            stroke="#F59E0B"
            strokeWidth={2}
            dot={false}
            strokeDasharray="5 5"
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}

function PlatformCard({
  platform,
  metrics,
}: {
  platform: string;
  metrics: CampaignMetrics;
}) {
  const color = PLATFORM_COLORS[platform] ?? "#6B7280";
  const label = PLATFORM_LABELS[platform] ?? platform;

  return (
    <div
      className="rounded-lg border border-gray-800 bg-gray-900 p-4"
      style={{ borderTopColor: color, borderTopWidth: 3 }}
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
        <MetricRow
          label="Spend"
          value={`$${metrics.spend.toFixed(2)}`}
          className="text-yellow-400"
        />
        <MetricRow
          label="Revenue"
          value={`$${metrics.revenue.toFixed(2)}`}
          className="text-green-400"
        />
        <MetricRow
          label="ROAS"
          value={`${metrics.roas.toFixed(2)}x`}
          className="font-semibold text-green-400"
        />
        <MetricRow
          label="Engagement"
          value={`${metrics.engagement_rate.toFixed(2)}%`}
        />
      </div>
    </div>
  );
}

function MetricRow({
  label,
  value,
  className,
}: {
  label: string;
  value: string;
  className?: string;
}) {
  return (
    <div className="flex justify-between">
      <span className="text-gray-500">{label}</span>
      <span className={className ?? ""}>{value}</span>
    </div>
  );
}

function formatDate(dateStr: string): string {
  const d = new Date(dateStr);
  return d.toLocaleDateString("en-US", { month: "short", day: "numeric" });
}
