"use client";

import { useEffect, useState } from "react";
import { CampaignDashboard } from "@/components/campaign-dashboard";
import type { PerformanceReport } from "@/lib/types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export function DashboardViewer({ projectId }: { projectId: string }) {
  const [data, setData] = useState<PerformanceReport | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function fetchData() {
      try {
        const res = await fetch(
          `${API_BASE}/api/projects/${projectId}/performance`,
        );
        if (!res.ok) {
          throw new Error(`Failed to fetch performance data: ${res.status}`);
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
        {/* Skeleton KPI cards */}
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-4 xl:grid-cols-7">
          {Array.from({ length: 7 }).map((_, i) => (
            <div
              key={i}
              className="h-20 animate-pulse rounded-lg border border-gray-800 bg-gray-900"
            />
          ))}
        </div>
        {/* Skeleton charts */}
        <div className="grid gap-6 lg:grid-cols-2">
          <div className="h-72 animate-pulse rounded-lg border border-gray-800 bg-gray-900" />
          <div className="h-72 animate-pulse rounded-lg border border-gray-800 bg-gray-900" />
        </div>
        <div className="h-80 animate-pulse rounded-lg border border-gray-800 bg-gray-900" />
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

  return <CampaignDashboard data={data} />;
}
