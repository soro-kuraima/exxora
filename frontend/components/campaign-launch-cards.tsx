"use client";

import type { LaunchResults, LaunchedCampaign } from "@/lib/types";

const PLATFORM_CONFIG: Record<
  string,
  { label: string; color: string; icon: string }
> = {
  google_ads: { label: "Google Ads", color: "#4285F4", icon: "G" },
  meta: { label: "Meta", color: "#0668E1", icon: "M" },
  linkedin: { label: "LinkedIn", color: "#0A66C2", icon: "in" },
  x: { label: "X (Twitter)", color: "#EFEFEF", icon: "X" },
};

export function CampaignLaunchCards({ data }: { data: LaunchResults | null }) {
  if (!data) {
    return (
      <div
        className="rounded-xl p-8 text-center"
        style={{
          border: "1px solid var(--border-primary)",
          color: "var(--text-muted)",
        }}
      >
        Campaign launch data not available yet.
      </div>
    );
  }

  const hasErrors = (data.errors?.length ?? 0) > 0;

  return (
    <div className="space-y-6">
      {/* Summary bar */}
      <div
        className="flex items-center gap-4 rounded-xl p-4"
        style={{
          backgroundColor: "var(--bg-secondary)",
          border: "1px solid var(--border-primary)",
        }}
      >
        <div className="flex items-center gap-2">
          <span
            className="flex h-8 w-8 items-center justify-center rounded-full text-sm"
            style={{
              backgroundColor: "color-mix(in srgb, var(--success) 15%, transparent)",
              color: "var(--success)",
            }}
          >
            {data.campaigns.length}
          </span>
          <span className="text-sm" style={{ color: "var(--text-muted)" }}>
            Campaigns Launched
          </span>
        </div>
        {hasErrors && (
          <div className="flex items-center gap-2">
            <span
              className="flex h-8 w-8 items-center justify-center rounded-full text-sm"
              style={{
                backgroundColor: "color-mix(in srgb, var(--error) 15%, transparent)",
                color: "var(--error)",
              }}
            >
              {data.errors.length}
            </span>
            <span className="text-sm" style={{ color: "var(--text-muted)" }}>
              Errors
            </span>
          </div>
        )}
        {data.campaigns.some((c) => c.is_mock) && (
          <span
            className="ml-auto rounded-full px-3 py-1 text-xs"
            style={{
              backgroundColor: "color-mix(in srgb, var(--warning) 15%, transparent)",
              color: "var(--warning)",
            }}
          >
            Simulation Mode
          </span>
        )}
      </div>

      {/* Platform cards */}
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {data.campaigns.map((campaign) => (
          <PlatformCard key={campaign.campaign_id} campaign={campaign} />
        ))}
      </div>

      {/* Errors */}
      {hasErrors && (
        <div className="space-y-2">
          <h3 className="text-sm font-semibold" style={{ color: "var(--error)" }}>
            Errors
          </h3>
          {data.errors.map((err, i) => (
            <div
              key={i}
              className="rounded-xl px-4 py-3 text-sm"
              style={{
                backgroundColor: "color-mix(in srgb, var(--error) 8%, var(--bg-secondary))",
                border: "1px solid color-mix(in srgb, var(--error) 25%, transparent)",
                color: "var(--error)",
              }}
            >
              {err}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

function PlatformCard({ campaign }: { campaign: LaunchedCampaign }) {
  const config = PLATFORM_CONFIG[campaign.platform] ?? {
    label: campaign.platform,
    color: "#6B7280",
    icon: "?",
  };

  return (
    <div
      className="rounded-xl p-5 transition-all duration-300 hover:scale-[1.01]"
      style={{
        backgroundColor: "var(--bg-secondary)",
        border: "1px solid var(--border-primary)",
        borderTopColor: config.color,
        borderTopWidth: 3,
      }}
    >
      {/* Header */}
      <div className="mb-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <span
            className="flex h-10 w-10 items-center justify-center rounded-lg text-sm font-bold"
            style={{ backgroundColor: `${config.color}20`, color: config.color }}
          >
            {config.icon}
          </span>
          <div>
            <h3 className="font-semibold" style={{ color: config.color }}>
              {config.label}
            </h3>
            {campaign.api_version && (
              <p className="text-xs" style={{ color: "var(--text-muted)" }}>
                API {campaign.api_version}
              </p>
            )}
          </div>
        </div>
        <CampaignStatusBadge status={campaign.status} isMock={campaign.is_mock} />
      </div>

      {/* Campaign details */}
      <div className="space-y-3 text-sm">
        {campaign.campaign_name && (
          <div>
            <p className="text-xs" style={{ color: "var(--text-muted)" }}>Campaign Name</p>
            <p className="truncate" style={{ color: "var(--text-secondary)" }}>
              {campaign.campaign_name}
            </p>
          </div>
        )}

        <div>
          <p className="text-xs" style={{ color: "var(--text-muted)" }}>Campaign ID</p>
          <p className="font-mono text-xs" style={{ color: "var(--text-muted)" }}>
            {campaign.campaign_id}
          </p>
        </div>

        {campaign.budget != null && (
          <div>
            <p className="text-xs" style={{ color: "var(--text-muted)" }}>Daily Budget</p>
            <p style={{ color: "var(--text-secondary)" }}>
              ${campaign.budget.toFixed(2)}/day
            </p>
          </div>
        )}

        {campaign.resources_created &&
          Object.keys(campaign.resources_created).length > 0 && (
            <div>
              <p className="mb-1 text-xs" style={{ color: "var(--text-muted)" }}>
                Resources Created
              </p>
              <div className="space-y-1">
                {Object.entries(campaign.resources_created).map(([key, value]) => (
                  <div key={key} className="flex items-center justify-between text-xs">
                    <span className="capitalize" style={{ color: "var(--text-muted)" }}>
                      {key.replace(/_/g, " ")}
                    </span>
                    <span className="max-w-[140px] truncate font-mono" style={{ color: "var(--text-muted)" }}>
                      {typeof value === "number" ? value : String(value)}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}

        {campaign.targeting && Object.keys(campaign.targeting).length > 0 && (
          <div>
            <p className="mb-1 text-xs" style={{ color: "var(--text-muted)" }}>Targeting</p>
            <div className="flex flex-wrap gap-1">
              {Object.entries(campaign.targeting)
                .slice(0, 3)
                .map(([key, value]) => (
                  <span
                    key={key}
                    className="rounded px-2 py-0.5 text-xs"
                    style={{
                      backgroundColor: "var(--bg-tertiary)",
                      color: "var(--text-muted)",
                    }}
                  >
                    {key}: {Array.isArray(value) ? value.join(", ") : String(value)}
                  </span>
                ))}
            </div>
          </div>
        )}

        {campaign.settings && Object.keys(campaign.settings).length > 0 && (
          <SettingsPreview settings={campaign.settings} />
        )}
      </div>
    </div>
  );
}

function SettingsPreview({ settings }: { settings: Record<string, unknown> }) {
  const displayKeys = ["channel_type", "status", "start_date", "end_date", "landing_url"];
  const entries = Object.entries(settings).filter(([key]) => displayKeys.includes(key));
  if (entries.length === 0) return null;

  return (
    <div>
      <p className="mb-1 text-xs" style={{ color: "var(--text-muted)" }}>Settings</p>
      <div className="space-y-1">
        {entries.map(([key, value]) => (
          <div key={key} className="flex items-center justify-between text-xs">
            <span className="capitalize" style={{ color: "var(--text-muted)" }}>
              {key.replace(/_/g, " ")}
            </span>
            <span className="max-w-[140px] truncate" style={{ color: "var(--text-muted)" }}>
              {String(value)}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}

function CampaignStatusBadge({ status, isMock }: { status: string; isMock: boolean }) {
  if (isMock) {
    return (
      <span
        className="rounded-full px-2.5 py-1 text-xs font-medium"
        style={{
          backgroundColor: "color-mix(in srgb, var(--warning) 15%, transparent)",
          color: "var(--warning)",
        }}
      >
        Simulated
      </span>
    );
  }

  const colorMap: Record<string, string> = {
    active: "var(--success)",
    paused: "var(--warning)",
    draft: "var(--text-muted)",
    error: "var(--error)",
  };
  const color = colorMap[status.toLowerCase()] ?? colorMap.draft;

  return (
    <span
      className="rounded-full px-2.5 py-1 text-xs font-medium"
      style={{
        backgroundColor: `color-mix(in srgb, ${color} 15%, transparent)`,
        color,
      }}
    >
      {status}
    </span>
  );
}
