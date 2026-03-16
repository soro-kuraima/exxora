"use client";

import { useEffect, useState } from "react";
import type { CampaignKit, StoryPart } from "@/lib/types";
import { getCampaignKit, buildAssetUrl, ApiError } from "@/lib/api";
import { AssetGallery } from "@/components/asset-gallery";
import { InterleavedContent } from "@/components/interleaved-content";
import { VideoPlayer } from "@/components/video-player";

export function CampaignKitViewer({ projectId }: { projectId: string }) {
  const [kit, setKit] = useState<CampaignKit | null>(null);
  const [storyParts, setStoryParts] = useState<StoryPart[]>([]);
  const [brandName, setBrandName] = useState<string>("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function fetchData() {
      try {
        const data = await getCampaignKit(projectId);
        setKit(data.campaign_kit ?? null);
        setStoryParts(data.story_parts ?? []);
        setBrandName(data.brand_name ?? "");
      } catch (err) {
        if (err instanceof ApiError && err.status === 404) {
          setError("Campaign kit not generated yet. Run the pipeline first.");
        } else {
          setError(err instanceof Error ? err.message : "Failed to load campaign kit");
        }
      } finally {
        setLoading(false);
      }
    }
    fetchData();
  }, [projectId]);

  if (loading) {
    return (
      <div className="space-y-6">
        <div className="h-8 w-48 animate-shimmer rounded" />
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {[1, 2, 3].map((n) => (
            <div key={n} className="aspect-square animate-shimmer rounded-xl" />
          ))}
        </div>
        <div className="h-64 animate-shimmer rounded-xl" />
      </div>
    );
  }

  if (error) {
    return (
      <div
        className="rounded-xl p-6 text-center"
        style={{
          backgroundColor: "color-mix(in srgb, var(--error) 8%, var(--bg-secondary))",
          border: "1px solid color-mix(in srgb, var(--error) 25%, transparent)",
          color: "var(--error)",
        }}
      >
        {error}
      </div>
    );
  }

  if (!kit) {
    return (
      <div
        className="rounded-xl p-8 text-center"
        style={{
          border: "1px solid var(--border-primary)",
          color: "var(--text-muted)",
        }}
      >
        Campaign kit not generated yet. Run the pipeline first.
      </div>
    );
  }

  const allAssets = [...(kit.posts ?? []), ...(kit.ad_creatives ?? [])];

  const videoAsset = (kit.video_ads ?? [])[0] ?? null;
  const videoUrl = videoAsset?.artifact_key
    ? buildAssetUrl(projectId, videoAsset.artifact_key)
    : null;
  const videoScript = videoAsset?.copy ?? null;

  return (
    <div className="space-y-12">
      <section>
        <h2 className="mb-4 text-xl font-semibold">Creative Assets</h2>
        <AssetGallery assets={allAssets} projectId={projectId} />
      </section>

      <section>
        <h2 className="mb-4 text-xl font-semibold">Video Ad</h2>
        <VideoPlayer videoUrl={videoUrl} script={videoScript} brandName={brandName} />
      </section>

      <section>
        <h2 className="mb-4 text-xl font-semibold">Brand Story</h2>
        <InterleavedContent parts={storyParts} projectId={projectId} brandName={brandName} />
      </section>
    </div>
  );
}
