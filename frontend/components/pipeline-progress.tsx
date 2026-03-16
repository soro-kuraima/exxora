"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { retryFromStage, subscribeToProgress } from "@/lib/api";

type StageStatus = "pending" | "running" | "complete" | "error";

interface PipelineStage {
  name: string;
  agent: string;
  stageKey: string;
  status: StageStatus;
  description: string;
  icon: string;
  step?: string;
}

const INITIAL_STAGES: PipelineStage[] = [
  {
    name: "Brand DNA",
    agent: "brand_dna_agent",
    stageKey: "brand_dna",
    status: "pending",
    description: "Analyzing website content and extracting brand identity",
    icon: "DNA",
  },
  {
    name: "Market Research",
    agent: "market_research_agent",
    stageKey: "market_research",
    status: "pending",
    description: "Researching audience segments and platform strategy",
    icon: "MR",
  },
  {
    name: "Campaign Kit",
    agent: "campaign_kit_agent",
    stageKey: "campaign_kit",
    status: "pending",
    description: "Generating creative assets — posts, images, videos",
    icon: "CK",
  },
  {
    name: "Campaign Launch",
    agent: "campaign_launch_agent",
    stageKey: "campaign_launch",
    status: "pending",
    description: "Launching campaigns across advertising platforms",
    icon: "CL",
  },
  {
    name: "Performance Monitor",
    agent: "campaign_monitor_agent",
    stageKey: "campaign_monitor",
    status: "pending",
    description: "Tracking KPIs and generating optimization insights",
    icon: "PM",
  },
];

export function PipelineProgress({ projectId }: { projectId: string }) {
  const [stages, setStages] = useState<PipelineStage[]>(INITIAL_STAGES);
  const [elapsedMs, setElapsedMs] = useState(0);
  const [retrying, setRetrying] = useState(false);
  const timerRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const unsubRef = useRef<(() => void) | null>(null);

  const hasRunning = stages.some((s) => s.status === "running");
  const hasError = stages.some((s) => s.status === "error");

  const handleSSEEvent = useCallback(
    (event: { agent: string; status: string; progress: number; step?: string }) => {
      // Map backend stage names to frontend agent names
      const stageNameToAgent: Record<string, string> = {
        brand_dna: "brand_dna_agent",
        market_research: "market_research_agent",
        campaign_kit: "campaign_kit_agent",
        campaign_launch: "campaign_launch_agent",
        campaign_monitor: "campaign_monitor_agent",
      };

      const agentName = stageNameToAgent[event.agent] ?? event.agent;

      setStages((prev) =>
        prev.map((stage) => {
          if (stage.agent === agentName) {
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

  // Subscribe to SSE
  const subscribe = useCallback(() => {
    unsubRef.current?.();
    unsubRef.current = subscribeToProgress(projectId, handleSSEEvent);
  }, [projectId, handleSSEEvent]);

  useEffect(() => {
    subscribe();
    return () => unsubRef.current?.();
  }, [subscribe]);

  // Timer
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

  const handleRetry = useCallback(
    async (stageKey: string) => {
      setRetrying(true);
      try {
        // Reset the errored stage and all stages after it to pending
        setStages((prev) => {
          const idx = prev.findIndex((s) => s.stageKey === stageKey);
          return prev.map((s, i) =>
            i >= idx ? { ...s, status: "pending" as StageStatus, step: undefined } : s,
          );
        });

        await retryFromStage(projectId, stageKey);

        // Re-subscribe to SSE for the new run
        setElapsedMs(0);
        subscribe();
      } catch {
        // Restore error state if retry request failed
        setStages((prev) =>
          prev.map((s) =>
            s.stageKey === stageKey ? { ...s, status: "error" as StageStatus } : s,
          ),
        );
      } finally {
        setRetrying(false);
      }
    },
    [projectId, subscribe],
  );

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
              : hasError
                ? "Pipeline failed"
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
              allComplete
                ? "bg-green-500"
                : hasError
                  ? "bg-red-500"
                  : "bg-blue-500"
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
                    <div className="flex items-center gap-2">
                      <StatusBadge status={stage.status} />
                    </div>
                  </div>
                  <p className="mt-1 text-sm text-gray-400">
                    {stage.description}
                  </p>
                  {stage.status === "running" && stage.step && (
                    <p className="mt-2 text-xs text-blue-400 animate-pulse">
                      {stage.step}
                    </p>
                  )}
                  {stage.status === "error" && (
                    <div className="mt-3 flex items-center gap-3">
                      <p className="text-xs text-red-400">
                        Stage failed — likely due to rate limits
                      </p>
                      <button
                        onClick={() => handleRetry(stage.stageKey)}
                        disabled={retrying}
                        className="shrink-0 rounded-md bg-red-500/20 px-3 py-1.5 text-xs font-medium text-red-300 transition-colors hover:bg-red-500/30 disabled:opacity-50"
                      >
                        {retrying ? "Retrying..." : "Retry from here"}
                      </button>
                    </div>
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
