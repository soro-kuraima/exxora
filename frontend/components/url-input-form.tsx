"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { motion, AnimatePresence } from "motion/react";
import { createProject, ApiError } from "@/lib/api";

function isValidUrl(value: string): boolean {
  try {
    const url = new URL(value);
    return url.protocol === "http:" || url.protocol === "https:";
  } catch {
    return false;
  }
}

export function UrlInputForm() {
  const router = useRouter();
  const [websiteUrl, setWebsiteUrl] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [isFocused, setIsFocused] = useState(false);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);

    const trimmedUrl = websiteUrl.trim();
    if (!trimmedUrl) {
      setError("Please enter your website URL");
      return;
    }
    if (!isValidUrl(trimmedUrl)) {
      setError("Please enter a valid URL starting with http:// or https://");
      return;
    }

    setIsSubmitting(true);

    try {
      const data = await createProject({
        website_url: trimmedUrl,
        product_urls: [],
      });
      router.push(`/projects/${data.project_id}`);
    } catch (err) {
      if (err instanceof ApiError) {
        setError(`Failed to start analysis (${err.status}). Please try again.`);
      } else {
        setError("Failed to start analysis. Please try again.");
      }
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} className="w-full space-y-5">
      <div className="relative">
        {/* Glow ring behind input on focus */}
        <div
          className="pointer-events-none absolute -inset-1 rounded-2xl transition-opacity duration-500"
          style={{
            opacity: isFocused ? 1 : 0,
            background: "linear-gradient(135deg, var(--accent-glow-strong), transparent, var(--accent-glow-strong))",
            filter: "blur(8px)",
          }}
        />
        <div className="neu-inset relative overflow-hidden rounded-2xl">
          <input
            id="website-url"
            type="url"
            value={websiteUrl}
            onChange={(e) => {
              setWebsiteUrl(e.target.value);
              setError(null);
            }}
            onFocus={() => setIsFocused(true)}
            onBlur={() => setIsFocused(false)}
            placeholder="https://your-website.com"
            className="w-full rounded-2xl px-5 py-4 text-base transition-all duration-300 focus:outline-none"
            style={{
              backgroundColor: "var(--bg-input)",
              border: `1px solid ${isFocused ? "var(--border-accent)" : "var(--border-primary)"}`,
              color: "var(--text-primary)",
            }}
            required
          />
        </div>
      </div>

      <AnimatePresence>
        {error && (
          <motion.p
            initial={{ opacity: 0, y: -8, height: 0 }}
            animate={{ opacity: 1, y: 0, height: "auto" }}
            exit={{ opacity: 0, y: -8, height: 0 }}
            className="text-sm"
            style={{ color: "var(--error)" }}
          >
            {error}
          </motion.p>
        )}
      </AnimatePresence>

      <motion.button
        type="submit"
        disabled={isSubmitting}
        whileHover={{ scale: 1.02, boxShadow: "0 8px 32px var(--accent-glow-strong)" }}
        whileTap={{ scale: 0.98 }}
        className="group relative w-full overflow-hidden rounded-2xl px-6 py-4 font-semibold transition-all duration-300 disabled:opacity-50"
        style={{
          background: "linear-gradient(135deg, var(--accent-primary), var(--accent-secondary))",
          color: "var(--bg-primary)",
          boxShadow: "0 4px 20px var(--accent-glow-strong)",
        }}
      >
        {/* Shimmer overlay on hover */}
        <span
          className="pointer-events-none absolute inset-0 opacity-0 transition-opacity duration-300 group-hover:opacity-100"
          style={{
            background: "linear-gradient(105deg, transparent 40%, rgba(255,255,255,0.2) 50%, transparent 60%)",
            backgroundSize: "200% 100%",
            animation: "shimmer 1.5s ease-in-out infinite",
          }}
        />
        <span className="relative flex items-center justify-center gap-2">
          {isSubmitting ? (
            <>
              <svg className="h-5 w-5 animate-spin" viewBox="0 0 24 24" fill="none">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
              </svg>
              Analyzing...
            </>
          ) : (
            <>
              Generate Campaign
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                <path d="M5 12h14" />
                <path d="M12 5l7 7-7 7" />
              </svg>
            </>
          )}
        </span>
      </motion.button>

      <p className="text-center text-xs" style={{ color: "var(--text-muted)" }}>
        No sign-up required. Your campaign will be ready in minutes.
      </p>
    </form>
  );
}
