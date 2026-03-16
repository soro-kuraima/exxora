"use client";

import { useState } from "react";

interface VideoPlayerProps {
  videoUrl: string | null;
  script: string | null;
  brandName: string;
}

export function VideoPlayer({ videoUrl, script, brandName }: VideoPlayerProps) {
  const [error, setError] = useState(false);

  if (!videoUrl || error) {
    return (
      <div
        className="rounded-xl p-8 text-center"
        style={{
          backgroundColor: "var(--bg-secondary)",
          border: "1px solid var(--border-primary)",
        }}
      >
        <div
          className="mx-auto mb-3 flex h-12 w-12 items-center justify-center rounded-full"
          style={{ backgroundColor: "var(--bg-tertiary)" }}
        >
          <svg
            className="h-6 w-6"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
            strokeWidth={1.5}
            style={{ color: "var(--text-muted)" }}
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              d="m15.75 10.5 4.72-4.72a.75.75 0 0 1 1.28.53v11.38a.75.75 0 0 1-1.28.53l-4.72-4.72M4.5 18.75h9a2.25 2.25 0 0 0 2.25-2.25v-9a2.25 2.25 0 0 0-2.25-2.25h-9A2.25 2.25 0 0 0 2.25 7.5v9a2.25 2.25 0 0 0 2.25 2.25Z"
            />
          </svg>
        </div>
        <p className="text-sm" style={{ color: "var(--text-muted)" }}>
          {error
            ? "Failed to load video."
            : "Video ad not available. Generation may still be in progress."}
        </p>
        {script && (
          <div
            className="mx-auto mt-4 max-w-md rounded-lg p-3 text-left"
            style={{ backgroundColor: "var(--bg-tertiary)" }}
          >
            <p className="mb-1 text-xs font-medium" style={{ color: "var(--text-muted)" }}>
              Video Script
            </p>
            <p className="text-sm" style={{ color: "var(--text-secondary)" }}>{script}</p>
          </div>
        )}
      </div>
    );
  }

  return (
    <div
      className="overflow-hidden rounded-xl"
      style={{ border: "1px solid var(--border-primary)" }}
    >
      <video
        controls
        className="aspect-video w-full"
        style={{ backgroundColor: "#000" }}
        onError={() => setError(true)}
      >
        <source src={videoUrl} type="video/mp4" />
        Your browser does not support video playback.
      </video>
      {script && (
        <div
          className="p-4"
          style={{
            backgroundColor: "var(--bg-secondary)",
            borderTop: "1px solid var(--border-primary)",
          }}
        >
          <h4 className="mb-1 text-sm font-medium" style={{ color: "var(--text-secondary)" }}>
            {brandName} — Video Ad Script
          </h4>
          <p className="text-sm leading-relaxed" style={{ color: "var(--text-muted)" }}>
            {script}
          </p>
        </div>
      )}
    </div>
  );
}
