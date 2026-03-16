"use client";

import { useEffect, useState } from "react";
import { CampaignDashboard } from "@/components/campaign-dashboard";
import { getPerformance, ApiError } from "@/lib/api";
import type { PerformanceReport } from "@/lib/types";

export function DashboardViewer({ projectId }: { projectId: string }) {
  const [data, setData] = useState<PerformanceReport | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function fetchData() {
      try {
        const res = await getPerformance(projectId);
        setData(res.performance_report);
      } catch (err) {
        if (err instanceof ApiError && err.status === 404) {
          setError("Performance data not yet available. Run the pipeline first.");
        } else {
          setError(err instanceof Error ? err.message : "Failed to load performance data");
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
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-4 xl:grid-cols-7">
          {Array.from({ length: 7 }).map((_, i) => (
            <div
              key={i}
              className="h-20 animate-pulse rounded-lg border border-gray-800 bg-gray-900"
            />
          ))}
        </div>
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
