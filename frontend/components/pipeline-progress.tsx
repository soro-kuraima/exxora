"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { retryFromStage, subscribeToProgress } from "@/lib/api";
import { usePipelineState } from "@/lib/pipeline-context";

type StageStatus = "pending" | "running" | "complete" | "error";

interface PipelineStage {
  name: string;
  agent: string;
  stageKey: "brand_dna" | "market_research" | "campaign_kit" | "campaign_launch" | "campaign_monitor";
  status: StageStatus;
  description: string;
  icon: string;
  step?: string;
}

const INITIAL_STAGES: PipelineStage[] = [
  {
    name: "Brand Analysis",
    agent: "brand_dna_agent",
    stageKey: "brand_dna",
    status: "pending",
    description: "Analyzing your website and extracting brand identity",
    icon: "01",
  },
  {
    name: "Market Research",
    agent: "market_research_agent",
    stageKey: "market_research",
    status: "pending",
    description: "Researching audience segments and platform strategy",
    icon: "02",
  },
  {
    name: "Campaign Kit",
    agent: "campaign_kit_agent",
    stageKey: "campaign_kit",
    status: "pending",
    description: "Generating creative assets, posts, images, and videos",
    icon: "03",
  },
  {
    name: "Campaign Launch",
    agent: "campaign_launch_agent",
    stageKey: "campaign_launch",
    status: "pending",
    description: "Launching campaigns across advertising platforms",
    icon: "04",
  },
  {
    name: "Performance Monitor",
    agent: "campaign_monitor_agent",
    stageKey: "campaign_monitor",
    status: "pending",
    description: "Tracking KPIs and generating optimization insights",
    icon: "05",
  },
];

/** Hide internal tool/agent names from users */
function friendlyStep(step: string): string {
  return step
    .replace(/crawl_website/gi, "scanning website")
    .replace(/extract_structured_content/gi, "extracting content")
    .replace(/plan_research_queries/gi, "planning research")
    .replace(/batch_crawl_urls/gi, "gathering data")
    .replace(/crawl_url/gi, "reading page")
    .replace(/generate_social_post_with_image/gi, "creating social post")
    .replace(/generate_ad_creative/gi, "designing ad creative")
    .replace(/compose_brand_story/gi, "writing brand story")
    .replace(/generate_video_ad/gi, "producing video ad")
    .replace(/fetch_campaign_metrics/gi, "collecting metrics")
    .replace(/generate_performance_report/gi, "building report")
    .replace(/launch_\w+_ads/gi, "deploying campaign")
    .replace(/_/g, " ");
}

