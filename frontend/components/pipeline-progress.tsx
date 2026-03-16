"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { subscribeToProgress } from "@/lib/api";

type StageStatus = "pending" | "running" | "complete" | "error";

interface PipelineStage {
  name: string;
  agent: string;
  status: StageStatus;
  description: string;
  icon: string;
  step?: string;
}

const INITIAL_STAGES: PipelineStage[] = [
  {
    name: "Brand DNA",
    agent: "brand_dna_agent",
    status: "pending",
    description: "Analyzing website content and extracting brand identity",
    icon: "DNA",
  },
  {
    name: "Market Research",
    agent: "market_research_agent",
    status: "pending",
    description: "Researching audience segments and platform strategy",
    icon: "MR",
  },
  {
    name: "Campaign Kit",
    agent: "campaign_kit_agent",
    status: "pending",
    description: "Generating creative assets — posts, images, videos",
    icon: "CK",
  },
  {
    name: "Campaign Launch",
    agent: "campaign_launch_agent",
    status: "pending",
    description: "Launching campaigns across advertising platforms",
    icon: "CL",
  },
  {
    name: "Performance Monitor",
    agent: "campaign_monitor_agent",
    status: "pending",
    description: "Tracking KPIs and generating optimization insights",
    icon: "PM",
  },
];

export function PipelineProgress({ projectId }: { projectId: string }) {
  const [stages, setStages] = useState<PipelineStage[]>(INITIAL_STAGES);
  const [elapsedMs, setElapsedMs] = useState(0);
  const timerRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const hasRunning = stages.some((s) => s.status === "running");

  const handleSSEEvent = useCallback(
    (event: { agent: string; status: string; progress: number; step?: string }) => {
      setStages((prev) =>
        prev.map((stage) => {
          if (stage.agent === event.agent) {
            return {
              ...stage,
              status: event.status as StageStatus,
              step: event.step,
            };
          }
          return stage;
        }),
      );
    },
    [],
  );

  useEffect(() => {
    const unsubscribe = subscribeToProgress(projectId, handleSSEEvent);
    return unsubscribe;
  }, [projectId, handleSSEEvent]);

  useEffect(() => {
    if (hasRunning && !timerRef.current) {
      timerRef.current = setInterval(() => {
        setElapsedMs((prev) => prev + 100);
      }, 100);
    } else if (!hasRunning && timerRef.current) {
      clearInterval(timerRef.current);
      timerRef.current = null;
    }
    return () => {
      if (timerRef.current) clearInterval(timerRef.current);
    };
  }, [hasRunning]);

  const completedCount = stages.filter((s) => s.status === "complete").length;
  const allComplete = completedCount === stages.length;
  const progressPct = (completedCount / stages.length) * 100;

  return (
    <div className="space-y-6">
      {/* Overall progress bar */}
      <div className="rounded-lg border border-gray-800 bg-gray-900 p-4">
        <div className="mb-2 flex items-center justify-between text-sm">
          <span className="text-gray-400">
            {allComplete
              ? "Pipeline complete"
              : hasRunning
                ? "Pipeline running..."
                : "Waiting to start"}
          </span>
          <span className="font-mono text-gray-500">
            {hasRunning && formatElapsed(elapsedMs)}
            {!hasRunning &&
              completedCount > 0 &&
              `${completedCount}/${stages.length} stages`}
          </span>
        </div>
        <div className="h-2 overflow-hidden rounded-full bg-gray-800">
          <div
            className={`h-full rounded-full transition-all duration-700 ease-out ${
              allComplete ? "bg-green-500" : "bg-blue-500"
            }`}
            style={{ width: `${progressPct}%` }}
          />
        </div>
      </div>

      {/* Stages */}
      <div className="relative space-y-0">
        {stages.map((stage, i) => (
          <div key={stage.agent}>
            {/* Connector line */}
            {i > 0 && (
              <div className="flex justify-start pl-[23px]">
                <div
                  className={`h-6 w-0.5 transition-colors duration-500 ${
                    stage.status === "complete" || stage.status === "running"
                      ? "bg-blue-500"
                      : "bg-gray-800"
                  }`}
                />
              </div>
            )}

            {/* Stage card */}
            <div
              className={`rounded-lg border p-4 transition-all duration-500 ${stageCardStyle(stage.status)}`}
            >
              <div className="flex items-start gap-4">
                {/* Step indicator */}
                <StepIndicator
                  index={i}
                  status={stage.status}
                  icon={stage.icon}
                />

                {/* Content */}
                <div className="min-w-0 flex-1">
                  <div className="flex items-center justify-between">
                    <h3 className="font-semibold">{stage.name}</h3>
                    <StatusBadge status={stage.status} />
                  </div>
                  <p className="mt-1 text-sm text-gray-400">
                    {stage.description}
                  </p>
                  {stage.status === "running" && stage.step && (
                    <p className="mt-2 text-xs text-blue-400 animate-pulse">
                      {stage.step}
                    </p>
                  )}
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

function StepIndicator({
  index,
  status,
  icon,
}: {
  index: number;
  status: StageStatus;
  icon: string;
}) {
  if (status === "complete") {
    return (
      <span className="flex h-12 w-12 shrink-0 items-center justify-center rounded-full bg-green-500/20 text-green-400 transition-all duration-500">
        <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
        </svg>
      </span>
    );
  }

  if (status === "running") {
    return (
      <span className="relative flex h-12 w-12 shrink-0 items-center justify-center">
        {/* Pulse ring */}
        <span className="absolute h-12 w-12 animate-ping rounded-full bg-blue-500/20" />
        <span className="relative flex h-12 w-12 items-center justify-center rounded-full bg-blue-500/20 text-xs font-bold text-blue-400">
          {icon}
        </span>
      </span>
    );
  }

  if (status === "error") {
    return (
      <span className="flex h-12 w-12 shrink-0 items-center justify-center rounded-full bg-red-500/20 text-red-400">
        <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
        </svg>
      </span>
    );
  }

  return (
    <span className="flex h-12 w-12 shrink-0 items-center justify-center rounded-full bg-gray-800 text-sm font-medium text-gray-500 transition-all duration-500">
      {index + 1}
    </span>
  );
}

function StatusBadge({ status }: { status: StageStatus }) {
  const config: Record<StageStatus, { bg: string; text: string; label: string }> = {
    pending: { bg: "bg-gray-800", text: "text-gray-500", label: "Pending" },
    running: { bg: "bg-blue-500/20", text: "text-blue-400", label: "Running" },
    complete: { bg: "bg-green-500/20", text: "text-green-400", label: "Complete" },
    error: { bg: "bg-red-500/20", text: "text-red-400", label: "Error" },
  };
  const c = config[status];

  return (
    <span
      className={`rounded-full px-3 py-1 text-xs font-medium ${c.bg} ${c.text}`}
    >
      {c.label}
    </span>
  );
}

function stageCardStyle(status: StageStatus): string {
  switch (status) {
    case "running":
      return "border-blue-500 bg-blue-500/5 shadow-lg shadow-blue-500/10";
    case "complete":
      return "border-green-500/40 bg-green-500/5";
    case "error":
      return "border-red-500/40 bg-red-500/5";
    default:
      return "border-gray-800 bg-gray-900/50";
  }
}

function formatElapsed(ms: number): string {
  const totalSeconds = Math.floor(ms / 1000);
  const minutes = Math.floor(totalSeconds / 60);
  const seconds = totalSeconds % 60;
  return `${minutes}:${seconds.toString().padStart(2, "0")}`;
}
