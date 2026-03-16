"use client";

import { useEffect, useState } from "react";
import { getStrategy, ApiError } from "@/lib/api";
import type { MarketStrategy } from "@/lib/types";

export function StrategyViewer({ projectId }: { projectId: string }) {
  const [data, setData] = useState<MarketStrategy | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function fetchData() {
      try {
        const res = await getStrategy(projectId);
        setData(res.market_strategy);
      } catch (err) {
        if (err instanceof ApiError && err.status === 404) {
          setError("Strategy not yet available. Run the pipeline first.");
        } else {
          setError(err instanceof Error ? err.message : "Failed to load strategy");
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
        <div className="h-8 w-64 animate-shimmer rounded" />
        <div className="grid gap-4 sm:grid-cols-2">
          {Array.from({ length: 4 }).map((_, i) => (
            <div key={i} className="h-48 animate-shimmer rounded-xl" />
          ))}
        </div>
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

  if (!data) return null;

  return (
    <div className="space-y-8">
      {/* Audience Segments */}
      {(data.audience_segments?.length ?? 0) > 0 && (
        <section>
          <h2 className="mb-4 text-xl font-semibold">Audience Segments</h2>
          <div className="grid gap-4 sm:grid-cols-2">
            {data.audience_segments.map((seg, i) => (
              <div
                key={i}
                className="rounded-xl p-5"
                style={{
                  backgroundColor: "var(--bg-secondary)",
                  border: "1px solid var(--border-primary)",
                }}
              >
                <h3 className="text-lg font-medium" style={{ color: "var(--accent-primary)" }}>
                  {seg.persona_name}
                </h3>
                <p className="mt-1 text-sm" style={{ color: "var(--text-muted)" }}>
                  {seg.demographics}
                </p>
                {seg.psychographics && (
                  <p className="mt-2 text-sm" style={{ color: "var(--text-secondary)" }}>
                    {seg.psychographics}
                  </p>
                )}
                {(seg.pain_points?.length ?? 0) > 0 && (
                  <div className="mt-3">
                    <span className="text-xs font-medium" style={{ color: "var(--text-muted)" }}>
                      Pain Points
                    </span>
                    <ul className="mt-1 space-y-1">
                      {seg.pain_points.map((pp, j) => (
                        <li
                          key={j}
                          className="flex items-start gap-2 text-sm"
                          style={{ color: "var(--text-secondary)" }}
                        >
                          <span
                            className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full"
                            style={{ backgroundColor: "var(--error)" }}
                          />
                          {pp}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
                {(seg.preferred_platforms?.length ?? 0) > 0 && (
                  <div className="mt-3 flex flex-wrap gap-1">
                    {seg.preferred_platforms.map((p, j) => (
                      <span
                        key={j}
                        className="rounded px-2 py-0.5 text-xs"
                        style={{
                          backgroundColor: "var(--bg-tertiary)",
                          color: "var(--text-muted)",
                        }}
                      >
                        {p}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Platform Recommendations */}
      {(data.platform_recommendations?.length ?? 0) > 0 && (
        <section>
          <h2 className="mb-4 text-xl font-semibold">Platform Recommendations</h2>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {data.platform_recommendations.map((rec, i) => (
              <div
                key={i}
                className="rounded-xl p-5"
                style={{
                  backgroundColor: "var(--bg-secondary)",
                  border: "1px solid var(--border-primary)",
                }}
              >
                <h3 className="font-medium" style={{ color: "var(--success)" }}>
                  {rec.platform}
                </h3>
                <p className="mt-2 text-sm" style={{ color: "var(--text-secondary)" }}>
                  {rec.rationale}
                </p>
                {(rec.content_types?.length ?? 0) > 0 && (
                  <div className="mt-3 flex flex-wrap gap-1">
                    {rec.content_types.map((ct, j) => (
                      <span
                        key={j}
                        className="rounded px-2 py-0.5 text-xs"
                        style={{
                          backgroundColor: "color-mix(in srgb, var(--success) 15%, transparent)",
                          color: "var(--success)",
                        }}
                      >
                        {ct}
                      </span>
                    ))}
                  </div>
                )}
                <div className="mt-3 space-y-1 text-xs" style={{ color: "var(--text-muted)" }}>
                  {rec.posting_frequency && <p>Frequency: {rec.posting_frequency}</p>}
                  {rec.optimal_timing && <p>Timing: {rec.optimal_timing}</p>}
                </div>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Messaging Themes */}
      {(data.messaging_themes?.length ?? 0) > 0 && (
        <section>
          <h2 className="mb-4 text-xl font-semibold">Messaging Themes</h2>
          <div
            className="rounded-xl p-5"
            style={{
              backgroundColor: "var(--bg-secondary)",
              border: "1px solid var(--border-primary)",
            }}
          >
            <div className="flex flex-wrap gap-2">
              {data.messaging_themes.map((theme, i) => (
                <span
                  key={i}
                  className="rounded-full px-3 py-1 text-sm"
                  style={{
                    backgroundColor: "var(--accent-glow-strong)",
                    color: "var(--accent-primary)",
                  }}
                >
                  {theme}
                </span>
              ))}
            </div>
          </div>
        </section>
      )}

      {/* Budget Allocation */}
      {(Object.keys(data.budget_allocation ?? {}).length) > 0 && (
        <section>
          <h2 className="mb-4 text-xl font-semibold">Budget Allocation</h2>
          <div
            className="rounded-xl p-5"
            style={{
              backgroundColor: "var(--bg-secondary)",
              border: "1px solid var(--border-primary)",
            }}
          >
            <div className="space-y-3">
              {Object.entries(data.budget_allocation).map(([platform, pct]) => (
                <div key={platform}>
                  <div className="mb-1 flex items-center justify-between text-sm">
                    <span style={{ color: "var(--text-secondary)" }}>{platform}</span>
                    <span className="font-medium">{pct}%</span>
                  </div>
                  <div
                    className="h-2 overflow-hidden rounded-full"
                    style={{ backgroundColor: "var(--bg-tertiary)" }}
                  >
                    <div
                      className="h-full rounded-full transition-all duration-500"
                      style={{
                        width: `${pct}%`,
                        background: "linear-gradient(90deg, var(--accent-primary), var(--accent-secondary))",
                      }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>
      )}

      {/* Content Formats */}
      {(data.content_formats?.length ?? 0) > 0 && (
        <section>
          <h2 className="mb-4 text-xl font-semibold">Content Formats</h2>
          <div
            className="rounded-xl p-5"
            style={{
              backgroundColor: "var(--bg-secondary)",
              border: "1px solid var(--border-primary)",
            }}
          >
            <div className="flex flex-wrap gap-2">
              {data.content_formats.map((fmt, i) => (
                <span
                  key={i}
                  className="rounded-full px-3 py-1 text-sm"
                  style={{
                    border: "1px solid var(--border-secondary)",
                    color: "var(--text-muted)",
                  }}
                >
                  {fmt}
                </span>
              ))}
            </div>
          </div>
        </section>
      )}

      {/* Campaign Timeline */}
      {(data.campaign_timeline?.length ?? 0) > 0 && (
        <section>
          <h2 className="mb-4 text-xl font-semibold">Campaign Timeline</h2>
          <div className="space-y-3">
            {data.campaign_timeline.map((phase, i) => (
              <div
                key={i}
                className="rounded-xl p-4"
                style={{
                  backgroundColor: "var(--bg-secondary)",
                  border: "1px solid var(--border-primary)",
                }}
              >
                <div className="grid grid-cols-2 gap-2 text-sm sm:grid-cols-3">
                  {Object.entries(phase).map(([key, value]) => (
                    <div key={key}>
                      <span className="text-xs" style={{ color: "var(--text-muted)" }}>
                        {key}
                      </span>
                      <p style={{ color: "var(--text-secondary)" }}>{value}</p>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