export function PipelineProgress({ projectId }: { projectId: string }) {
  const [stages, setStages] = useState<PipelineStage[]>(INITIAL_STAGES);
  const [elapsedMs, setElapsedMs] = useState(0);
  const [retrying, setRetrying] = useState(false);
  const timerRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const unsubRef = useRef<(() => void) | null>(null);
  const { updateStage } = usePipelineState();

  const hasRunning = stages.some((s) => s.status === "running");
  const hasError = stages.some((s) => s.status === "error");

  const handleSSEEvent = useCallback(
    (event: { agent: string; status: string; progress: number; step?: string }) => {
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
            const newStatus = event.status as StageStatus;
            // Sync to pipeline context so nav tabs unlock
            if (newStatus === "complete" || newStatus === "running" || newStatus === "error") {
              updateStage(stage.stageKey, newStatus);
            }
            return {
              ...stage,
              status: newStatus,
              step: event.step,
            };
          }
          return stage;
        }),
      );
    },
    [updateStage],
  );

  const subscribe = useCallback(() => {
    unsubRef.current?.();
    unsubRef.current = subscribeToProgress(projectId, handleSSEEvent);
  }, [projectId, handleSSEEvent]);

  useEffect(() => {
    subscribe();
    return () => unsubRef.current?.();
  }, [subscribe]);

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
        setStages((prev) => {
          const idx = prev.findIndex((s) => s.stageKey === stageKey);
          return prev.map((s, i) =>
            i >= idx ? { ...s, status: "pending" as StageStatus, step: undefined } : s,
          );
        });
        await retryFromStage(projectId, stageKey);
        setElapsedMs(0);
        subscribe();
      } catch {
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
      <div
        className="rounded-xl p-5"
        style={{
          backgroundColor: "var(--bg-secondary)",
          border: "1px solid var(--border-primary)",
        }}
      >
        <div className="mb-3 flex items-center justify-between text-sm">
          <span style={{ color: "var(--text-secondary)" }}>
            {allComplete
              ? "Pipeline complete"
              : hasError
                ? "Pipeline encountered an error"
                : hasRunning
                  ? "Pipeline running..."
                  : "Waiting to start"}
          </span>
          <span className="font-mono" style={{ color: "var(--text-muted)" }}>
            {hasRunning && formatElapsed(elapsedMs)}
            {!hasRunning &&
              completedCount > 0 &&
              `${completedCount}/${stages.length} stages`}
          </span>
        </div>
        <div className="h-2 overflow-hidden rounded-full" style={{ backgroundColor: "var(--bg-tertiary)" }}>
          <div
            className="h-full rounded-full transition-all duration-700 ease-out"
            style={{
              width: `${progressPct}%`,
              background: allComplete
                ? "var(--success)"
                : hasError
                  ? "var(--error)"
                  : "linear-gradient(90deg, var(--accent-primary), var(--accent-secondary))",
              boxShadow: hasRunning ? "0 0 12px var(--accent-glow-strong)" : "none",
            }}
          />
        </div>
      </div>

      {/* Stages */}
      <div className="relative space-y-0">
        {stages.map((stage, i) => (
          <div key={stage.agent} className={`animate-stage-enter stage-delay-${i}`}>
            {/* Connector line */}
            {i > 0 && (
              <div className="flex justify-start pl-[27px]">
                <div
                  className={`h-8 w-0.5 transition-all duration-700 ${
                    stage.status === "complete" || stage.status === "running"
                      ? "animate-connector-flow"
                      : ""
                  }`}
                  style={{
                    backgroundColor:
                      stage.status === "complete" || stage.status === "running"
                        ? undefined
                        : "var(--border-primary)",
                  }}
                />
              </div>
            )}

            {/* Stage card */}
            <div
              className="rounded-xl p-5 transition-all duration-500"
              style={{
                backgroundColor:
                  stage.status === "running"
                    ? "var(--accent-glow)"
                    : stage.status === "complete"
                      ? "color-mix(in srgb, var(--success) 8%, var(--bg-secondary))"
                      : stage.status === "error"
                        ? "color-mix(in srgb, var(--error) 8%, var(--bg-secondary))"
                        : "var(--bg-secondary)",
                border: `1px solid ${
                  stage.status === "running"
                    ? "var(--accent-primary)"
                    : stage.status === "complete"
                      ? "color-mix(in srgb, var(--success) 30%, transparent)"
                      : stage.status === "error"
                        ? "color-mix(in srgb, var(--error) 30%, transparent)"
                        : "var(--border-primary)"
                }`,
                boxShadow:
                  stage.status === "running"
                    ? "0 0 24px var(--accent-glow), 0 4px 16px var(--accent-glow)"
                    : "none",
              }}
            >
              <div className="flex items-start gap-4">
                <StepIndicator index={i} status={stage.status} icon={stage.icon} />

                <div className="min-w-0 flex-1">
                  <div className="flex items-center justify-between">
                    <h3 className="font-semibold">{stage.name}</h3>
                    <StatusBadge status={stage.status} />
                  </div>
                  <p className="mt-1 text-sm" style={{ color: "var(--text-secondary)" }}>
                    {stage.description}
                  </p>
                  {stage.status === "running" && stage.step && (
                    <p
                      className="mt-2 text-xs animate-pulse"
                      style={{ color: "var(--accent-primary)" }}
                    >
                      {friendlyStep(stage.step)}
                    </p>
                  )}
                  {stage.status === "error" && (
                    <div className="mt-3 flex items-center gap-3">
                      <p className="text-xs" style={{ color: "var(--error)" }}>
                        Stage failed — check connection and try again
                      </p>
                      <button
                        onClick={() => handleRetry(stage.stageKey)}
                        disabled={retrying}
                        className="shrink-0 rounded-lg px-3 py-1.5 text-xs font-medium transition-colors disabled:opacity-50"
                        style={{
                          backgroundColor: "color-mix(in srgb, var(--error) 15%, transparent)",
                          color: "var(--error)",
                        }}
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
      <span
        className="flex h-14 w-14 shrink-0 items-center justify-center rounded-xl transition-all duration-500"
        style={{
          backgroundColor: "color-mix(in srgb, var(--success) 15%, transparent)",
          color: "var(--success)",
        }}
      >
        <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
        </svg>
      </span>
    );
  }

  if (status === "running") {
    return (
      <span className="relative flex h-14 w-14 shrink-0 items-center justify-center">
        <span
          className="absolute h-14 w-14 animate-ping rounded-xl opacity-30"
          style={{ backgroundColor: "var(--accent-primary)" }}
        />
        <span
          className="animate-glow-pulse relative flex h-14 w-14 items-center justify-center rounded-xl text-xs font-bold"
          style={{
            backgroundColor: "var(--accent-glow-strong)",
            color: "var(--accent-primary)",
          }}
        >
          {icon}
        </span>
      </span>
    );
  }

  if (status === "error") {
    return (
      <span
        className="flex h-14 w-14 shrink-0 items-center justify-center rounded-xl"
        style={{
          backgroundColor: "color-mix(in srgb, var(--error) 15%, transparent)",
          color: "var(--error)",
        }}
      >
        <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
        </svg>
      </span>
    );
  }

  return (
    <span
      className="flex h-14 w-14 shrink-0 items-center justify-center rounded-xl text-sm font-medium transition-all duration-500"
      style={{
        backgroundColor: "var(--bg-tertiary)",
        color: "var(--text-muted)",
      }}
    >
      {icon}
    </span>
  );
}

function StatusBadge({ status }: { status: StageStatus }) {
  const config: Record<StageStatus, { label: string }> = {
    pending: { label: "Pending" },
    running: { label: "Running" },
    complete: { label: "Complete" },
    error: { label: "Error" },
  };

  const colorMap: Record<StageStatus, string> = {
    pending: "var(--text-muted)",
    running: "var(--accent-primary)",
    complete: "var(--success)",
    error: "var(--error)",
  };

  const bgMap: Record<StageStatus, string> = {
    pending: "var(--bg-tertiary)",
    running: "var(--accent-glow-strong)",
    complete: "color-mix(in srgb, var(--success) 15%, transparent)",
    error: "color-mix(in srgb, var(--error) 15%, transparent)",
  };

  return (
    <span
      className="rounded-full px-3 py-1 text-xs font-medium"
      style={{
        backgroundColor: bgMap[status],
        color: colorMap[status],
      }}
    >
      {config[status].label}
    </span>
  );
}

function formatElapsed(ms: number): string {
  const totalSeconds = Math.floor(ms / 1000);
  const minutes = Math.floor(totalSeconds / 60);
  const seconds = totalSeconds % 60;
  return `${minutes}:${seconds.toString().padStart(2, "0")}`;
}
