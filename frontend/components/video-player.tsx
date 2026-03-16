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
      <div className="rounded-xl border border-gray-800 bg-gray-900 p-8 text-center">
        <div className="mx-auto mb-3 flex h-12 w-12 items-center justify-center rounded-full bg-gray-800">
          <svg
            className="h-6 w-6 text-gray-600"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
            strokeWidth={1.5}
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              d="m15.75 10.5 4.72-4.72a.75.75 0 0 1 1.28.53v11.38a.75.75 0 0 1-1.28.53l-4.72-4.72M4.5 18.75h9a2.25 2.25 0 0 0 2.25-2.25v-9a2.25 2.25 0 0 0-2.25-2.25h-9A2.25 2.25 0 0 0 2.25 7.5v9a2.25 2.25 0 0 0 2.25 2.25Z"
            />
          </svg>
        </div>
        <p className="text-sm text-gray-500">
          {error
            ? "Failed to load video."
            : "Video ad not available. Generation may still be in progress."}
        </p>
        {script && (
          <div className="mx-auto mt-4 max-w-md rounded-lg bg-gray-800/50 p-3 text-left">
            <p className="mb-1 text-xs font-medium text-gray-400">
              Video Script
            </p>
            <p className="text-sm text-gray-300">{script}</p>
          </div>
        )}
      </div>
    );
  }

  return (
    <div className="overflow-hidden rounded-xl border border-gray-800">
      <video
        controls
        className="aspect-video w-full bg-black"
        onError={() => setError(true)}
      >
        <source src={videoUrl} type="video/mp4" />
        Your browser does not support video playback.
      </video>
      {script && (
        <div className="border-t border-gray-800 bg-gray-900 p-4">
          <h4 className="mb-1 text-sm font-medium text-gray-300">
            {brandName} — Video Ad Script
          </h4>
          <p className="text-sm leading-relaxed text-gray-400">{script}</p>
        </div>
      )}
    </div>
  );
}
