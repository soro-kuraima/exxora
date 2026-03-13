"use client";

import { useState } from "react";

interface PipelineStage {
  name: string;
  agent: string;
  status: "pending" | "running" | "complete" | "error";
  description: string;
}

const STAGES: PipelineStage[] = [
  {
    name: "Brand DNA",
    agent: "brand_dna_agent",
    status: "pending",
    description: "Analyzing website content and extracting brand identity",
  },
  {
    name: "Market Research",
    agent: "market_research_agent",
    status: "pending",
    description: "Researching audience segments and platform strategy",
  },
  {
    name: "Campaign Kit",
    agent: "campaign_kit_agent",
    status: "pending",
    description: "Generating creative assets with AI — posts, images, videos",
  },
  {
    name: "Campaign Launch",
    agent: "campaign_launch_agent",
    status: "pending",
    description: "Launching campaigns across advertising platforms",
  },
  {
    name: "Performance Monitor",
    agent: "campaign_monitor_agent",
    status: "pending",
    description: "Tracking KPIs and generating optimization insights",
  },
];

export function PipelineProgress({ projectId }: { projectId: string }) {
  const [stages] = useState<PipelineStage[]>(STAGES);

  // SSE connection will be wired in Phase 4 (Task 4.2.1)

  return (
    <div className="space-y-4">
      {stages.map((stage, i) => (
        <div
          key={stage.agent}
          className={`rounded-lg border p-4 ${
            stage.status === "running"
              ? "border-blue-500 bg-blue-500/10"
              : stage.status === "complete"
                ? "border-green-500/50 bg-green-500/5"
                : stage.status === "error"
                  ? "border-red-500/50 bg-red-500/5"
                  : "border-gray-800 bg-gray-900"
          }`}
        >
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <span className="flex h-8 w-8 items-center justify-center rounded-full bg-gray-800 text-sm font-medium">
                {i + 1}
              </span>
              <div>
                <h3 className="font-medium">{stage.name}</h3>
                <p className="text-sm text-gray-400">{stage.description}</p>
              </div>
            </div>
            <StatusBadge status={stage.status} />
          </div>
        </div>
      ))}
    </div>
  );
}

function StatusBadge({ status }: { status: PipelineStage["status"] }) {
  const styles = {
    pending: "bg-gray-800 text-gray-400",
    running: "bg-blue-500/20 text-blue-400",
    complete: "bg-green-500/20 text-green-400",
    error: "bg-red-500/20 text-red-400",
  };

  return (
    <span className={`rounded-full px-3 py-1 text-xs font-medium ${styles[status]}`}>
      {status}
    </span>
  );
}
