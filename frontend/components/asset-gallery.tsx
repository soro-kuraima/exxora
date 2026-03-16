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
        className={`flex items-center justify-center bg-gray-800 text-sm text-gray-600 ${className}`}
      >
        Image unavailable
      </div>
    );
  }

  return (
    <div className={`relative ${className}`}>
      {!loaded && (
        <div className="absolute inset-0 animate-pulse bg-gray-800" />
      )}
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
  const [selectedAsset, setSelectedAsset] = useState<CampaignAsset | null>(
    null,
  );
  const [filter, setFilter] = useState<AssetFilter>("all");

  if (assets.length === 0) {
    return (
      <div className="rounded-lg border border-gray-800 p-8 text-center text-gray-500">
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
            className={`rounded-full px-3 py-1 text-sm transition ${
              filter === key
                ? "bg-blue-500/20 text-blue-400"
                : "bg-gray-800 text-gray-400 hover:text-gray-200"
            }`}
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
            className="overflow-hidden rounded-lg border border-gray-800 bg-gray-900 text-left transition hover:border-gray-600"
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
                  <span className="inline-block rounded-full bg-blue-500/20 px-2 py-0.5 text-xs text-blue-400">
                    {asset.platform}
                  </span>
                )}
                <span className="inline-block rounded-full bg-gray-800 px-2 py-0.5 text-xs text-gray-500">
                  {asset.asset_type === "ad_creative"
                    ? "Ad Creative"
                    : "Post"}
                </span>
              </div>
              {asset.title && (
                <p className="text-sm font-medium">{asset.title}</p>
              )}
              {asset.copy && (
                <p className="mt-1 line-clamp-2 text-xs text-gray-400">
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
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 p-4"
          onClick={() => setSelectedAsset(null)}
        >
          <div
            className="max-h-[90vh] w-full max-w-2xl overflow-auto rounded-xl bg-gray-900 p-6"
            onClick={(e) => e.stopPropagation()}
          >
            {selectedAsset.artifact_key && (
              <AssetImage
                artifactKey={selectedAsset.artifact_key}
                projectId={projectId}
                alt={selectedAsset.title || "Asset"}
                className="mb-4 w-full rounded-lg"
              />
            )}

            <div className="mb-3 flex flex-wrap items-center gap-2">
              {selectedAsset.platform && (
                <span className="rounded-full bg-blue-500/20 px-3 py-1 text-xs text-blue-400">
                  {selectedAsset.platform}
                </span>
              )}
              <span className="rounded-full bg-gray-800 px-3 py-1 text-xs text-gray-500">
                {selectedAsset.asset_type === "ad_creative"
                  ? "Ad Creative"
                  : "Post"}
              </span>
            </div>

            {selectedAsset.title && (
              <h3 className="mb-2 text-lg font-semibold">
                {selectedAsset.title}
              </h3>
            )}

            {selectedAsset.copy && (
              <p className="whitespace-pre-wrap text-sm leading-relaxed text-gray-300">
                {selectedAsset.copy}
              </p>
            )}

            {(selectedAsset.hashtags?.length ?? 0) > 0 && (
              <div className="mt-3 flex flex-wrap gap-1.5">
                {selectedAsset.hashtags.map((tag) => (
                  <span
                    key={tag}
                    className="rounded-full bg-gray-800 px-2 py-0.5 text-xs text-gray-400"
                  >
                    {tag.startsWith("#") ? tag : `#${tag}`}
                  </span>
                ))}
              </div>
            )}

            {selectedAsset.cta && (
              <div className="mt-3 inline-block rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium">
                {selectedAsset.cta}
              </div>
            )}

            <div className="mt-4 border-t border-gray-800 pt-3">
              <button
                onClick={() => setSelectedAsset(null)}
                className="rounded-lg bg-gray-800 px-4 py-2 text-sm hover:bg-gray-700"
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
