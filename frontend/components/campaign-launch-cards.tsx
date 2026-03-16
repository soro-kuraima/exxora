"use client";

import type { LaunchResults, LaunchedCampaign } from "@/lib/types";

const PLATFORM_CONFIG: Record<
  string,
  { label: string; color: string; bgClass: string; borderClass: string; icon: string }
> = {
  google_ads: {
    label: "Google Ads",
    color: "#4285F4",
    bgClass: "bg-[#4285F4]/10",
    borderClass: "border-[#4285F4]/40",
    icon: "G",
  },
  meta: {
    label: "Meta",
    color: "#0668E1",
    bgClass: "bg-[#0668E1]/10",
    borderClass: "border-[#0668E1]/40",
    icon: "M",
  },
  linkedin: {
    label: "LinkedIn",
    color: "#0A66C2",
    bgClass: "bg-[#0A66C2]/10",
    borderClass: "border-[#0A66C2]/40",
    icon: "in",
  },
  x: {
    label: "X (Twitter)",
    color: "#EFEFEF",
    bgClass: "bg-white/5",
    borderClass: "border-white/20",
    icon: "X",
  },
};

export function CampaignLaunchCards({
  data,
}: {
  data: LaunchResults | null;
}) {
  if (!data) {
    return (
      <div className="rounded-lg border border-gray-800 p-8 text-center text-gray-500">
        Campaign launch data not available yet.
      </div>
    );
  }

  const hasErrors = (data.errors?.length ?? 0) > 0;

  return (
    <div className="space-y-6">
      {/* Summary bar */}
      <div className="flex items-center gap-4 rounded-lg border border-gray-800 bg-gray-900 p-4">
        <div className="flex items-center gap-2">
          <span className="flex h-8 w-8 items-center justify-center rounded-full bg-green-500/20 text-sm text-green-400">
            {data.campaigns.length}
          </span>
          <span className="text-sm text-gray-400">Campaigns Launched</span>
        </div>
        {hasErrors && (
          <div className="flex items-center gap-2">
            <span className="flex h-8 w-8 items-center justify-center rounded-full bg-red-500/20 text-sm text-red-400">
              {data.errors.length}
            </span>
            <span className="text-sm text-gray-400">Errors</span>
          </div>
        )}
        {data.campaigns.some((c) => c.is_mock) && (
          <span className="ml-auto rounded-full bg-yellow-500/10 px-3 py-1 text-xs text-yellow-400">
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
          <h3 className="text-sm font-semibold text-red-400">Errors</h3>
          {data.errors.map((err, i) => (
            <div
              key={i}
              className="rounded-lg border border-red-500/30 bg-red-500/5 px-4 py-3 text-sm text-red-300"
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
    bgClass: "bg-gray-500/10",
    borderClass: "border-gray-500/40",
    icon: "?",
  };

  return (
    <div
      className={`rounded-lg border p-5 transition-all hover:shadow-lg ${config.borderClass} ${config.bgClass}`}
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
              <p className="text-xs text-gray-500">
                API {campaign.api_version}
              </p>
            )}
          </div>
        </div>
        <CampaignStatusBadge
          status={campaign.status}
          isMock={campaign.is_mock}
        />
      </div>

      {/* Campaign details */}
      <div className="space-y-3 text-sm">
        {campaign.campaign_name && (
          <div>
            <p className="text-xs text-gray-500">Campaign Name</p>
            <p className="truncate text-gray-300">{campaign.campaign_name}</p>
          </div>
        )}

        <div>
          <p className="text-xs text-gray-500">Campaign ID</p>
          <p className="font-mono text-xs text-gray-400">
            {campaign.campaign_id}
          </p>
        </div>

        {campaign.budget != null && (
          <div>
            <p className="text-xs text-gray-500">Daily Budget</p>
            <p className="text-gray-300">
              ${campaign.budget.toFixed(2)}/day
            </p>
          </div>
        )}

        {/* Resources created */}
        {campaign.resources_created &&
          (Object.keys(campaign.resources_created ?? {}).length) > 0 && (
            <div>
              <p className="mb-1 text-xs text-gray-500">Resources Created</p>
              <div className="space-y-1">
                {Object.entries(campaign.resources_created).map(
                  ([key, value]) => (
                    <div
                      key={key}
                      className="flex items-center justify-between text-xs"
                    >
                      <span className="capitalize text-gray-500">
                        {key.replace(/_/g, " ")}
                      </span>
                      <span className="max-w-[140px] truncate font-mono text-gray-400">
                        {typeof value === "number"
                          ? value
                          : String(value)}
                      </span>
                    </div>
                  ),
                )}
              </div>
            </div>
          )}

        {/* Targeting summary */}
        {campaign.targeting &&
          (Object.keys(campaign.targeting ?? {}).length) > 0 && (
            <div>
              <p className="mb-1 text-xs text-gray-500">Targeting</p>
              <div className="flex flex-wrap gap-1">
                {Object.entries(campaign.targeting)
                  .slice(0, 3)
                  .map(([key, value]) => (
                    <span
                      key={key}
                      className="rounded bg-gray-800 px-2 py-0.5 text-xs text-gray-400"
                    >
                      {key}: {Array.isArray(value) ? value.join(", ") : String(value)}
                    </span>
                  ))}
              </div>
            </div>
          )}

        {/* Settings preview */}
        {campaign.settings &&
          (Object.keys(campaign.settings ?? {}).length) > 0 && (
            <SettingsPreview settings={campaign.settings} />
          )}
      </div>
    </div>
  );
}

function SettingsPreview({ settings }: { settings: Record<string, unknown> }) {
  const displayKeys = [
    "channel_type",
    "status",
    "start_date",
    "end_date",
    "landing_url",
  ];
  const entries = Object.entries(settings).filter(([key]) =>
    displayKeys.includes(key),
  );

  if (entries.length === 0) return null;

  return (
    <div>
      <p className="mb-1 text-xs text-gray-500">Settings</p>
      <div className="space-y-1">
        {entries.map(([key, value]) => (
          <div key={key} className="flex items-center justify-between text-xs">
            <span className="capitalize text-gray-500">
              {key.replace(/_/g, " ")}
            </span>
            <span className="max-w-[140px] truncate text-gray-400">
              {String(value)}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}

function CampaignStatusBadge({
  status,
  isMock,
}: {
  status: string;
  isMock: boolean;
}) {
  if (isMock) {
    return (
      <span className="rounded-full bg-yellow-500/10 px-2.5 py-1 text-xs font-medium text-yellow-400">
        Simulated
      </span>
    );
  }

  const styles: Record<string, string> = {
    active: "bg-green-500/20 text-green-400",
    paused: "bg-yellow-500/20 text-yellow-400",
    draft: "bg-gray-700 text-gray-400",
    error: "bg-red-500/20 text-red-400",
  };

  return (
    <span
      className={`rounded-full px-2.5 py-1 text-xs font-medium ${styles[status.toLowerCase()] ?? styles.draft}`}
    >
      {status}
    </span>
  );
}
