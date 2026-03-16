"use client";

import { useEffect, useState } from "react";
import { CampaignLaunchCards } from "@/components/campaign-launch-cards";
import { getCampaigns, ApiError } from "@/lib/api";
import type { LaunchResults } from "@/lib/types";

export function LaunchViewer({ projectId }: { projectId: string }) {
  const [data, setData] = useState<LaunchResults | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function fetchData() {
      try {
        const res = await getCampaigns(projectId);
        setData(res.launch_results);
      } catch (err) {
        if (err instanceof ApiError && err.status === 404) {
          setError("Launch results not yet available. Run the pipeline first.");
        } else {
          setError(err instanceof Error ? err.message : "Failed to load launch data");
        }
      } finally {
        setLoading(false);
      }
    }
    fetchData();
  }, [projectId]);

  if (loading) {
    return (
      <div className="space-y-4">
        <div className="h-16 animate-pulse rounded-lg border border-gray-800 bg-gray-900" />
        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
          {Array.from({ length: 4 }).map((_, i) => (
            <div
              key={i}
              className="h-64 animate-pulse rounded-lg border border-gray-800 bg-gray-900"
            />
          ))}
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="rounded-lg border border-red-500/30 bg-red-500/5 p-6 text-center text-red-400">
        {error}
      </div>
    );
  }

  return <CampaignLaunchCards data={data} />;
}
