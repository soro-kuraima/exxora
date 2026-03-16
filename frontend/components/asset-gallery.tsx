"use client";

import { useState } from "react";
import type { CampaignAsset } from "@/lib/types";

type AssetFilter = "all" | "post" | "ad_creative";

interface AssetGalleryProps {
  assets: CampaignAsset[];
  projectId: string;
}

const FILTER_LABELS: Record<AssetFilter, string> = {
  all: "All",
  post: "Social Posts",
  ad_creative: "Ad Creatives",
};

function AssetImage({
  artifactKey,
  projectId,
  alt,
  className,
}: {
  artifactKey: string;
  projectId: string;
  alt: string;
  className?: string;
}) {
  const [loaded, setLoaded] = useState(false);
  const [error, setError] = useState(false);
  const apiBase = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

  if (error) {
    return (
      <div
        className={`flex items-center justify-center text-sm ${className}`}
        style={{ backgroundColor: "var(--bg-tertiary)", color: "var(--text-muted)" }}
      >
        Image unavailable
      </div>
    );
  }

  return (
    <div className={`relative ${className}`}>
      {!loaded && <div className="absolute inset-0 animate-shimmer" />}
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img
        src={`${apiBase}/api/assets/${projectId}/${artifactKey}`}
        alt={alt}
        className={`h-full w-full object-cover transition-opacity duration-300 ${loaded ? "opacity-100" : "opacity-0"}`}
        onLoad={() => setLoaded(true)}
        onError={() => setError(true)}
      />
    </div>
  );
}

export function AssetGallery({ assets, projectId }: AssetGalleryProps) {
  const [selectedAsset, setSelectedAsset] = useState<CampaignAsset | null>(null);
  const [filter, setFilter] = useState<AssetFilter>("all");

  if (assets.length === 0) {
    return (
      <div
        className="rounded-xl p-8 text-center"
        style={{
          border: "1px solid var(--border-primary)",
          color: "var(--text-muted)",
        }}
      >
        No campaign assets generated yet.
      </div>
    );
  }

  const filtered =
    filter === "all"
      ? assets
      : assets.filter((a) => a.asset_type === filter);

  return (
    <>
      {/* Filter tabs */}
      <div className="mb-4 flex gap-2">
        {(Object.keys(FILTER_LABELS) as AssetFilter[]).map((key) => (
          <button
            key={key}
            onClick={() => setFilter(key)}
            className="rounded-full px-3 py-1 text-sm transition"
            style={{
              backgroundColor: filter === key ? "var(--accent-glow-strong)" : "var(--bg-tertiary)",
              color: filter === key ? "var(--accent-primary)" : "var(--text-muted)",
            }}
          >
            {FILTER_LABELS[key]}
          </button>
        ))}
      </div>

      {/* Grid */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {filtered.map((asset, i) => (
          <button
            key={i}
            onClick={() => setSelectedAsset(asset)}
            className="overflow-hidden rounded-xl text-left transition-all duration-300 hover:scale-[1.02]"
            style={{
              backgroundColor: "var(--bg-secondary)",
              border: "1px solid var(--border-primary)",
            }}
          >
            {asset.artifact_key && (
              <AssetImage
                artifactKey={asset.artifact_key}
                projectId={projectId}
                alt={asset.title || `Asset ${i + 1}`}
                className="aspect-square w-full"
              />
            )}
            <div className="p-3">
              <div className="mb-1 flex flex-wrap items-center gap-1.5">
                {asset.platform && (
                  <span
                    className="inline-block rounded-full px-2 py-0.5 text-xs"
                    style={{
                      backgroundColor: "var(--accent-glow-strong)",
                      color: "var(--accent-primary)",
                    }}
                  >
                    {asset.platform}
                  </span>
                )}
                <span
                  className="inline-block rounded-full px-2 py-0.5 text-xs"
                  style={{
                    backgroundColor: "var(--bg-tertiary)",
                    color: "var(--text-muted)",
                  }}
                >
                  {asset.asset_type === "ad_creative" ? "Ad Creative" : "Post"}
                </span>
              </div>
              {asset.title && <p className="text-sm font-medium">{asset.title}</p>}
              {asset.copy && (
                <p className="mt-1 line-clamp-2 text-xs" style={{ color: "var(--text-muted)" }}>
                  {asset.copy}
                </p>
              )}
            </div>
          </button>
        ))}
      </div>

      {/* Modal */}
      {selectedAsset && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center p-4"
          style={{ backgroundColor: "rgba(0,0,0,0.8)" }}
          onClick={() => setSelectedAsset(null)}
        >
          <div
            className="max-h-[90vh] w-full max-w-2xl overflow-auto rounded-2xl p-6"
            style={{ backgroundColor: "var(--bg-secondary)" }}
            onClick={(e) => e.stopPropagation()}
          >
            {selectedAsset.artifact_key && (
              <AssetImage
                artifactKey={selectedAsset.artifact_key}
                projectId={projectId}
                alt={selectedAsset.title || "Asset"}
                className="mb-4 w-full rounded-xl"
              />
            )}

            <div className="mb-3 flex flex-wrap items-center gap-2">
              {selectedAsset.platform && (
                <span
                  className="rounded-full px-3 py-1 text-xs"
                  style={{
                    backgroundColor: "var(--accent-glow-strong)",
                    color: "var(--accent-primary)",
                  }}
                >
                  {selectedAsset.platform}
                </span>
              )}
              <span
                className="rounded-full px-3 py-1 text-xs"
                style={{
                  backgroundColor: "var(--bg-tertiary)",
                  color: "var(--text-muted)",
                }}
              >
                {selectedAsset.asset_type === "ad_creative" ? "Ad Creative" : "Post"}
              </span>
            </div>

            {selectedAsset.title && (
              <h3 className="mb-2 text-lg font-semibold">{selectedAsset.title}</h3>
            )}

            {selectedAsset.copy && (
              <p
                className="whitespace-pre-wrap text-sm leading-relaxed"
                style={{ color: "var(--text-secondary)" }}
              >
                {selectedAsset.copy}
              </p>
            )}

            {(selectedAsset.hashtags?.length ?? 0) > 0 && (
              <div className="mt-3 flex flex-wrap gap-1.5">
                {selectedAsset.hashtags.map((tag) => (
                  <span
                    key={tag}
                    className="rounded-full px-2 py-0.5 text-xs"
                    style={{
                      backgroundColor: "var(--bg-tertiary)",
                      color: "var(--text-muted)",
                    }}
                  >
                    {tag.startsWith("#") ? tag : `#${tag}`}
                  </span>
                ))}
              </div>
            )}

            {selectedAsset.cta && (
              <div
                className="mt-3 inline-block rounded-lg px-4 py-2 text-sm font-medium"
                style={{
                  backgroundColor: "var(--accent-primary)",
                  color: "var(--bg-primary)",
                }}
              >
                {selectedAsset.cta}
              </div>
            )}

            <div className="mt-4 pt-3" style={{ borderTop: "1px solid var(--border-primary)" }}>
              <button
                onClick={() => setSelectedAsset(null)}
                className="rounded-lg px-4 py-2 text-sm transition-colors"
                style={{
                  backgroundColor: "var(--bg-tertiary)",
                  color: "var(--text-secondary)",
                }}
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
