"use client";

interface CampaignMetrics {
  impressions: number;
  clicks: number;
  ctr: number;
  conversions: number;
  spend: number;
  roas: number;
  engagement_rate: number;
}

interface PerformanceData {
  campaign_metrics: Record<string, CampaignMetrics>;
  insights: string[];
  recommendations: string[];
}

export function CampaignDashboard({ data }: { data: PerformanceData | null }) {
  if (!data) {
    return (
      <div className="rounded-lg border border-gray-800 p-8 text-center text-gray-500">
        Performance data not available yet.
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* KPI Cards */}
      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        {Object.entries(data.campaign_metrics).map(([platform, metrics]) => (
          <div
            key={platform}
            className="rounded-lg border border-gray-800 bg-gray-900 p-4"
          >
            <h3 className="mb-3 text-sm font-medium capitalize text-gray-400">
              {platform.replace("_", " ")}
            </h3>
            <div className="space-y-2 text-sm">
              <MetricRow label="Impressions" value={metrics.impressions.toLocaleString()} />
              <MetricRow label="Clicks" value={metrics.clicks.toLocaleString()} />
              <MetricRow label="CTR" value={`${metrics.ctr}%`} />
              <MetricRow label="Conversions" value={metrics.conversions.toString()} />
              <MetricRow label="Spend" value={`$${metrics.spend.toFixed(2)}`} />
              <MetricRow label="ROAS" value={`${metrics.roas}x`} highlight />
            </div>
          </div>
        ))}
      </div>

      {/* Insights */}
      {data.insights.length > 0 && (
        <div>
          <h3 className="mb-3 text-lg font-medium">Insights</h3>
          <ul className="space-y-2">
            {data.insights.map((insight, i) => (
              <li
                key={i}
                className="rounded-lg border border-gray-800 bg-gray-900 px-4 py-3 text-sm text-gray-300"
              >
                {insight}
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Recommendations */}
      {data.recommendations.length > 0 && (
        <div>
          <h3 className="mb-3 text-lg font-medium">Recommendations</h3>
          <ul className="space-y-2">
            {data.recommendations.map((rec, i) => (
              <li
                key={i}
                className="rounded-lg border border-blue-500/30 bg-blue-500/5 px-4 py-3 text-sm text-gray-300"
              >
                {rec}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}

function MetricRow({
  label,
  value,
  highlight,
}: {
  label: string;
  value: string;
  highlight?: boolean;
}) {
  return (
    <div className="flex justify-between">
      <span className="text-gray-500">{label}</span>
      <span className={highlight ? "font-medium text-green-400" : ""}>
        {value}
      </span>
    </div>
  );
}
