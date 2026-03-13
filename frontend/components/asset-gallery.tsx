"use client";

import { useState } from "react";

interface Asset {
  type: string;
  platform: string | null;
  title: string | null;
  copy: string | null;
  artifact_key: string | null;
}

interface AssetGalleryProps {
  assets: Asset[];
  projectId: string;
}

export function AssetGallery({ assets, projectId }: AssetGalleryProps) {
  const [selectedAsset, setSelectedAsset] = useState<Asset | null>(null);

  if (assets.length === 0) {
    return (
      <div className="rounded-lg border border-gray-800 p-8 text-center text-gray-500">
        No campaign assets generated yet.
      </div>
    );
  }

  const apiBase =
    process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

  return (
    <>
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {assets.map((asset, i) => (
          <button
            key={i}
            onClick={() => setSelectedAsset(asset)}
            className="overflow-hidden rounded-lg border border-gray-800 bg-gray-900 text-left transition hover:border-gray-600"
          >
            {asset.artifact_key && (
              /* eslint-disable-next-line @next/next/no-img-element */
              <img
                src={`${apiBase}/api/assets/${projectId}/${asset.artifact_key}`}
                alt={asset.title || `Asset ${i + 1}`}
                className="aspect-square w-full object-cover"
              />
            )}
            <div className="p-3">
              {asset.platform && (
                <span className="mb-1 inline-block rounded-full bg-gray-800 px-2 py-0.5 text-xs text-gray-400">
                  {asset.platform}
                </span>
              )}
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

      {selectedAsset && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 p-4"
          onClick={() => setSelectedAsset(null)}
        >
          <div
            className="max-h-[90vh] max-w-2xl overflow-auto rounded-xl bg-gray-900 p-6"
            onClick={(e) => e.stopPropagation()}
          >
            {selectedAsset.artifact_key && (
              /* eslint-disable-next-line @next/next/no-img-element */
              <img
                src={`${apiBase}/api/assets/${projectId}/${selectedAsset.artifact_key}`}
                alt={selectedAsset.title || "Asset"}
                className="mb-4 w-full rounded-lg"
              />
            )}
            {selectedAsset.platform && (
              <span className="mb-2 inline-block rounded-full bg-blue-500/20 px-3 py-1 text-xs text-blue-400">
                {selectedAsset.platform}
              </span>
            )}
            {selectedAsset.copy && (
              <p className="mt-2 whitespace-pre-wrap text-sm text-gray-300">
                {selectedAsset.copy}
              </p>
            )}
            <button
              onClick={() => setSelectedAsset(null)}
              className="mt-4 rounded-lg bg-gray-800 px-4 py-2 text-sm hover:bg-gray-700"
            >
              Close
            </button>
          </div>
        </div>
      )}
    </>
  );
}
