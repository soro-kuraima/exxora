"use client";

import { useState } from "react";
import { buildDownloadKitUrl } from "@/lib/api";

export function DownloadKitButton({ projectId }: { projectId: string }) {
  const [downloading, setDownloading] = useState(false);
  const [error, setError] = useState(false);

  async function handleDownload() {
    setDownloading(true);
    setError(false);

    try {
      const url = buildDownloadKitUrl(projectId);
      const res = await fetch(url);

      if (!res.ok) {
        setError(true);
        return;
      }

      const blob = await res.blob();
      const disposition = res.headers.get("content-disposition");
      const filenameMatch = disposition?.match(/filename="(.+?)"/);
      const filename = filenameMatch?.[1] ?? "campaign-kit.zip";

      const anchor = document.createElement("a");
      anchor.href = URL.createObjectURL(blob);
      anchor.download = filename;
      anchor.click();
      URL.revokeObjectURL(anchor.href);
    } catch {
      setError(true);
    } finally {
      setDownloading(false);
    }
  }

  return (
    <button
      onClick={handleDownload}
      disabled={downloading}
      className="flex shrink-0 items-center gap-2 rounded-xl px-4 py-2.5 text-sm font-medium transition-all duration-300 disabled:opacity-50"
      style={{
        background: "linear-gradient(135deg, var(--accent-primary), var(--accent-secondary))",
        color: "var(--bg-primary)",
        boxShadow: "0 2px 12px var(--accent-glow)",
      }}
    >
      <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
        <path strokeLinecap="round" strokeLinejoin="round" d="M3 16.5v2.25A2.25 2.25 0 005.25 21h13.5A2.25 2.25 0 0021 18.75V16.5M16.5 12L12 16.5m0 0L7.5 12m4.5 4.5V3" />
      </svg>
      {downloading ? "Downloading..." : error ? "Retry Download" : "Download Kit"}
    </button>
  );
}
