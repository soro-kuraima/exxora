"use client";

import { useEffect, useState } from "react";
import { CampaignLaunchCards } from "@/components/campaign-launch-cards";
import type { LaunchResults } from "@/lib/types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export function LaunchViewer({ projectId }: { projectId: string }) {
  const [data, setData] = useState<LaunchResults | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function fetchData() {
      try {
        const res = await fetch(
          `${API_BASE}/api/projects/${projectId}/campaigns`,
        );
        if (!res.ok) {
          throw new Error(`Failed to fetch launch data: ${res.status}`);
        }
        const json = await res.json();
        setData(json);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Unknown error");
      } finally {
        setLoading(false);
      }
    }
    fetchData();
  }, [projectId]);

  if (loading) {
    return (
      <div className="space-y-4">
        {/* Skeleton summary bar */}
        <div className="h-16 animate-pulse rounded-lg border border-gray-800 bg-gray-900" />
        {/* Skeleton platform cards */}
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
