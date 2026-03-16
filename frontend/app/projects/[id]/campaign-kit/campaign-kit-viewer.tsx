"use client";

import { useEffect, useState } from "react";
import type { CampaignKit, StoryPart } from "@/lib/types";
import { AssetGallery } from "@/components/asset-gallery";
import { InterleavedContent } from "@/components/interleaved-content";
import { VideoPlayer } from "@/components/video-player";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

interface CampaignKitViewerProps {
  projectId: string;
}

export function CampaignKitViewer({ projectId }: CampaignKitViewerProps) {
  const [kit, setKit] = useState<CampaignKit | null>(null);
  const [storyParts, setStoryParts] = useState<StoryPart[]>([]);
  const [brandName, setBrandName] = useState<string>("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function fetchData() {
      try {
        const res = await fetch(
          `${API_BASE}/api/projects/${projectId}/campaign-kit`,
        );
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const data = await res.json();
        setKit(data.campaign_kit ?? null);
        setStoryParts(data.story_parts ?? []);
        setBrandName(data.brand_name ?? "");
      } catch (err) {
        setError(
          err instanceof Error ? err.message : "Failed to load campaign kit",
        );
      } finally {
        setLoading(false);
      }
    }
    fetchData();
  }, [projectId]);

  if (loading) {
    return (
      <div className="space-y-6">
        <div className="h-8 w-48 animate-pulse rounded bg-gray-800" />
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {[1, 2, 3].map((n) => (
            <div
              key={n}
              className="aspect-square animate-pulse rounded-lg bg-gray-800"
            />
          ))}
        </div>
        <div className="h-64 animate-pulse rounded-xl bg-gray-800" />
      </div>
    );
  }

  if (error) {
    return (
      <div className="rounded-lg border border-red-500/20 bg-red-500/5 p-6 text-center text-red-400">
        {error}
      </div>
    );
  }

  if (!kit) {
    return (
      <div className="rounded-lg border border-gray-800 p-8 text-center text-gray-500">
        Campaign kit not generated yet. Run the pipeline first.
      </div>
    );
  }

  const allAssets = [...kit.posts, ...kit.ad_creatives];

  const videoAsset = kit.video_ads[0] ?? null;
  const videoUrl = videoAsset?.artifact_key
    ? `${API_BASE}/api/assets/${projectId}/${videoAsset.artifact_key}`
    : null;
  const videoScript = videoAsset?.copy ?? null;

  return (
    <div className="space-y-12">
      {/* Social Posts & Ad Creatives */}
      <section>
        <h2 className="mb-4 text-xl font-semibold">Creative Assets</h2>
        <AssetGallery assets={allAssets} projectId={projectId} />
      </section>

      {/* Video Ad */}
      <section>
        <h2 className="mb-4 text-xl font-semibold">Video Ad</h2>
        <VideoPlayer
          videoUrl={videoUrl}
          script={videoScript}
          brandName={brandName}
        />
      </section>

      {/* Brand Story */}
      <section>
        <h2 className="mb-4 text-xl font-semibold">Brand Story</h2>
        <InterleavedContent
          parts={storyParts}
          projectId={projectId}
          brandName={brandName}
        />
      </section>
    </div>
  );
}
